# -*- coding: utf-8 -*-

"""Export KHCN and Startup results into one update-able Excel workbook."""

import logging
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from crawl.config import (
    INTERNATIONAL_SOURCES,
    MAX_FOREIGN_NEWS_PER_COUNTRY_PER_DAY,
    STARTUP_SOURCES,
)
from crawl.utils import (
    EXPORT_DIR,
    clean_text,
    ensure_dirs,
    is_vietnam_country,
    normalize_country_name,
    normalize_url,
    parse_datetime,
)

COMBINED_FILE_NAME = "international_news_update.xlsx"

COMBINED_SHEET = "Tin tức tổng hợp"
LEGACY_KHCN_SHEET = "KHCN quốc tế"
LEGACY_STARTUP_SHEET = "Startup"

COMBINED_HEADERS = [
    "STT",
    "Ngày cập nhật",
    "Tag",
    "Tiêu đề",
    "Tóm tắt",
    "Tờ báo",
    "Link nguồn",
    "Thời gian",
    "Quốc gia",
    "Nhóm tin",
    "Lĩnh vực",
    "Giai đoạn gọi vốn",
    "Số tiền gọi vốn",
    "Nhà đầu tư",
    "Loại bài",
    "Nguồn crawler",
]

COMBINED_WIDTHS = {
    "A": 6,
    "B": 14,
    "C": 12,
    "D": 45,
    "E": 90,
    "F": 24,
    "G": 38,
    "H": 12,
    "I": 16,
    "J": 18,
    "K": 20,
    "L": 18,
    "M": 18,
    "N": 28,
    "O": 28,
    "P": 18,
}

HEADER_FILL = PatternFill("solid", fgColor="305496")
HEADER_FONT = Font(color="FFFFFF", bold=True)
THIN = Side(style="thin", color="808080")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

SOURCE_PRIORITY: Dict[str, int] = {}
for source in [*INTERNATIONAL_SOURCES, *STARTUP_SOURCES]:
    SOURCE_PRIORITY.setdefault(source.name, len(SOURCE_PRIORITY))


def _as_text(value: Any) -> str:
    return clean_text(value)


def _date_text(value: Any, fallback: date) -> str:
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()

    text = _as_text(value)
    if not text:
        return fallback.isoformat()

    try:
        return datetime.fromisoformat(text).date().isoformat()
    except ValueError:
        parsed = parse_datetime(text)
        return parsed.date().isoformat() if parsed else fallback.isoformat()


def _header_map(ws) -> Dict[str, int]:
    return {
        _as_text(cell.value): index
        for index, cell in enumerate(ws[1], start=1)
        if _as_text(cell.value)
    }


def _cell_value(row, index: Optional[int]) -> Any:
    if not index or index < 1 or index > len(row):
        return ""
    return row[index - 1].value


def _link_from_cell(row, index: Optional[int]) -> str:
    if not index or index < 1 or index > len(row):
        return ""

    cell = row[index - 1]
    if cell.hyperlink and cell.hyperlink.target:
        return normalize_url(cell.hyperlink.target)

    value = _as_text(cell.value)
    if value.startswith(("http://", "https://")):
        return normalize_url(value)
    return ""


def _get_by_header(row, headers: Dict[str, int], name: str) -> Any:
    return _cell_value(row, headers.get(name))


def _get_link_by_header(row, headers: Dict[str, int], name: str) -> str:
    return _link_from_cell(row, headers.get(name))


def _normalize_record(
    row_dict: Dict[str, Any],
    default_tag: str,
    output_date: date,
    default_crawler: str,
) -> Dict[str, str]:
    tag = _as_text(row_dict.get("tag") or row_dict.get("Tag") or default_tag)
    if tag.lower() == "startup":
        tag = "Startup"
    else:
        tag = "KHCN"

    country = normalize_country_name(row_dict.get("country") or row_dict.get("Quốc gia") or "")
    url = normalize_url(row_dict.get("url") or row_dict.get("Link nguồn") or "")
    update_date = _date_text(
        row_dict.get("update_date") or row_dict.get("Ngày cập nhật"),
        output_date,
    )

    return {
        "update_date": update_date,
        "tag": tag,
        "title": _as_text(row_dict.get("title") or row_dict.get("Tiêu đề")),
        "summary": _as_text(row_dict.get("summary") or row_dict.get("Tóm tắt")),
        "source": _as_text(row_dict.get("source") or row_dict.get("Tờ báo")),
        "url": url,
        "time": _as_text(row_dict.get("time") or row_dict.get("Thời gian")),
        "country": country,
        "news_group": _as_text(
            row_dict.get("news_group")
            or row_dict.get("Nhóm tin")
            or ("Startup" if tag == "Startup" else "KHCN quốc tế")
        ),
        "field": _as_text(row_dict.get("field") or row_dict.get("Lĩnh vực")),
        "funding_stage": _as_text(
            row_dict.get("funding_stage") or row_dict.get("Giai đoạn gọi vốn")
        ),
        "funding_amount": _as_text(
            row_dict.get("funding_amount") or row_dict.get("Số tiền gọi vốn")
        ),
        "investors": _as_text(row_dict.get("investors") or row_dict.get("Nhà đầu tư")),
        "article_type": _as_text(row_dict.get("article_type") or row_dict.get("Loại bài")),
        "crawler_source": _as_text(
            row_dict.get("crawler_source")
            or row_dict.get("Nguồn crawler")
            or default_crawler
        ),
        "published_at": _as_text(row_dict.get("published_at")),
        "crawled_at": _as_text(row_dict.get("crawled_at")),
    }


