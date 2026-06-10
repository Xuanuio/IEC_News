# -*- coding: utf-8 -*-

import logging
import time
from datetime import date, datetime
from typing import Dict, Iterable, List, Optional
from urllib.parse import urljoin, urlparse

import feedparser
from bs4 import BeautifulSoup

from crawl.config import STARTUP_KEYWORDS, STARTUP_SOURCES
from crawl.extractor import extract_article_detail, fetch_html
from crawl.startup_classifier import enrich_startup_article
from crawl.utils import (
    clean_text,
    ensure_dirs,
    format_short_date,
    load_seen_urls,
    make_url_key,
    normalize_url,
    parse_datetime,
    save_seen_urls,
)


def is_relevant_startup(title: str, summary: str) -> bool:
    text = f" {title} {summary} ".lower()
    return any(keyword.lower() in text for keyword in STARTUP_KEYWORDS)


def is_in_date_range(dt: datetime, from_date: date, to_date: date) -> bool:
    if not dt:
        return False
    return from_date <= dt.date() <= to_date


def source_matches(source, filters: Optional[Iterable[str]]) -> bool:
    if not filters:
        return True
    source_name = source.name.lower()
    return any(item.lower() in source_name for item in filters)


def crawl_startup_rss(source) -> List[Dict]:
    articles = []

    for rss_url in source.rss_urls:
        try:
            logging.info("Crawl startup RSS: %s | %s", source.name, rss_url)
            feed = feedparser.parse(rss_url)

            for entry in feed.entries:
                title = clean_text(entry.get("title", ""))
                summary = clean_text(entry.get("summary", "") or entry.get("description", ""))
                url = normalize_url(entry.get("link", ""))
                published_at = parse_datetime(
                    entry.get("published") or entry.get("updated") or entry.get("created")
                )

                if not title or not url:
                    continue

                articles.append({
                    "source": source.name,
                    "country": source.country,
                    "title": title,
                    "summary": summary,
                    "url": url,
                    "published_at": published_at,
                })

            time.sleep(0.25)
        except Exception as exc:
            logging.warning("RSS failed %s | %s: %s", source.name, rss_url, exc)

    return articles


def should_skip_url(url: str) -> bool:
    lowered = url.lower()
    skip_parts = [
        "#",
        "mailto:",
        "javascript:",
        "/video/",
        "/photo/",
        "/tag/",
        "/tags/",
        "/author/",
        "/about",
        "/advertise",
        "/contact",
        "/privacy",
        "/terms",
        "/login",
        "/register",
    ]
    return any(part in lowered for part in skip_parts)


def looks_like_article_url(url: str) -> bool:
    lowered = url.lower()
    article_patterns = [
        ".html",
        "/economy/",
        "/business/",
        "/venture/",
        "/startups/",
        "/funding/",
        "/20",
    ]
    return any(pattern in lowered for pattern in article_patterns)


def link_is_startup_candidate(text: str, url: str) -> bool:
    candidate = f" {text} {url} ".lower()
    has_keyword = any(keyword.lower() in candidate for keyword in STARTUP_KEYWORDS)
    return has_keyword and looks_like_article_url(url)


def crawl_startup_page_links(source, max_links: int = 16, max_articles: int = 6) -> List[Dict]:
    articles = []

    for page_url in source.page_urls:
        if len(articles) >= max_articles:
            break

        try:
            logging.info("Crawl startup page: %s | %s", source.name, page_url)
            html = fetch_html(page_url)
            if not html:
                continue

            soup = BeautifulSoup(html, "lxml")
            page_domain = urlparse(page_url).netloc.replace("www.", "")
            links = []

            for a in soup.find_all("a", href=True):
                text = clean_text(a.get_text(" ", strip=True))
                href = a.get("href")

                if not text or len(text) < 18:
                    continue

                url = normalize_url(urljoin(page_url, href))
                if not url.startswith(("http://", "https://")) or should_skip_url(url):
                    continue

                link_domain = urlparse(url).netloc.replace("www.", "")
                if page_domain not in link_domain:
                    continue

                if not link_is_startup_candidate(text, url):
                    continue

                if url in links:
                    continue

                links.append(url)
                if len(links) >= max_links:
                    break

            for url in links:
                if len(articles) >= max_articles:
                    break

                detail = extract_article_detail(url)
                title = detail.get("title", "")
                summary = detail.get("summary", "")
                published_at = detail.get("published_at")

                if not title:
                    continue

                articles.append({
                    "source": source.name,
                    "country": source.country,
                    "title": title,
                    "summary": summary,
                    "url": url,
                    "published_at": published_at,
                })
                time.sleep(0.25)
        except Exception as exc:
            logging.warning("Page crawl failed %s | %s: %s", source.name, page_url, exc)

    return articles


def crawl_startup_news(
    from_date: date,
    to_date: date,
    max_items_per_source: int = 5,
    ignore_seen: bool = False,
    source_filters: Optional[Iterable[str]] = None,
) -> List[Dict]:
    ensure_dirs()
    seen = load_seen_urls()
    final_rows = []

    for source in STARTUP_SOURCES:
        if not source_matches(source, source_filters):
            continue

        logging.info("Start startup source: %s", source.name)
        source_count = 0

        try:
            collected = []
            collected.extend(crawl_startup_rss(source))

            if len(collected) < max_items_per_source:
                collected.extend(
                    crawl_startup_page_links(
                        source,
                        max_links=max(10, max_items_per_source * 5),
                        max_articles=max(max_items_per_source * 2, 4),
                    )
                )

            unique_by_url = {}
            for item in collected:
                url = normalize_url(item.get("url", ""))
                if url:
                    unique_by_url[url] = item

            for url, item in unique_by_url.items():
                if source_count >= max_items_per_source:
                    break

                key = make_url_key(url)
                if not ignore_seen and key in seen:
                    continue

                published_at = item.get("published_at")
                if not published_at or not item.get("summary"):
                    detail = extract_article_detail(url)
                    published_at = published_at or detail.get("published_at")
                    if not item.get("summary"):
                        item["summary"] = detail.get("summary", "")
                    if not item.get("title"):
                        item["title"] = detail.get("title", "")

                if not is_in_date_range(published_at, from_date, to_date):
                    continue

                title = clean_text(item.get("title", ""))
                summary = clean_text(item.get("summary", ""))
                if not title:
                    continue

                if not is_relevant_startup(title, summary):
                    continue

                enriched = enrich_startup_article(title, summary)
                row = {
                    "title": title,
                    "summary": summary,
                    "source": item.get("source", ""),
                    "url": url,
                    "time": format_short_date(published_at),
                    "country": item.get("country", ""),
                    "published_at": published_at.isoformat() if published_at else "",
                    "crawled_at": datetime.now().isoformat(timespec="seconds"),
                    **enriched,
                }

                final_rows.append(row)
                seen[key] = {
                    "url": url,
                    "title": title,
                    "source": row["source"],
                    "country": row["country"],
                    "topic": "startup",
                    "published_at": row["published_at"],
                    "first_seen_at": row["crawled_at"],
                }
                source_count += 1

        except Exception as exc:
            logging.warning("Startup source failed %s: %s", source.name, exc)

        logging.info("%s: %s bài startup mới", source.name, source_count)

    save_seen_urls(seen)
    final_rows.sort(key=lambda x: (x.get("published_at", ""), x.get("source", "")))
    return final_rows
