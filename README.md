# International News Crawler

Python crawler tự động thu thập tin KHCN quốc tế và tin Startup / Khởi nghiệp / Đổi mới sáng tạo từ các nguồn báo đã chọn, chuẩn hóa dữ liệu và xuất Excel.

## Tính năng

- Crawl theo khoảng ngày bằng `--from-date`, `--to-date`.
- Chọn nhóm tin bằng `--topic all|khcn|startup`.
- Chống trùng URL bằng `data/master/international_seen_urls.json`.
- Xuất Excel vào `data/exports/`.
- Hỗ trợ file tổng hợp cập nhật liên tục bằng `--update`, gom KHCN và Startup trong một sheet.
- Giới hạn số tin nước ngoài trong file update theo từng quốc gia/ngày, giữ toàn bộ tin Việt Nam.
- Không để lỗi một nguồn làm dừng toàn bộ chương trình.
- Tối ưu chạy trên Windows PowerShell với UTF-8.

## Cài đặt

```powershell
.\setup_env.ps1
```

## Chạy nhanh

Crawl cả KHCN và Startup:

```powershell
.\run_daily.ps1
```

Chỉ crawl Startup:

```powershell
.\run_daily.ps1 --topic startup
```

Crawl theo ngày:

```powershell
.\run_daily.ps1 --topic startup --from-date 2026-06-01 --to-date 2026-06-10
```

Cập nhật vào một file tổng hợp:

```powershell
.\run_daily.ps1 --update
```

## File đầu ra

```text
data/exports/international_khcn_YYYY-MM-DD.xlsx
data/exports/international_startup_YYYY-MM-DD.xlsx
data/exports/international_news_update.xlsx
```

`international_news_update.xlsx` dùng sheet `Tin tức tổng hợp`, có cột `Tag` để phân biệt `KHCN` và `Startup`.

## Nguồn Startup

- VietnamNet Startup
- Vietnam News Startup
- Báo Đầu tư - Không gian khởi nghiệp
- Nhân Dân - Khởi nghiệp đổi mới sáng tạo
- TechCrunch Startups
- TechCrunch Funding
- Crunchbase News
- DealStreetAsia Vietnam
- EU-Startups
- Sifted
- Tech.eu

## Tài liệu

- [Hướng dẫn sử dụng](docs/USAGE.md)
- [Kiến trúc crawler](docs/ARCHITECTURE.md)

## Cấu trúc chính

```text
crawl/
  config.py
  extractor.py
  international_crawler.py
  startup_crawler.py
  startup_classifier.py
  excel_exporter.py
  startup_excel_exporter.py
  combined_excel_exporter.py
scripts/
  run_international_crawl.py
main.py
run_daily.ps1
setup_env.ps1
```
