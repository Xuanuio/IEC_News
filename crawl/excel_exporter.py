# -*- coding: utf-8 -*-

from datetime import date
from pathlib import Path
from typing import Dict, List

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from crawl.utils import EXPORT_DIR, ensure_dirs


def export_news_to_excel(rows: List[Dict], output_date: date) -> Path:
    ensure_dirs()
    output_path = EXPORT_DIR / f"international_khcn_{output_date.isoformat()}.xlsx"

    wb = Workbook()
    ws = wb.active
    ws.title = "KHCN quốc tế"

    headers = [
        "STT",
        "Tiêu đề",
        "Tóm tắt",
        "Tờ báo",
        "Link nguồn",
        "Thời gian",
        "Quốc gia",
    ]
    ws.append(headers)

    for index, row in enumerate(rows, start=1):
        ws.append([
            index,
            row.get("title", ""),
            row.get("summary", ""),
            row.get("source", ""),
            "Link",
            row.get("time", ""),
            row.get("country", ""),
        ])

        link_cell = ws.cell(row=ws.max_row, column=5)
        link_cell.hyperlink = row.get("url", "")
        link_cell.style = "Hyperlink"

    header_fill = PatternFill("solid", fgColor="C00000")
    header_font = Font(color="FFFFFF", bold=True)
    thin = Side(style="thin", color="808080")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.border = border
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    widths = {
        "A": 6,
        "B": 45,
        "C": 95,
        "D": 20,
        "E": 12,
        "F": 12,
        "G": 16,
    }
    for column, width in widths.items():
        ws.column_dimensions[column].width = width

    for row_idx in range(2, ws.max_row + 1):
        ws.row_dimensions[row_idx].height = 72

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    wb.save(output_path)
    return output_path
