from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

from studio_engine.config import Config
from studio_engine.errors import EngineError
from studio_engine.events import Emitter
from studio_engine.workdir import Workdir


@dataclass
class JobContext:
    job: dict[str, Any]
    cfg: Config
    wd: Workdir
    emitter: Emitter
    deadline: float
    # Extra contract fields per output name (width, height, durationMs) that describe() cannot read from the file.
    output_meta: dict[str, dict[str, int]] = field(default_factory=dict)

    @property
    def params(self) -> dict[str, Any]:
        return cast(dict[str, Any], self.job["params"])

    def single_input(self, prefix: str) -> Path:
        """`source.*` means exactly one input whose name starts with `source.` (master spec §7.2)."""
        names = [i["name"] for i in self.job["inputs"] if i["name"].startswith(prefix + ".")]
        if len(names) != 1:
            raise EngineError("invalid_input", f"exactly one {prefix}.* input is required")
        return self.wd.input_path(names[0])
