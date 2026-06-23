# -*- coding: utf-8 -*-

import hashlib
import html
import json
import re
import unicodedata
import warnings
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import parse_qsl, urlencode, urlparse

from bs4 import BeautifulSoup, MarkupResemblesLocatorWarning
from dateutil import parser as date_parser
from dateutil.parser import UnknownTimezoneWarning


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
EXPORT_DIR = DATA_DIR / "exports"
RAW_DIR = DATA_DIR / "raw"
MASTER_DIR = DATA_DIR / "master"
LOG_DIR = ROOT_DIR / "logs"

SEEN_FILE = MASTER_DIR / "international_seen_urls.json"


def ensure_dirs() -> None:
    for folder in [DATA_DIR, EXPORT_DIR, RAW_DIR, MASTER_DIR, LOG_DIR]:
        folder.mkdir(parents=True, exist_ok=True)


def clean_text(value: Any) -> str:
    if value is None:
        return ""

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MarkupResemblesLocatorWarning)
        text = BeautifulSoup(str(value), "html.parser").get_text(" ", strip=True)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _country_key(country: str) -> str:
    text = clean_text(country).lower()
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", "", text)


def is_vietnam_country(country: str) -> bool:
    return _country_key(country) in {"vietnam", "vn"}


def normalize_country_name(country: str) -> str:
    text = clean_text(country)
    if is_vietnam_country(text):
        return "Việt Nam"
    return text


def normalize_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""

    parsed = urlparse(url)
    ignored_query_keys = {
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "fbclid",
        "gclid",
        "mc_cid",
        "mc_eid",
        "ref",
    }
    query = urlencode(
        [
            (key, value)
            for key, value in parse_qsl(parsed.query, keep_blank_values=True)
            if key.lower() not in ignored_query_keys
        ]
    )
    path = parsed.path
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")
    return parsed._replace(fragment="", query=query, path=path).geturl()


def make_url_key(url: str) -> str:
    return hashlib.sha256(normalize_url(url).encode("utf-8")).hexdigest()


def parse_datetime(value: Any) -> Optional[datetime]:
    if not value:
        return None

    text = clean_text(value)
    match = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})(?:\s*[-,]?\s*(\d{1,2}):(\d{2}))?", text)
    if match:
        day, month, year, hour, minute = match.groups()
        try:
            return datetime(
                int(year),
                int(month),
                int(day),
                int(hour or 0),
                int(minute or 0),
            )
        except ValueError:
            pass

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UnknownTimezoneWarning)
            return date_parser.parse(text, fuzzy=True)
    except Exception:
        return None


def format_short_date(dt: Optional[datetime]) -> str:
    if not dt:
        return ""
    return f"{dt.day}/{dt.month}"


def load_seen_urls() -> Dict[str, Any]:
    if not SEEN_FILE.exists():
        return {}

    try:
        return json.loads(SEEN_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_seen_urls(data: Dict[str, Any]) -> None:
    SEEN_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def get_last_crawled_date() -> Optional[datetime]:
    """Detect the most recent crawled date from seen_urls and export files.

    Checks two sources:
    1. ``published_at`` timestamps in ``international_seen_urls.json``.
    2. Date suffixes in exported Excel filenames (``*_YYYY-MM-DD.xlsx``).

    Returns the latest date found, or *None* if no history exists.
    """
    from datetime import date as _date

    latest: Optional[_date] = None

    # --- source 1: seen_urls.json ---
    seen = load_seen_urls()
    for entry in seen.values():
        pub = entry.get("published_at", "")
        if pub:
            try:
                dt = datetime.fromisoformat(pub).date()
                if latest is None or dt > latest:
                    latest = dt
            except (ValueError, TypeError):
                pass

    # --- source 2: exported file names ---
    date_pattern = re.compile(r"international_(?:khcn|startup)_(\d{4}-\d{2}-\d{2})\.xlsx$")
    if EXPORT_DIR.exists():
        for f in EXPORT_DIR.iterdir():
            m = date_pattern.search(f.name)
            if m:
                try:
                    dt = datetime.strptime(m.group(1), "%Y-%m-%d").date()
                    if latest is None or dt > latest:
                        latest = dt
                except ValueError:
                    pass

    if latest is None:
        return None
    return datetime.combine(latest, datetime.min.time())