def _record_from_sheet_row(
    row,
    headers: Dict[str, int],
    default_tag: str,
    output_date: date,
    default_crawler: str,
) -> Optional[Dict[str, str]]:
    row_dict = {
        "Ngày cập nhật": _get_by_header(row, headers, "Ngày cập nhật"),
        "Tag": _get_by_header(row, headers, "Tag"),
        "Tiêu đề": _get_by_header(row, headers, "Tiêu đề"),
        "Tóm tắt": _get_by_header(row, headers, "Tóm tắt"),
        "Tờ báo": _get_by_header(row, headers, "Tờ báo"),
        "Link nguồn": _get_link_by_header(row, headers, "Link nguồn")
        or _get_by_header(row, headers, "Link nguồn"),
        "Thời gian": _get_by_header(row, headers, "Thời gian"),
        "Quốc gia": _get_by_header(row, headers, "Quốc gia"),
        "Nhóm tin": _get_by_header(row, headers, "Nhóm tin"),
        "Lĩnh vực": _get_by_header(row, headers, "Lĩnh vực"),
        "Giai đoạn gọi vốn": _get_by_header(row, headers, "Giai đoạn gọi vốn"),
        "Số tiền gọi vốn": _get_by_header(row, headers, "Số tiền gọi vốn"),
        "Nhà đầu tư": _get_by_header(row, headers, "Nhà đầu tư"),
        "Loại bài": _get_by_header(row, headers, "Loại bài"),
        "Nguồn crawler": _get_by_header(row, headers, "Nguồn crawler"),
    }
    record = _normalize_record(row_dict, default_tag, output_date, default_crawler)
    if not any(record.get(key) for key in ["title", "summary", "url", "source"]):
        return None
    return record


def _read_sheet_records(
    wb,
    sheet_name: str,
    default_tag: str,
    output_date: date,
    default_crawler: str,
) -> List[Dict[str, str]]:
    if sheet_name not in wb.sheetnames:
        return []

    ws = wb[sheet_name]
    if ws.max_row < 2:
        return []

    headers = _header_map(ws)
    records = []
    for row in ws.iter_rows(min_row=2, values_only=False):
        record = _record_from_sheet_row(row, headers, default_tag, output_date, default_crawler)
        if record:
            records.append(record)
    return records


def _dedupe_key(record: Dict[str, str]) -> Tuple[str, ...]:
    url = normalize_url(record.get("url", ""))
    if url:
        return ("url", url)

    return (
        "fallback",
        _as_text(record.get("title")).lower(),
        _as_text(record.get("source")).lower(),
        _as_text(record.get("time")).lower(),
        _as_text(record.get("country")).lower(),
    )


def _parse_datetime_for_sort(value: str) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return parse_datetime(value)


def _date_ordinal(value: str) -> int:
    parsed = _parse_datetime_for_sort(value)
    return parsed.date().toordinal() if parsed else 0


def _timestamp_value(value: str) -> float:
    parsed = _parse_datetime_for_sort(value)
    return parsed.timestamp() if parsed else 0.0


def _record_quality_key(record: Dict[str, str]) -> Tuple[int, int, int, float, float]:
    summary_len = min(len(record.get("summary", "")), 600)
    clear_title = int(len(record.get("title", "")) >= 25)
    source_rank = SOURCE_PRIORITY.get(record.get("source", ""), len(SOURCE_PRIORITY) + 100)
    published_ts = _timestamp_value(record.get("published_at", ""))
    crawled_ts = _timestamp_value(record.get("crawled_at", ""))
    return (summary_len, clear_title, -source_rank, published_ts, crawled_ts)


def _dedupe_records(records: Iterable[Dict[str, str]]) -> List[Dict[str, str]]:
    deduped: Dict[Tuple[str, ...], Dict[str, str]] = {}
    for record in records:
        key = _dedupe_key(record)
        existing = deduped.get(key)
        if existing is None or _record_quality_key(record) > _record_quality_key(existing):
            deduped[key] = record
    return list(deduped.values())


