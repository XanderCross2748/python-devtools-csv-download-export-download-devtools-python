from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from typing import TYPE_CHECKING, Iterable

if TYPE_CHECKING:
    from .infrai_client import InfraiClient


@dataclass(frozen=True)
class BuildEvent:
    build_id: str
    commit: str
    status: str


@dataclass(frozen=True)
class ReleaseOperation:
    release_id: str
    environment: str
    status: str


@dataclass(frozen=True)
class Diagnostic:
    build_id: str
    severity: str
    message: str


def render_csv(builds: Iterable[BuildEvent], releases: Iterable[ReleaseOperation], diagnostics: Iterable[Diagnostic]) -> bytes:
    diagnostic_by_build = {item.build_id: item for item in diagnostics}
    rows: list[dict[str, str]] = []
    for build in builds:
        diagnostic = diagnostic_by_build.get(build.build_id)
        outcome = "needs_review" if diagnostic and diagnostic.severity in {"error", "critical"} else "ready"
        rows.append(
            {
                "record_type": "build",
                "id": build.build_id,
                "status": outcome,
                "context": build.commit,
                "diagnostic": diagnostic.message if diagnostic else "",
            }
        )
    for release in releases:
        rows.append(
            {"record_type": "release", "id": release.release_id, "status": release.status, "context": release.environment, "diagnostic": ""}
        )
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=["record_type", "id", "status", "context", "diagnostic"])
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def publish_export(client: InfraiClient, bucket: str, key: str, csv_bytes: bytes) -> str:
    client.create_bucket(bucket)
    client.put_object(bucket, key, csv_bytes)
    return client.presign_get(bucket, key)["url"]

