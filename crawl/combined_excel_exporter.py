# -*- coding: utf-8 -*-

"""Export KHCN and Startup results into one update-able Excel workbook."""

import logging
from datetime import date
from pathlib import Path
from typing import Dict, List, Set, Tuple

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from crawl.utils import EXPORT_DIR, normalize_url, ensure_dirs

COMBINED_FILE_NAME = "international_news_update.xlsx"

KHCN_SHEET = "KHCN quốc tế"
STARTUP_SHEET = "Startup"

KHCN_HEADERS = [
    "STT",
    "Tiêu đề",
    "Tóm tắt",
    "Tờ báo",
    "Link nguồn",
    "Thời gian",
    "Quốc gia",
]

STARTUP_HEADERS = [
    "STT",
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
]

KHCN_WIDTHS = {"A": 6, "B": 45, "C": 95, "D": 20, "E": 12, "F": 12, "G": 16}
STARTUP_WIDTHS = {
    "A": 6,
    "B": 42,
    "C": 78,
    "D": 28,
    "E": 12,
    "F": 12,
    "G": 16,
    "H": 14,
    "I": 20,
    "J": 18,
    "K": 18,
    "L": 28,
    "M": 28,
}

KHCN_HEADER_FILL = PatternFill("solid", fgColor="C00000")
STARTUP_HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(color="FFFFFF", bold=True)
THIN = Side(style="thin", color="808080")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def _read_existing_rows(ws, url_col_index: int) -> Tuple[List[Tuple[list, str]], Set[str]]:
    rows: List[Tuple[list, str]] = []
    urls: Set[str] = set()

    for row in ws.iter_rows(min_row=2, values_only=False):
        values = [cell.value for cell in row]
        link_cell = row[url_col_index - 1]
        url = normalize_url(link_cell.hyperlink.target) if link_cell.hyperlink else ""
        if url:
            urls.add(url)
        rows.append((values, url))

    return rows, urls


def _row_from_khcn(row_dict: Dict, index: int) -> list:
    return [
        index,
        row_dict.get("title", ""),
        row_dict.get("summary", ""),
        row_dict.get("source", ""),
        "Link",
        row_dict.get("time", ""),
        row_dict.get("country", ""),
    ]


def _row_from_startup(row_dict: Dict, index: int) -> list:
    return [
        index,
        row_dict.get("title", ""),
        row_dict.get("summary", ""),
        row_dict.get("source", ""),
        "Link",
        row_dict.get("time", ""),
        row_dict.get("country", ""),
        row_dict.get("news_group", "Startup"),
        row_dict.get("field", ""),
        row_dict.get("funding_stage", ""),
        row_dict.get("funding_amount", ""),
        row_dict.get("investors", ""),
        row_dict.get("article_type", ""),
    ]


def _style_sheet(ws, widths, header_fill, row_height: int) -> None:
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = HEADER_FONT
        cell.border = BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.border = BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    for col_letter, width in widths.items():
        ws.column_dimensions[col_letter].width = width

    for row_idx in range(2, ws.max_row + 1):
        ws.row_dimensions[row_idx].height = row_height

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def _restore_rows(ws, existing_rows: List[Tuple[list, str]], link_col: int) -> int:
    index = 0
    for values, url in existing_rows:
        index += 1
        values[0] = index
        ws.append(values)
        if url:
            link_cell = ws.cell(row=ws.max_row, column=link_col)
            link_cell.hyperlink = url
            link_cell.style = "Hyperlink"
    return index


def _append_rows(ws, rows: List[Dict], existing_urls: Set[str], row_builder, start_index: int) -> Tuple[int, int]:
    index = start_index
    added = 0

    for row_dict in rows:
        url = normalize_url(row_dict.get("url", ""))
        if not url or url in existing_urls:
            continue

        index += 1
        ws.append(row_builder(row_dict, index))
        link_cell = ws.cell(row=ws.max_row, column=5)
        link_cell.hyperlink = url
        link_cell.style = "Hyperlink"
        existing_urls.add(url)
        added += 1

    return index, added


def export_combined_news_to_excel(
    khcn_rows: List[Dict],
    startup_rows: List[Dict],
    output_date: date,
) -> Path:
    del output_date
    ensure_dirs()
    output_path = EXPORT_DIR / COMBINED_FILE_NAME

    existing_khcn_urls: Set[str] = set()
    existing_startup_urls: Set[str] = set()
    existing_khcn_rows: List[Tuple[list, str]] = []
    existing_startup_rows: List[Tuple[list, str]] = []

    if output_path.exists():
        try:
            old_wb = load_workbook(output_path)
            if KHCN_SHEET in old_wb.sheetnames:
                existing_khcn_rows, existing_khcn_urls = _read_existing_rows(old_wb[KHCN_SHEET], 5)
            if STARTUP_SHEET in old_wb.sheetnames:
                existing_startup_rows, existing_startup_urls = _read_existing_rows(old_wb[STARTUP_SHEET], 5)
            old_wb.close()
        except Exception as exc:
            logging.warning("Không đọc được file cập nhật cũ, tạo mới: %s", exc)

    wb = Workbook()

    ws_khcn = wb.active
    ws_khcn.title = KHCN_SHEET
    ws_khcn.append(KHCN_HEADERS)
    khcn_total = _restore_rows(ws_khcn, existing_khcn_rows, 5)
    khcn_total, khcn_added = _append_rows(
        ws_khcn,
        khcn_rows,
        existing_khcn_urls,
        _row_from_khcn,
        khcn_total,
    )
    _style_sheet(ws_khcn, KHCN_WIDTHS, KHCN_HEADER_FILL, row_height=72)

    ws_startup = wb.create_sheet(STARTUP_SHEET)
    ws_startup.append(STARTUP_HEADERS)
    startup_total = _restore_rows(ws_startup, existing_startup_rows, 5)
    startup_total, startup_added = _append_rows(
        ws_startup,
        startup_rows,
        existing_startup_urls,
        _row_from_startup,
        startup_total,
    )
    _style_sheet(ws_startup, STARTUP_WIDTHS, STARTUP_HEADER_FILL, row_height=76)

    wb.save(output_path)
    logging.info(
        "Đã cập nhật %s: +%d KHCN (tổng %d), +%d Startup (tổng %d)",
        output_path.name,
        khcn_added,
        khcn_total,
        startup_added,
        startup_total,
    )
    return output_path
