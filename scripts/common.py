from __future__ import annotations
import datetime as dt
import html
import http.client
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 8 * 1024 * 1024
HOSTS = {"api.github.com", "github.com", "leetcode.com", "www.kaggle.com", "supernova.hashnode.dev"}
class ProviderError(RuntimeError):
    """A response could not be safely verified."""

def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)

def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))

def atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(content, encoding="utf-8", newline="\n")
    os.replace(temp, path)

def json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"

def integer(value: Any, label: str) -> int:
    if type(value) is not int or value < 0:
        raise ProviderError(f"Invalid {label}")
    return value

def numeric(value: Any, label: str) -> float:
    if type(value) not in (int, float) or not 0 <= value < 1e12:
        raise ProviderError(f"Invalid {label}")
    return float(value)

def clean_text(value: Any, max_len: int = 240) -> str:
    if not isinstance(value, str):
        raise ProviderError("Expected text")
    clean = " ".join(value.split()).strip()
    if not clean or len(clean) > max_len or any(ord(c) < 32 for c in clean):
        raise ProviderError("Invalid text length or characters")
    return clean

def safe_url(value: str, expected: set[str] | None = None) -> str:
    parsed = urllib.parse.urlsplit(value)
    if (
        parsed.scheme != "https" or not parsed.hostname
        or parsed.username or parsed.password or parsed.port not in (None, 443)
        or (expected is not None and parsed.hostname not in expected)
        or any(ord(c) < 33 or c in "<>\"'\\" for c in value)
    ):
        raise ProviderError("Untrusted URL")
    return value

def markdown(value: Any) -> str:
    # External titles/tags may contain markdown or HTML. Render as literal text.
    value = html.escape(str(value), quote=False)
    return re.sub(r"([\\`*_\[\]{}()#!|~])", r"\\\1", value)

def xml(value: Any) -> str:
    return html.escape(str(value), quote=True)

def safe_xml(raw: bytes) -> ET.Element:
    if len(raw)>MAX_BYTES: raise ProviderError("Unsafe XML")
    try: decoded=raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc: raise ProviderError("XML must be UTF-8") from exc
    if re.search(r"<!\s*(DOCTYPE|ENTITY)\b",decoded,re.I):
        raise ProviderError("Unsafe XML")
    try:
        return ET.fromstring(raw)
    except ET.ParseError as exc:
        raise ProviderError("Invalid XML response") from exc

class NoExternalRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward Authorization to another origin; do not turn a POST into a GET.
        target = urllib.parse.urljoin(req.full_url, newurl)
        if req.get_method() != "GET" or urllib.parse.urlsplit(target).hostname != urllib.parse.urlsplit(req.full_url).hostname:
            raise ProviderError("Unexpected redirect")
        safe_url(target, HOSTS)
        return super().redirect_request(req, fp, code, msg, headers, target)

class HTTP:
    def __init__(self, timeout: int = 20, attempts: int = 2):
        self.timeout = timeout
        self.attempts = attempts
        self.opener = urllib.request.build_opener(NoExternalRedirect())

    def get(self, url: str, *, payload: dict | None = None, token: str | None = None) -> bytes:
        safe_url(url, HOSTS)
        host = urllib.parse.urlsplit(url).hostname
        headers = {"User-Agent": "Kinetic-Intelligence-Profile/1.0", "Accept": "application/json, application/xml, text/html, */*"}
        if token:
            if host != "api.github.com":
                raise ProviderError("Credential destination rejected")
            headers["Authorization"] = f"Bearer {token}"
            headers["X-GitHub-Api-Version"] = "2022-11-28"
        data = None
        if payload is not None:
            data = json.dumps(payload).encode()
            headers["Content-Type"] = "application/json"
        for attempt in range(self.attempts):
            try:
                with self.opener.open(urllib.request.Request(url, data=data, headers=headers), timeout=self.timeout) as response:
                    raw = response.read(MAX_BYTES + 1)
                    if len(raw) > MAX_BYTES:
                        raise ProviderError("Response too large")
                    return raw
            except urllib.error.HTTPError as exc:
                # Do not retry authentication/permission errors or long Retry-After intervals.
                if exc.code not in (429, 500, 502, 503, 504) or attempt + 1 == self.attempts:
                    raise ProviderError(f"{host}: HTTP {exc.code}") from None
                retry = exc.headers.get("Retry-After", "2")
                if not retry.isdigit() or int(retry) > 10:
                    raise ProviderError(f"{host}: rate limited") from None
                time.sleep(max(1, int(retry)))
            except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as exc:
                if attempt + 1 == self.attempts:
                    raise ProviderError(f"{host}: network unavailable") from None
                time.sleep(1)
        raise ProviderError(f"{host}: unavailable")

    def json(self, url: str, **kwargs) -> Any:
        try:
            result = json.loads(self.get(url, **kwargs))
        except (ValueError, UnicodeDecodeError) as exc:
            raise ProviderError("Non-JSON response") from exc
        if isinstance(result, dict) and result.get("errors"):
            raise ProviderError("API returned errors")
        return result

def save_snapshot(root: Path, key: str, source: str, data: dict, observed: str | None = None) -> bool:
    """Write only changed verified data; no timestamp-only commits."""
    path = root / "data/snapshots" / f"{key}.json"
    old = read_json(path) if path.exists() else None
    if old and old.get("source") == source and old.get("data") == data:
        return False
    stamp = observed or utc_now().date().isoformat()
    dt.date.fromisoformat(stamp)
    atomic(path, json_text({"schema": 1, "source": source, "observed_on": stamp, "data": data}))
    return True

def load_snapshot(root: Path, key: str) -> dict | None:
    path = root / "data/snapshots" / f"{key}.json"
    if not path.exists():
        return None
    value = read_json(path)
    if value.get("schema") != 1 or not isinstance(value.get("data"), dict):
        raise ProviderError(f"Invalid snapshot: {key}")
    dt.date.fromisoformat(value["observed_on"])
    return value

def config(root: Path) -> dict:
    value = read_json(root / "config/profile.json")
    for key in ("github", "leetcode", "kaggle"):
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,50}", value[key]):
            raise ProviderError(f"Invalid username: {key}")
    # This profile intentionally has no personal contact details or private API credentials.
    safe_url(value["rss"], {"supernova.hashnode.dev"})
    for link in value["links"].values():
        safe_url(link)
    safe_url(value["research"]["url"])
    return value
