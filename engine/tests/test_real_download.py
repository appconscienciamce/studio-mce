"""The real opener and resolver (nothing injected) against a local TLS server with a throwaway certificate."""

from __future__ import annotations

import hashlib
import http.server
import shutil
import ssl
import subprocess
import threading
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from conftest import make_job
from studio_engine.config import Config
from studio_engine.errors import EngineError
from studio_engine.fetch import fetch_inputs
from studio_engine.workdir import Workdir

BODY = b"studio-real-download " * 500

pytestmark = pytest.mark.skipif(shutil.which("openssl") is None, reason="openssl not installed")


class _Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/ok.bin":
            self.send_response(200)
            self.send_header("Content-Length", str(len(BODY)))
            self.end_headers()
            self.wfile.write(BODY)
        elif self.path == "/slow.bin":
            self.send_response(200)
            self.end_headers()
            for _ in range(200):  # 1 KB every 0.2 s, never a full read chunk
                self.wfile.write(b"x" * 1024)
                self.wfile.flush()
                time.sleep(0.2)
        elif self.path == "/away":
            self.send_response(302)
            self.send_header("Location", "https://elsewhere.example/x")
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *_args: object) -> None:
        pass


@pytest.fixture(scope="module")
def server(tmp_path_factory: pytest.TempPathFactory) -> Iterator[int]:
    d = tmp_path_factory.mktemp("tls")
    cert, key = d / "cert.pem", d / "key.pem"
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=localhost",
         "-addext", "subjectAltName=DNS:localhost", "-keyout", str(key), "-out", str(cert)],
        check=True, capture_output=True, timeout=60,
    )
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(cert, key)
    httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    mp = pytest.MonkeyPatch()
    mp.setenv("SSL_CERT_FILE", str(cert))  # ssl.create_default_context() in the engine trusts it
    yield httpd.server_address[1]
    mp.undo()
    httpd.shutdown()


def _job(port: int, path: str, size: int, **limits: int) -> dict:
    job = make_job(**limits)
    job["inputs"][0].update(url=f"https://localhost:{port}{path}", sizeBytes=size)
    return job


@pytest.fixture
def dev(tmp_path: Path) -> Config:
    return Config.from_env({"STUDIO_ENGINE_WORKDIR_ROOT": str(tmp_path), "STUDIO_ENGINE_INPUT_HOSTS": "localhost"})


def _wd(dev: Config, tmp_path: Path) -> Workdir:
    (tmp_path / "job").mkdir()
    wd = Workdir(tmp_path / "job", dev.workdir_root)
    wd.prepare()
    return wd


def test_real_download_writes_the_bytes(server: int, dev: Config, tmp_path: Path) -> None:
    wd = _wd(dev, tmp_path)
    job = _job(server, "/ok.bin", len(BODY))
    job["inputs"][0]["sha256"] = hashlib.sha256(BODY).hexdigest()
    fetch_inputs(job, wd, dev, time.monotonic() + 30)
    assert wd.input_path("source.mp4").read_bytes() == BODY


def test_real_slow_server_is_cut_at_the_deadline(server: int, dev: Config, tmp_path: Path) -> None:
    wd = _wd(dev, tmp_path)
    started = time.monotonic()
    with pytest.raises(EngineError) as e:
        fetch_inputs(_job(server, "/slow.bin", 10 * 1024 * 1024), wd, dev, started + 3)
    assert e.value.code == "timeout"
    assert time.monotonic() - started < 5


def test_real_cross_host_redirect_is_refused(server: int, dev: Config, tmp_path: Path) -> None:
    wd = _wd(dev, tmp_path)
    with pytest.raises(EngineError) as e:
        fetch_inputs(_job(server, "/away", 100), wd, dev, time.monotonic() + 30)
    assert e.value.code == "invalid_input"