def _apply_foreign_country_quota(
    records: List[Dict[str, str]],
    max_per_country_per_day: int = MAX_FOREIGN_NEWS_PER_COUNTRY_PER_DAY,
) -> Tuple[List[Dict[str, str]], int]:
    if max_per_country_per_day < 0:
        return records, 0

    kept: List[Dict[str, str]] = []
    foreign_groups: Dict[Tuple[str, str], List[Dict[str, str]]] = {}

    for record in records:
        country = normalize_country_name(record.get("country", ""))
        record["country"] = country
        if is_vietnam_country(country):
            kept.append(record)
            continue

        key = (record.get("update_date", ""), country)
        foreign_groups.setdefault(key, []).append(record)

    removed = 0
    for group_records in foreign_groups.values():
        selected = sorted(group_records, key=_record_quality_key, reverse=True)[
            :max_per_country_per_day
        ]
        kept.extend(selected)
        removed += max(0, len(group_records) - len(selected))

    return kept, removed


def _sort_records(records: Iterable[Dict[str, str]]) -> List[Dict[str, str]]:
    tag_order = {"KHCN": 0, "Startup": 1}

    return sorted(
        records,
        key=lambda record: (
            -_date_ordinal(record.get("update_date", "")),
            0 if is_vietnam_country(record.get("country", "")) else 1,
            tag_order.get(record.get("tag", ""), 99),
            -_timestamp_value(record.get("published_at", "")),
            record.get("source", ""),
            record.get("title", ""),
        ),
    )


def _row_values(record: Dict[str, str], index: int) -> List[str]:
    return [
        index,
        record.get("update_date", ""),
        record.get("tag", ""),
        record.get("title", ""),
        record.get("summary", ""),
        record.get("source", ""),
        record.get("url", ""),
        record.get("time", ""),
        record.get("country", ""),
        record.get("news_group", ""),
        record.get("field", ""),
        record.get("funding_stage", ""),
        record.get("funding_amount", ""),
        record.get("investors", ""),
        record.get("article_type", ""),
        record.get("crawler_source", ""),
    ]


def _style_sheet(ws) -> None:
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.border = BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.border = BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    for column, width in COMBINED_WIDTHS.items():
        ws.column_dimensions[column].width = width

    for row_idx in range(2, ws.max_row + 1):
        ws.row_dimensions[row_idx].height = 72

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def _write_combined_sheet(wb: Workbook, records: List[Dict[str, str]]) -> None:
    ws = wb.active
    ws.title = COMBINED_SHEET
    ws.append(COMBINED_HEADERS)

    for index, record in enumerate(records, start=1):
        ws.append(_row_values(record, index))
        url = normalize_url(record.get("url", ""))
        if url:
            link_cell = ws.cell(row=ws.max_row, column=7)
            link_cell.hyperlink = url
            link_cell.style = "Hyperlink"

    _style_sheet(ws)


def _read_existing_records(output_path: Path, output_date: date) -> List[Dict[str, str]]:
    if not output_path.exists():
        return []

    try:
        old_wb = load_workbook(output_path)
    except Exception as exc:
        logging.warning("Không đọc được file cập nhật cũ, tạo mới: %s", exc)
        return []

    try:
        records: List[Dict[str, str]] = []
        records.extend(
            _read_sheet_records(
                old_wb,
                COMBINED_SHEET,
                default_tag="KHCN",
                output_date=output_date,
                default_crawler="combined_excel_exporter",
            )
        )
        records.extend(
            _read_sheet_records(
                old_wb,
                LEGACY_KHCN_SHEET,
                default_tag="KHCN",
                output_date=output_date,
                default_crawler="international_crawler",
            )
        )
        records.extend(
            _read_sheet_records(
                old_wb,
                LEGACY_STARTUP_SHEET,
                default_tag="Startup",
                output_date=output_date,
                default_crawler="startup_crawler",
            )
        )
        return records
    finally:
        old_wb.close()


def export_combined_news_to_excel(
    khcn_rows: List[Dict],
    startup_rows: List[Dict],
    output_date: date,
) -> Path:
    ensure_dirs()
    output_path = EXPORT_DIR / COMBINED_FILE_NAME

    existing_records = _read_existing_records(output_path, output_date)
    new_records = [
        *[
            _normalize_record(row, "KHCN", output_date, "international_crawler")
            for row in khcn_rows
        ],
        *[
            _normalize_record(row, "Startup", output_date, "startup_crawler")
            for row in startup_rows
        ],
    ]

    before_dedupe = len(existing_records) + len(new_records)
    merged_records = _dedupe_records([*existing_records, *new_records])
    quota_records, quota_removed = _apply_foreign_country_quota(merged_records)
    sorted_records = _sort_records(quota_records)

    wb = Workbook()
    _write_combined_sheet(wb, sorted_records)
    wb.save(output_path)

    logging.info(
        "Đã cập nhật %s: %d dòng nguồn, %d sau dedupe, bỏ %d tin nước ngoài vượt quota, còn %d dòng",
        output_path.name,
        before_dedupe,
        len(merged_records),
        quota_removed,
        len(sorted_records),
    )
    return output_path
