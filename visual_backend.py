"""Provider-neutral contract for visual generation jobs.

This module deliberately contains no network client, API key handling, or paid
provider integration. It lets the story pipeline describe shots independently
from whichever visual engine may become available in the future.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Protocol
from uuid import uuid4


@dataclass(frozen=True)
class VisualJob:
    prompt: str
    language: str
    duration_seconds: float
    aspect_ratio: str = "9:16"
    resolution: str = "720x1280"
    reference_assets: tuple[str, ...] = ()
    seed: int | None = None
    continuity_id: str | None = None
    license_notes: str = ""
    job_id: str = field(default_factory=lambda: str(uuid4()))

    def validate(self) -> None:
        if not self.prompt.strip():
            raise ValueError("prompt must not be empty")
        if self.language not in {"it", "en", "de", "hi"}:
            raise ValueError(f"unsupported language: {self.language}")
        if not 1 <= self.duration_seconds <= 20:
            raise ValueError("shot duration must be between 1 and 20 seconds")
        if self.aspect_ratio != "9:16":
            raise ValueError("production shots must use vertical 9:16 aspect ratio")
        width, height = (int(value) for value in self.resolution.lower().split("x"))
        if width <= 0 or height <= 0 or width / height >= 1:
            raise ValueError("resolution must be a valid portrait WxH value")


@dataclass(frozen=True)
class BackendReadiness:
    """Evidence required before a backend can be used unattended in production."""

    provider_name: str
    has_documented_api: bool
    commercial_rights_verified: bool
    predictable_free_quota: bool
    unattended_execution_authorized: bool
    account_eligibility_verified: bool
    notes: str = ""

    @property
    def production_ready(self) -> bool:
        return all(
            (
                self.provider_name.strip(),
                self.has_documented_api,
                self.commercial_rights_verified,
                self.predictable_free_quota,
                self.unattended_execution_authorized,
                self.account_eligibility_verified,
            )
        )

    def require_production_ready(self) -> None:
        if not self.production_ready:
            raise RuntimeError(
                f"Visual backend '{self.provider_name}' has not passed "
                "all production-readiness checks; refusing unattended use."
            )


class VisualBackend(Protocol):
    def submit(self, job: VisualJob) -> dict[str, Any]:
        """Submit a validated visual job and return a serializable receipt."""


class MockVisualBackend:
    """Offline contract-test backend; it never creates or downloads a video."""

    name = "mock"

    def submit(self, job: VisualJob) -> dict[str, Any]:
        job.validate()
        return {
            "provider": self.name,
            "status": "mock_queued",
            "output_uri": None,
            "job": asdict(job),
            "production_usable": False,
        }
