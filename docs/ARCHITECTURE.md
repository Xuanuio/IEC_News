# Kiến Trúc Crawler

## Luồng tổng quát

```text
run_daily.ps1
  -> main.py
  -> scripts/run_international_crawl.py
  -> crawler theo topic
  -> extractor
  -> classifier enrich dữ liệu
  -> Excel exporter
```

## Module chính

- `crawl/config.py`: khai báo nguồn tin KHCN, nguồn Startup và keyword liên quan.
- `crawl/extractor.py`: tải HTML, lấy `title`, `summary`, `published_at` từ metadata hoặc nội dung trang.
- `crawl/international_crawler.py`: crawl nhóm KHCN.
- `crawl/startup_crawler.py`: crawl nhóm Startup.
- `crawl/startup_classifier.py`: phân loại loại bài, lĩnh vực, giai đoạn gọi vốn, số tiền và nhà đầu tư bằng keyword/regex.
- `crawl/excel_exporter.py`: xuất Excel KHCN.
- `crawl/startup_excel_exporter.py`: xuất Excel Startup.
- `crawl/combined_excel_exporter.py`: cập nhật workbook tổng hợp một sheet, migrate format cũ, dedupe và lọc quota tin nước ngoài.
- `crawl/utils.py`: chuẩn hóa URL, parse ngày, quản lý thư mục và file seen URLs.

## Chống trùng

Crawler chuẩn hóa URL trước khi hash:

- bỏ fragment `#...`
- bỏ tracking query như `utm_*`, `fbclid`, `gclid`, `ref`
- bỏ trailing slash ở path

Key URL được lưu trong:

```text
data/master/international_seen_urls.json
```

## Xử lý lỗi

Mỗi nguồn được bọc lỗi riêng. Nếu một nguồn timeout, HTTP 403 hoặc HTML thiếu dữ liệu, crawler ghi warning vào log và tiếp tục nguồn tiếp theo.

## Excel

Các file Excel được tạo bằng `openpyxl`, có:

- header có màu
- hyperlink ở cột `Link nguồn`
- wrap text
- freeze hàng tiêu đề
- auto filter

File `data/exports/international_news_update.xlsx` dùng sheet `Tin tức tổng hợp`, gom KHCN và Startup trong cùng một bảng. Nếu gặp file cũ có sheet `KHCN quốc tế` và `Startup`, exporter sẽ đọc hai sheet cũ, chuẩn hóa về schema mới, dedupe rồi lưu lại workbook chỉ còn sheet tổng hợp.

## Thêm nguồn mới

Thêm một `NewsSource` trong `crawl/config.py`:

```python
NewsSource(
    name="Tên nguồn",
    country="Quốc gia",
    rss_urls=["https://example.com/feed/"],
    page_urls=["https://example.com/startups/"],
)
```

Nếu HTML của nguồn mới khác biệt, bổ sung selector theo domain trong `SITE_SELECTORS` của `crawl/extractor.py`.
