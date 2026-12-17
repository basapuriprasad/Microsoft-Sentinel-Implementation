"""Pure pagination and normalization logic; adapters handle I/O."""
import json
from datetime import datetime, timezone

MAX_PAGE = 100
MAX_BYTES = 500_000


def text_field(value, limit):
    if not isinstance(value, str) or not value or len(value) > limit:
        raise ValueError("Invalid field")
    return value


def normalize(event):
    if not isinstance(event, dict):
        raise ValueError("Invalid event")
    timestamp = datetime.fromisoformat(text_field(event.get("timestamp"), 64).replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError("Timestamp must include timezone")
    return {
        "TimeGenerated": timestamp.astimezone(timezone.utc).isoformat(),
        "EventId": text_field(event.get("id"), 128),
        "EventType": text_field(event.get("type"), 128),
        "Severity": text_field(event.get("severity"), 32),
        "SourceSystem": "ExampleSecurityAPI",
    }


def drain(fetch, upload, checkpoint, cursor, max_pages=3):
    """Commit after successful upload; cursor identifies next unread page."""
    text_field(cursor, 2048)
    seen = {cursor}
    total = 0
    for _ in range(max_pages):
        page = fetch(cursor)
        if not isinstance(page, dict) or type(page.get("has_more")) is not bool:
            raise ValueError("Invalid page envelope")
        events = page.get("events")
        if not isinstance(events, list) or len(events) > MAX_PAGE:
            raise ValueError("Invalid page length")
        next_cursor = text_field(page.get("next_cursor"), 2048)
        if next_cursor in seen and (page["has_more"] or events or next_cursor != cursor):
            raise ValueError("Cursor cycle or nonadvancing page")
        rows = [normalize(event) for event in events]
        body = json.dumps(rows, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
        if len(body) > MAX_BYTES:
            raise ValueError("Payload exceeds limit")
        if rows:
            upload(body)
        if next_cursor != cursor:
            checkpoint(next_cursor)
        total += len(rows)
        cursor = next_cursor
        seen.add(cursor)
        if not page["has_more"]:
            break
    return total
