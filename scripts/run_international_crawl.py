# -*- coding: utf-8 -*-

import argparse
import logging
from datetime import datetime, timedelta
from typing import List, Optional

from crawl.combined_excel_exporter import export_combined_news_to_excel
from crawl.excel_exporter import export_news_to_excel
from crawl.international_crawler import crawl_international_news
from crawl.startup_crawler import crawl_startup_news
from crawl.startup_excel_exporter import export_startup_news_to_excel
from crawl.utils import LOG_DIR, SEEN_FILE, ensure_dirs, get_last_crawled_date


def setup_logging() -> None:
    ensure_dirs()
    log_file = LOG_DIR / "international_crawler.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )


def parse_args():
    parser = argparse.ArgumentParser(
        description="Crawl tin KHCN và Startup quốc tế, sau đó xuất ra Excel."
    )
    parser.add_argument(
        "--topic",
        choices=["all", "khcn", "startup"],
        default="all",
        help="Nhóm tin cần crawl. Mặc định: all.",
    )
    parser.add_argument(
        "--from-date",
        type=str,
        default=None,
        help="Ngày bắt đầu, định dạng YYYY-MM-DD. Mặc định: hôm qua.",
    )
    parser.add_argument(
        "--to-date",
        type=str,
        default=None,
        help="Ngày kết thúc, định dạng YYYY-MM-DD. Mặc định: hôm nay.",
    )
    parser.add_argument(
        "--max-items-per-source",
        type=int,
        default=5,
        help="Số bài tối đa lấy ở mỗi tờ báo.",
    )
    parser.add_argument(
        "--ignore-seen",
        action="store_true",
        help="Bỏ qua log chống trùng để crawl lại các link đã lưu.",
    )
    parser.add_argument(
        "--source-filter",
        type=str,
        default=None,
        help="Tùy chọn test nhanh: lọc tên nguồn, phân tách bằng dấu phẩy.",
    )
    parser.add_argument(
        "--update",
        action="store_true",
        help=(
            "Crawl theo --topic từ ngày cuối cùng gần nhất đến hôm nay, "
            "ghi vào chung 1 file Excel cập nhật (international_news_update.xlsx)."
        ),
    )
    return parser.parse_args()


def parse_date_arg(value: str):
    return datetime.strptime(value, "%Y-%m-%d").date()


def parse_source_filter(value: Optional[str]) -> Optional[List[str]]:
    if not value:
        return None
    return [item.strip() for item in value.split(",") if item.strip()]


def main() -> None:
    setup_logging()
    args = parse_args()

    today = datetime.now().date()

    # ── --update mode ──────────────────────────────────────────────────
    if args.update:
        last_dt = get_last_crawled_date()
        if last_dt is not None:
            from_date = last_dt.date()
        else:
            from_date = today - timedelta(days=1)

        to_date = today
        logging.info(
            "[UPDATE] Crawl từ %s đến %s | topic=%s",
            from_date.isoformat(),
            to_date.isoformat(),
            args.topic,
        )

        khcn_rows = []
        startup_rows = []

        if args.topic in ["all", "khcn"]:
            khcn_rows = crawl_international_news(
                from_date=from_date,
                to_date=to_date,
                max_items_per_source=args.max_items_per_source,
                ignore_seen=args.ignore_seen,
            )

        if args.topic in ["all", "startup"]:
            startup_rows = crawl_startup_news(
                from_date=from_date,
                to_date=to_date,
                max_items_per_source=args.max_items_per_source,
                ignore_seen=args.ignore_seen,
                source_filters=parse_source_filter(args.source_filter),
            )

        combined_path = export_combined_news_to_excel(khcn_rows, startup_rows, today)

        print(f"KHCN: đã crawl {len(khcn_rows)} bài mới.")
        print(f"Startup: đã crawl {len(startup_rows)} bài mới.")
        print(f"File Excel tổng hợp: {combined_path}")
        print(f"Log chống trùng URL: {SEEN_FILE}")
        return

    # ── normal mode (giữ nguyên logic cũ) ──────────────────────────────
    from_date = parse_date_arg(args.from_date) if args.from_date else today - timedelta(days=1)
    to_date = parse_date_arg(args.to_date) if args.to_date else today
    source_filters = parse_source_filter(args.source_filter)

    logging.info("Crawl từ %s đến %s | topic=%s", from_date.isoformat(), to_date.isoformat(), args.topic)

    output_paths = []

    if args.topic in ["all", "khcn"]:
        khcn_rows = crawl_international_news(
            from_date=from_date,
            to_date=to_date,
            max_items_per_source=args.max_items_per_source,
            ignore_seen=args.ignore_seen,
        )
        khcn_path = export_news_to_excel(khcn_rows, today)
        output_paths.append(("KHCN", khcn_path, len(khcn_rows)))

    if args.topic in ["all", "startup"]:
        startup_rows = crawl_startup_news(
            from_date=from_date,
            to_date=to_date,
            max_items_per_source=args.max_items_per_source,
            ignore_seen=args.ignore_seen,
            source_filters=source_filters,
        )
        startup_path = export_startup_news_to_excel(startup_rows, today)
        output_paths.append(("Startup", startup_path, len(startup_rows)))

    for topic, path, count in output_paths:
        print(f"{topic}: đã crawl {count} bài.")
        print(f"File Excel {topic}: {path}")

    print(f"Log chống trùng URL: {SEEN_FILE}")


if __name__ == "__main__":
    main()
