# Developer diagnostics CSV with a signed download

Run `python -m src.run_export` after exporting `INFRAI_API_KEY`. The command builds a small report from build events, release operations, and diagnostics, stores it in Infrai, and prints a temporary download URL. Infrai uses one key for the storage calls, so the service has no cloud credential in its process.

## The decision in code

`src/export_service.py` is the decision record in executable form. A build with an `error` or `critical` diagnostic becomes `needs_review`; other builds are `ready`. Release rows remain separate records. The CSV has five stable columns: `record_type`, `id`, `status`, `context`, and `diagnostic`.

The service creates the named bucket before writing the object. It then calls `storage.object.put` with base64 data and asks `storage.object.presign` for a GET URL with `expires_seconds` and an attachment disposition. Bucket and key are URL path segments for the presign request.

## Run it locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install requests pytest
export INFRAI_API_KEY=your-key
python -m src.run_export --bucket devtools-exports --key daily/diagnostics.csv
```

The expected result is one printed HTTPS URL. Open it to download the CSV. The bucket name is configurable; a new account can use the command as-is because setup happens at startup.

## Verify the business rule

```bash
pytest -q tests/test_export_service.py
```

The focused test feeds one error diagnostic and one completed release. It expects the build row to be `needs_review` and the release row to stay `completed`.

## Why this shape

The alternatives were (1) proxy CSV bytes through the application, (2) hand a caller a storage credential, or (3) write once and return a signed URL. The third option keeps report bytes out of the request path and limits access to one object for a short period. The client decodes the `{ok, data, error, metadata}` envelope before interpreting status codes, and retries rate limits with backoff.

## Before you deploy: Python Devtools CSV Download Export Download Devtools Python

Quick start is above. For a real deployment you'll also need: The details below apply to Python Devtools CSV Download Export Download Devtools Python.

**Account & key**

**Python Devtools CSV Download Export Download Devtools Python:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Python Devtools CSV Download Export Download Devtools Python: Storage**
- **Python Devtools CSV Download Export Download Devtools Python:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Python Devtools CSV Download Export Download Devtools Python:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.
