# Hướng Dẫn Sử Dụng

## Cài đặt môi trường

Chạy một lần:

```powershell
.\setup_env.ps1
```

Script sẽ ưu tiên tạo/cập nhật conda environment tên `crawl`. Nếu máy không có conda, script tạo virtualenv dự phòng tại `.venv_crawl`.

## Chạy hằng ngày

Crawl cả KHCN và Startup:

```powershell
.\run_daily.ps1
```

Chỉ crawl Startup:

```powershell
.\run_daily.ps1 --topic startup
```

Chỉ crawl KHCN:

```powershell
.\run_daily.ps1 --topic khcn
```

## Chạy theo khoảng ngày

```powershell
.\run_daily.ps1 --topic startup --from-date 2026-06-01 --to-date 2026-06-10
```

## Cập nhật vào một file tổng hợp

```powershell
.\run_daily.ps1 --update
```

File đầu ra:

```text
data/exports/international_news_update.xlsx
```

File có một sheet:

- `Tin tức tổng hợp`

Sheet này chứa cả KHCN và Startup, phân biệt bằng cột `Tag`.

## Chống trùng URL

URL đã crawl được lưu tại:

```text
data/master/international_seen_urls.json
```

Muốn crawl lại các link đã lưu:

```powershell
.\run_daily.ps1 --topic startup --ignore-seen
```

## Test nhanh nguồn cụ thể

```powershell
.\run_daily.ps1 --topic startup --source-filter "VietnamNet,TechCrunch" --max-items-per-source 1 --ignore-seen
```

## File đầu ra

```text
data/exports/international_khcn_YYYY-MM-DD.xlsx
data/exports/international_startup_YYYY-MM-DD.xlsx
data/exports/international_news_update.xlsx
```
