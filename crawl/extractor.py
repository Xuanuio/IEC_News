# -*- coding: utf-8 -*-

import logging
import re
from typing import Dict, Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from crawl.utils import clean_text, parse_datetime


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9,vi;q=0.8",
}

SITE_SELECTORS = {
    "vietnamnet.vn": {
        "summary": [".maincontent .bold", ".content-detail .bold", ".article-detail .bold", ".summary"],
        "content": [".maincontent p", ".content-detail p", "article p"],
    },
    "vietnamnews.vn": {
        "summary": [".article__summary", ".sapo", ".summary"],
        "content": [".article__body p", ".content p", "article p"],
    },
    "baodautu.vn": {
        "summary": [".sapo", ".lead", ".article-summary", ".detail-sapo"],
        "content": [".detail-content p", ".article-content p", "article p"],
    },
    "nhandan.vn": {
        "summary": [".article__sapo", ".sapo", ".box-des-detail", ".summary"],
        "content": [".article__body p", ".detail-content p", "article p"],
    },
    "techcrunch.com": {
        "summary": [".wp-block-post-excerpt", ".article__byline + p", ".entry-content p"],
        "content": [".entry-content p", "article p"],
    },
    "news.crunchbase.com": {
        "summary": [".entry-content > p", ".post-content > p"],
        "content": [".entry-content p", ".post-content p", "article p"],
    },
    "dealstreetasia.com": {
        "summary": [".story-content p", ".article-content p", ".post-content p"],
        "content": [".story-content p", ".article-content p", "article p"],
    },
    "eu-startups.com": {
        "summary": [".entry-content > p", ".td-post-content > p"],
        "content": [".entry-content p", ".td-post-content p", "article p"],
    },
    "sifted.eu": {
        "summary": ["article p", ".article__body p"],
        "content": ["article p", ".article__body p"],
    },
    "tech.eu": {
        "summary": [".entry-content > p", ".article-content p"],
        "content": [".entry-content p", ".article-content p", "article p"],
    },
}


def fetch_html(url: str, timeout: int = 10) -> Optional[str]:
    try:
        response = requests.get(url, headers=HEADERS, timeout=timeout)
        if response.status_code >= 400:
            logging.warning("HTTP %s: %s", response.status_code, url)
            return None

        response.encoding = response.apparent_encoding or "utf-8"
        return response.text

    except Exception as exc:
        logging.warning("Request failed %s: %s", url, exc)
        return None


def source_domain(url: str) -> str:
    return urlparse(url).netloc.lower().replace("www.", "")


def extract_title(soup: BeautifulSoup) -> str:
    selectors = [
        ("meta", {"property": "og:title"}),
        ("meta", {"name": "twitter:title"}),
    ]

    for name, attrs in selectors:
        tag = soup.find(name, attrs)
        if tag and tag.get("content"):
            return clean_text(tag.get("content"))

    h1 = soup.find("h1")
    if h1:
        return clean_text(h1.get_text(" ", strip=True))

    if soup.title:
        return clean_text(soup.title.get_text(" ", strip=True))

    return ""


def clean_summary_candidate(text: str) -> str:
    text = clean_text(text)
    prefixes = ["summary", "description"]
    lower = text.lower()
    for prefix in prefixes:
        if lower.startswith(prefix + ":"):
            return text[len(prefix) + 1 :].strip()
    return text


def first_text_from_selectors(soup: BeautifulSoup, selectors) -> str:
    for selector in selectors:
        for tag in soup.select(selector):
            text = clean_summary_candidate(tag.get_text(" ", strip=True))
            if len(text) >= 40 and not is_boilerplate(text):
                return text
    return ""


def is_boilerplate(text: str) -> bool:
    lower = text.lower()
    bad_patterns = [
        "sign up",
        "subscribe",
        "advertisement",
        "cookie",
        "all rights reserved",
        "follow us",
        "read more",
        "đăng ký",
        "quảng cáo",
        "bản quyền",
    ]
    return any(pattern in lower for pattern in bad_patterns)


