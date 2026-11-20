from __future__ import annotations

import argparse

from .export_service import BuildEvent, Diagnostic, ReleaseOperation, publish_export, render_csv
from .infrai_client import InfraiClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish a developer diagnostics CSV")
    parser.add_argument("--bucket", default="devtools-exports")
    parser.add_argument("--key", default="daily/diagnostics.csv")
    args = parser.parse_args()
    csv_bytes = render_csv(
        [BuildEvent("build-1042", "a1b2c3d", "passed"), BuildEvent("build-1043", "d4e5f6a", "failed")],
        [ReleaseOperation("release-88", "staging", "completed")],
        [Diagnostic("build-1043", "error", "migration check failed")],
    )
    url = publish_export(storage_client, args.bucket, args.key, csv_bytes)
    print(url)


class _Namespace:
    def __init__(self) -> None:
        client = InfraiClient()
        self.create_bucket = client.create_bucket
        self.put_object = client.put_object
        self.presign_get = client.presign_get


class _Storage:
    def __init__(self) -> None:
        self._client = InfraiClient()

    def create_bucket(self, name: str):
        return self._client.create_bucket(name)

    def put_object(self, bucket: str, key: str, data: bytes):
        return self._client.put_object(bucket, key, data)

    def presign_get(self, bucket: str, key: str):
        return self._client.presign_get(bucket, key)


storage_client = _Storage()


if __name__ == "__main__":
    main()
