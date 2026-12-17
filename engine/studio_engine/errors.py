"""Error codes and exit policy. Mirrors ENGINE_ERROR_POLICY in kit/contracts/engine.ts (a test keeps them equal)."""

from __future__ import annotations

from dataclasses import dataclass

EXIT_OK = 0
EXIT_BUG = 1
EXIT_RETRYABLE = 2
EXIT_INVALID_INPUT = 3
EXIT_CANCELED = 4


@dataclass(frozen=True)
class Policy:
    exit: int
    retryable: bool
    max_retries: int


ERROR_POLICY: dict[str, Policy] = {
    "input_fetch_failed": Policy(2, True, 2),
    "resource_exhausted": Policy(2, True, 1),
    "timeout": Policy(2, True, 1),
    "invalid_input": Policy(3, False, 0),
    "input_too_large": Policy(3, False, 0),
    "unsupported_media": Policy(3, False, 0),
    "decode_failed": Policy(3, False, 0),
    "media_too_long": Policy(3, False, 0),
    "output_too_large": Policy(3, False, 0),
    "canceled": Policy(4, False, 0),
    "internal": Policy(1, False, 0),
}


class EngineError(Exception):
    """A failure with a contract error code. `message` is operational only: no user content, no paths."""

    def __init__(self, code: str, message: str) -> None:
        if code not in ERROR_POLICY:
            raise ValueError(f"unknown engine error code: {code}")
        super().__init__(message)
        self.code = code
        self.message = message[:500]

    @property
    def policy(self) -> Policy:
        return ERROR_POLICY[self.code]


class Canceled(BaseException):
    """Raised from the SIGTERM handler. BaseException so generic `except Exception` blocks never swallow it."""
