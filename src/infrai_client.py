"""Small REST client for the storage calls used by the export example."""

from __future__ import annotations

import os
import time
from typing import Any

import requests


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def _call(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        for attempt in range(4):
            response = requests.request(method, self.base_url + path, json=body, headers=headers, timeout=20)
            envelope = response.json()
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                if response.status_code == 429 and attempt < 3:
                    delay = int(response.headers.get("Retry-After", 2**attempt))
                    time.sleep(delay)
                    continue
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, response.status_code)
            if response.status_code >= 500 and attempt < 3:
                time.sleep(2**attempt)
                continue
            return envelope["data"]
        raise InfraiError("REQUEST_REJECTED", {"message": "request did not complete"}, response.status_code)

    def create_bucket(self, name: str) -> dict[str, Any]:
        return self._call("POST", "/v1/storage/bucket/create", {"name": name})

    def presign_get(self, bucket: str, key: str, expires_seconds: int = 300) -> dict[str, Any]:
        # Canonical capability: storage.object.presign
        return self._call(
            "POST",
            f"/v1/storage/object/presign/{bucket}/{key}",
            {"op": "get", "expires_seconds": expires_seconds, "response_disposition": "attachment"},
        )

    def put_object(self, bucket: str, key: str, data: bytes, content_type: str = "text/csv") -> dict[str, Any]:
        import base64

        return self._call(
            "PUT",
            f"/v1/storage/object/put/{bucket}/{key}",
            {"data_base64": base64.b64encode(data).decode("ascii"), "content_type": content_type},
        )
