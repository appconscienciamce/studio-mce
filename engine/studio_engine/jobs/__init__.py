"""One handler per implemented kind. Handlers write into <workdir>/out/ and return the output names."""

from __future__ import annotations

from collections.abc import Callable

from studio_engine.jobs.base import JobContext
from studio_engine.jobs.extract_audio import run_extract_audio
from studio_engine.jobs.probe import run_probe
from studio_engine.jobs.render_reel import run_render_reel
from studio_engine.jobs.rough_cut import run_rough_cut
from studio_engine.jobs.thumbnail import run_thumbnail
from studio_engine.jobs.transcribe_local import run_transcribe_local

Handler = Callable[[JobContext], list[str]]

HANDLERS: dict[str, Handler] = {
    "probe": run_probe,
    "thumbnail": run_thumbnail,
    "extract_audio": run_extract_audio,
    "rough_cut": run_rough_cut,
    "render_reel": run_render_reel,
    "transcribe_local": run_transcribe_local,
}