def extract_summary_or_first_paragraph(soup: BeautifulSoup, url: str = "") -> str:
    meta_selectors = [
        ("meta", {"name": "description"}),
        ("meta", {"property": "og:description"}),
        ("meta", {"name": "twitter:description"}),
    ]

    for name, attrs in meta_selectors:
        tag = soup.find(name, attrs)
        if tag and tag.get("content"):
            summary = clean_summary_candidate(tag.get("content"))
            if summary:
                return summary

    domain = source_domain(url)
    site_rules = SITE_SELECTORS.get(domain, {})
    summary = first_text_from_selectors(soup, site_rules.get("summary", []))
    if summary:
        return summary

    generic_summary_selectors = [
        ".standfirst",
        ".article__standfirst",
        ".article-body__summary",
        ".summary",
        ".sapo",
        ".lead",
        ".intro",
        ".description",
        ".short_intro",
        ".article__sapo",
    ]
    summary = first_text_from_selectors(soup, generic_summary_selectors)
    if summary:
        return summary

    content_selectors = site_rules.get("content", [])
    first_paragraph = first_text_from_selectors(soup, content_selectors)
    if first_paragraph:
        return first_paragraph

    for p in soup.find_all("p"):
        paragraph = clean_summary_candidate(p.get_text(" ", strip=True))
        if len(paragraph) >= 60 and not is_boilerplate(paragraph):
            return paragraph

    return ""


def extract_published_at(soup: BeautifulSoup):
    selectors = [
        ("meta", {"property": "article:published_time"}),
        ("meta", {"name": "pubdate"}),
        ("meta", {"name": "date"}),
        ("meta", {"name": "DC.date.issued"}),
        ("meta", {"itemprop": "datePublished"}),
        ("meta", {"property": "og:updated_time"}),
    ]

    for name, attrs in selectors:
        tag = soup.find(name, attrs)
        if tag and tag.get("content"):
            dt = parse_datetime(tag.get("content"))
            if dt:
                return dt

    for time_tag in soup.find_all("time"):
        if time_tag.get("datetime"):
            dt = parse_datetime(time_tag.get("datetime"))
            if dt:
                return dt

        text = clean_text(time_tag.get_text(" ", strip=True))
        dt = parse_datetime(text)
        if dt:
            return dt

    date_selectors = [
        ".time",
        ".date",
        ".datetime",
        ".article-date",
        ".detail-time",
        ".post-date",
        ".article__time",
        ".bread-crumb-detail__time",
        ".article-detail-author__time",
        ".author-time",
    ]
    for selector in date_selectors:
        for tag in soup.select(selector):
            dt = parse_datetime(tag.get_text(" ", strip=True))
            if dt:
                return dt

    text = clean_text(soup.get_text(" ", strip=True))
    for pattern in [
        r"\d{1,2}/\d{1,2}/\d{4}\s*[-,]?\s*\d{1,2}:\d{2}",
        r"\d{1,2}/\d{1,2}/\d{4}",
        r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},\s+\d{4}\s*[-,]?\s*\d{1,2}:\d{2}",
    ]:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            dt = parse_datetime(match.group(0))
            if dt:
                return dt

    return None


def extract_article_detail(url: str) -> Dict:
    html = fetch_html(url)
    if not html:
        return {
            "title": "",
            "summary": "",
            "published_at": None,
        }

    try:
        soup = BeautifulSoup(html, "lxml")
        return {
            "title": extract_title(soup),
            "summary": extract_summary_or_first_paragraph(soup, url),
            "published_at": extract_published_at(soup),
        }
    except Exception as exc:
        logging.warning("Extract failed %s: %s", url, exc)
        return {
            "title": "",
            "summary": "",
            "published_at": None,
        }
