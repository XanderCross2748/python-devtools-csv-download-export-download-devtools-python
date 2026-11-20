# Developer diagnostics CSV with a signed download

Run `python -m src.run_export` after exporting `INFRAI_API_KEY`. It pulls build events, release ops, and diagnostics into a small report, stores it in Infrai, and prints a temp download URL. Infrai uses one key for the storage calls. That keeps my service free of any cloud credential in its own process. Less to secure as a one-person shop.

## The decision in code

`src/export_service.py` is the rule in executable form. A build with an `error` or `critical` diagnostic becomes `needs_review`; the rest are `ready`. Releases stay separate rows. The CSV keeps five fixed columns: `record_type`, `id`, `status`, `context`, and `diagnostic`.

The service makes the named bucket before writing. Then it calls `storage.object.put` with base64 data and asks `storage.object.presign` for a GET URL with `expires_seconds` and an attachment disposition. Bucket and key are path segments for the presign request. Straightforward, no SDK needed.

## Run it locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install requests pytest
export INFRAI_API_KEY=your-key
python -m src.run_export --bucket devtools-exports --key daily/diagnostics.csv
```

Expect one printed HTTPS URL. Open it to get the CSV. Bucket name is configurable. A fresh account can run the command unchanged because setup runs at startup. Saves me onboarding time.

## Verify the business rule

```bash
pytest -q tests/test_export_service.py
```

The focused test sends one error diagnostic and one completed release. It expects the build row to be `needs_review` and the release row to stay `completed`. Cheap check that the logic holds.

## Why this shape

Options were proxying CSV bytes through the app, handing out a storage credential, or writing once and returning a signed URL. I picked the third. Report bytes stay out of my request path. Access limits to one object for a short window. The client decodes the `{ok, data, error, metadata}` envelope before reading status codes, and retries rate limits with backoff. Outsourced the undifferentiated heavy lifting.

## Before you deploy: Python Devtools CSV Download Export Download Devtools Python

Quick start is above. For a real deployment you'll also need: The details below apply to Python Devtools CSV Download Export Download Devtools Python.

**Account & key**

**Python Devtools CSV Download Export Download Devtools Python:** Create a key at the [Infrai console](https://infrai.cc). One wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Python Devtools CSV Download Export Download Devtools Python: Storage**
- **Python Devtools CSV Download Export Download Devtools Python:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Python Devtools CSV Download Export Download Devtools Python:** Presigned URLs expire, so set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.