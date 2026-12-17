"""Timer-driven pull ingestion for a cursor-based reference API."""
import json
import logging
import os
import random
import re
import time
import uuid
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit

import azure.functions as func
import requests
from azure.core import MatchConditions
from azure.identity import ManagedIdentityCredential
from azure.storage.blob import BlobClient
from ingestion import drain, text_field

app = func.FunctionApp()
RETRYABLE = {408, 429, 500, 502, 503, 504}
MAX_RESPONSE = 1_000_000


def https_url(value, suffix=None, origin_only=False):
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
            or parsed.query or parsed.fragment or parsed.port not in (None, 443)):
        raise ValueError("Invalid configured URL")
    if suffix and not parsed.hostname.endswith(suffix):
        raise ValueError("Unexpected configured host")
    if origin_only and parsed.path not in ("", "/"):
        raise ValueError("Expected service origin")
    return value.rstrip("/") if origin_only else value


def retry_delay(value, attempt):
    base = min(8, 2 ** attempt) + random.uniform(0, 0.5)
    if value:
        try:
            seconds = float(value)
        except ValueError:
            try:
                seconds = (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds()
            except (TypeError, ValueError, OverflowError):
                raise RuntimeError("Invalid retry header") from None
        if not 0 <= seconds <= 15:
            raise RuntimeError("Retry deferred to a later invocation")
        base = max(base, seconds)
    return base


def call(session, method, url, expected, read_json=False, **kwargs):
    for attempt in range(3):
        delay = None
        try:
            with session.request(method, url, timeout=(5, 15), allow_redirects=False, stream=True, **kwargs) as response:
                if response.status_code in expected:
                    if not read_json:
                        return None
                    chunks = bytearray()
                    for chunk in response.iter_content(16384):
                        chunks.extend(chunk)
                        if len(chunks) > MAX_RESPONSE:
                            raise ValueError("Source response exceeds limit")
                    return json.loads(chunks)
                if response.status_code not in RETRYABLE:
                    raise RuntimeError(f"API rejected request: HTTP {response.status_code}")
                delay = retry_delay(response.headers.get("Retry-After"), attempt)
        except requests.exceptions.SSLError:
            raise RuntimeError("TLS validation failed") from None
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError,
                requests.exceptions.ChunkedEncodingError):
            delay = retry_delay(None, attempt)
        if attempt == 2:
            break
        time.sleep(delay)
    raise RuntimeError("API retry budget exhausted")


@app.timer_trigger(schedule="%INGEST_SCHEDULE%", arg_name="timer", run_on_startup=False, use_monitor=True)
def ingest(timer: func.TimerRequest):
    if os.getenv("INGEST_ENABLED", "false").lower() != "true":
        logging.info("Ingestion disabled")
        return
    # Avoid logging exceptions containing source URLs, cursors, or response data.
    try:
        run()
    except Exception as exc:
        logging.error("Ingestion failed: %s", type(exc).__name__)
        raise RuntimeError("Ingestion failed; inspect restricted operational telemetry") from None


def run():
    source = https_url(os.environ["SOURCE_URL"])
    endpoint = https_url(os.environ["INGEST_ENDPOINT"], ".ingest.monitor.azure.com", True)
    storage = https_url(os.environ["CHECKPOINT_ACCOUNT_URL"], ".blob.core.windows.net", True)
    immutable_id = os.environ["DCR_IMMUTABLE_ID"]
    if not re.fullmatch(r"dcr-[0-9a-f]{32}", immutable_id):
        raise ValueError("Invalid DCR immutable ID")
    token = os.environ["SOURCE_BEARER_TOKEN"]
    if not token or token.startswith("@Microsoft.KeyVault("):
        raise ValueError("Source credential unavailable")
    credential = ManagedIdentityCredential()
    blob = BlobClient(account_url=storage, container_name=os.environ["CHECKPOINT_CONTAINER"],
                      blob_name="checkpoint.json", credential=credential, retry_total=0,
                      connection_timeout=5, read_timeout=15)
    with requests.Session() as session:
        session.trust_env = False  # Explicit network design; no inherited proxies/netrc.
        download = blob.download_blob(offset=0, length=8193, max_concurrency=1)
        etag = download.properties.etag
        raw = download.readall()
        if len(raw) > 8192:
            raise ValueError("Checkpoint exceeds limit")
        cursor = text_field(json.loads(raw)["cursor"], 2048)
        destination = f"{endpoint}/dataCollectionRules/{immutable_id}/streams/Custom-ExampleSecurityAPI?api-version=2023-01-01"

        def fetch(current):
            return call(session, "GET", source, {200}, read_json=True,
                        headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
                        params={"cursor": current, "limit": 100})

        def upload(body):
            access = credential.get_token("https://monitor.azure.com/.default").token
            call(session, "POST", destination, {204}, data=body,
                 headers={"Authorization": f"Bearer {access}", "Content-Type": "application/json",
                          "x-ms-client-request-id": str(uuid.uuid4())})

        def checkpoint(next_cursor):
            nonlocal etag
            result = blob.upload_blob(json.dumps({"cursor": next_cursor}, ensure_ascii=False),
                                      overwrite=True, etag=etag, match_condition=MatchConditions.IfNotModified)
            etag = result["etag"]

        count = drain(fetch, upload, checkpoint, cursor)
        logging.info("Ingestion invocation accepted %d records", count)
