# -*- coding: utf-8 -*-

import re
from typing import Dict

from crawl.utils import clean_text


ARTICLE_TYPE_RULES = [
    (
        "Funding / Gọi vốn",
        [
            "pre-seed",
            "seed",
            "series a",
            "series b",
            "series c",
            "series d",
            "funding",
            "raises",
            "raised",
            "raise",
            "gọi vốn",
            "huy động vốn",
            "rót vốn",
            "đầu tư",
        ],
    ),
    (
        "Quỹ đầu tư / VC",
        [
            "venture capital",
            " vc ",
            "investor",
            "investors",
            "investment fund",
            "quỹ đầu tư",
            "vốn mạo hiểm",
            "nhà đầu tư",
        ],
    ),
    (
        "M&A / IPO / Unicorn",
        [
            "ipo",
            "m&a",
            "merger",
            "acquisition",
            "acquires",
            "acquired",
            "unicorn",
            "kỳ lân",
            "sáp nhập",
            "mua lại",
        ],
    ),
    (
        "Chính sách khởi nghiệp",
        [
            "policy",
            "government",
            "strategy",
            "national strategy",
            "chính sách",
            "chiến lược quốc gia",
            "chính phủ",
            "nghị quyết",
            "sandbox",
        ],
    ),
    (
        "Sự kiện / Cuộc thi startup",
        [
            "accelerator",
            "incubator",
            "competition",
            "startup wheel",
            "demo day",
            "pitch",
            "ươm tạo",
            "tăng tốc",
            "cuộc thi",
            "sự kiện",
        ],
    ),
]

FIELD_RULES = [
    ("AI", [" ai ", "artificial intelligence", "genai", "machine learning", "trí tuệ nhân tạo"]),
    ("Fintech", ["fintech", "payment", "banking", "crypto", "blockchain", "tài chính"]),
    ("Healthtech", ["healthtech", "health care", "healthcare", "medical", "y tế"]),
    ("Edtech", ["edtech", "education", "learning", "giáo dục"]),
    ("Climate / Greentech", ["climate", "green", "sustainability", "clean energy", "net zero", "khí hậu", "xanh"]),
    ("E-commerce / Retail", ["e-commerce", "ecommerce", "retail", "thương mại điện tử", "bán lẻ"]),
    ("SaaS / Enterprise", ["saas", "enterprise", "b2b", "software", "cloud", "doanh nghiệp"]),
    ("Deeptech", ["deeptech", "chip", "semiconductor", "robot", "quantum", "bán dẫn"]),
    ("Logistics / Mobility", ["logistics", "mobility", "transport", "delivery", "vận tải"]),
]

STAGE_PATTERNS = [
    (r"\bpre[-\s]?seed\b", "Pre-seed"),
    (r"\bseed\b", "Seed"),
    (r"\bseries\s+a\b", "Series A"),
    (r"\bseries\s+b\b", "Series B"),
    (r"\bseries\s+c\b", "Series C"),
    (r"\bseries\s+d\b", "Series D"),
    (r"\bipo\b", "IPO"),
    (r"\bangel\b", "Angel"),
    (r"\bvòng\s+hạt\s+giống\b", "Seed"),
    (r"\bvòng\s+series\s+a\b", "Series A"),
    (r"\bvòng\s+series\s+b\b", "Series B"),
    (r"\bvòng\s+series\s+c\b", "Series C"),
]

AMOUNT_PATTERN = re.compile(
    r"(?i)(?:us\$|\$|€|£|usd\s*|eur\s*|gbp\s*)\s?\d+(?:[.,]\d+)?\s?(?:million|billion|m|bn)?|"
    r"\d+(?:[.,]\d+)?\s?(?:triệu|tỷ)\s?(?:usd|đồng|vnd)|"
    r"\d+(?:[.,]\d+)?\s?(?:million|billion)\s?(?:usd|eur|gbp|dollars|euros|pounds)"
)

INVESTOR_PATTERNS = [
    re.compile(r"(?i)(?:led by|dẫn đầu bởi)\s+([^.;,\n]+(?:,\s*[^.;\n]+)?)"),
    re.compile(r"(?i)(?:from|từ)\s+([^.;,\n]+(?:ventures|capital|partners|fund|vc|quỹ)[^.;\n]*)"),
    re.compile(r"(?i)(?:backed by|rót vốn bởi)\s+([^.;\n]+)"),
]


def contains_keyword(text: str, keyword: str) -> bool:
    if keyword.strip() != keyword:
        return keyword in f" {text} "
    return keyword in text


def classify_article_type(text: str) -> str:
    normalized = f" {text.lower()} "
    for article_type, keywords in ARTICLE_TYPE_RULES:
        if any(contains_keyword(normalized, keyword.lower()) for keyword in keywords):
            return article_type
    return "Tin startup / Đổi mới sáng tạo"


def classify_field(text: str) -> str:
    normalized = f" {text.lower()} "
    for field, keywords in FIELD_RULES:
        if any(contains_keyword(normalized, keyword.lower()) for keyword in keywords):
            return field
    return ""


def extract_stage(text: str) -> str:
    normalized = text.lower()
    for pattern, stage in STAGE_PATTERNS:
        if re.search(pattern, normalized, flags=re.IGNORECASE):
            return stage
    return ""


def extract_amount(text: str) -> str:
    match = AMOUNT_PATTERN.search(text)
    return clean_text(match.group(0)) if match else ""


def extract_investors(text: str) -> str:
    for pattern in INVESTOR_PATTERNS:
        match = pattern.search(text)
        if match:
            value = clean_text(match.group(1))
            value = re.split(r"(?i)\bwhile\b|\bthe post\b|\.\s", value)[0].strip(" ,;:-")
            return value[:180]
    return ""


def enrich_startup_article(title: str, summary: str) -> Dict[str, str]:
    text = clean_text(f"{title}. {summary}")
    return {
        "news_group": "Startup",
        "field": classify_field(text),
        "funding_stage": extract_stage(text),
        "funding_amount": extract_amount(text),
        "investors": extract_investors(text),
        "article_type": classify_article_type(text),
    }
