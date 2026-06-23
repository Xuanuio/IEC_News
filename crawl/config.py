# -*- coding: utf-8 -*-

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class NewsSource:
    name: str
    country: str
    rss_urls: List[str]
    page_urls: List[str]


MAX_FOREIGN_NEWS_PER_COUNTRY_PER_DAY = 2


INTERNATIONAL_SOURCES = [
    NewsSource(
        name="VN Express",
        country="Việt Nam",
        rss_urls=[
            "https://vnexpress.net/rss/khoa-hoc.rss",
            "https://vnexpress.net/rss/so-hoa.rss",
        ],
        page_urls=[
            "https://vnexpress.net/khoa-hoc",
            "https://vnexpress.net/so-hoa",
        ],
    ),
    NewsSource(
        name="The Guardian",
        country="Anh",
        rss_urls=[
            "https://www.theguardian.com/technology/rss",
            "https://www.theguardian.com/science/rss",
        ],
        page_urls=[
            "https://www.theguardian.com/uk/technology",
            "https://www.theguardian.com/science",
        ],
    ),
    NewsSource(
        name="TechCrunch",
        country="Mỹ",
        rss_urls=[
            "https://techcrunch.com/category/artificial-intelligence/feed/",
            "https://techcrunch.com/feed/",
        ],
        page_urls=[
            "https://techcrunch.com/category/artificial-intelligence/",
            "https://techcrunch.com/",
        ],
    ),
    NewsSource(
        name="ScienceDaily",
        country="Mỹ",
        rss_urls=[
            "https://www.sciencedaily.com/rss/top/science.xml",
            "https://www.sciencedaily.com/rss/top/technology.xml",
        ],
        page_urls=[
            "https://www.sciencedaily.com/news/top/science/",
            "https://www.sciencedaily.com/news/top/technology/",
        ],
    ),
    NewsSource(
        name="Heise",
        country="Đức",
        rss_urls=[
            "https://www.heise.de/rss/heise-atom.xml",
        ],
        page_urls=[
            "https://www.heise.de/en/",
        ],
    ),
    NewsSource(
        name="TASS",
        country="Nga",
        rss_urls=[
            "https://tass.com/rss/v2.xml",
        ],
        page_urls=[
            "https://tass.com/science",
            "https://tass.com/economy",
        ],
    ),
    NewsSource(
        name="China Daily",
        country="Trung Quốc",
        rss_urls=[],
        page_urls=[
            "https://www.chinadaily.com.cn/china/scitech",
            "https://www.chinadaily.com.cn/business/tech/index.html",
        ],
    ),
    NewsSource(
        name="CGTN",
        country="Trung Quốc",
        rss_urls=[],
        page_urls=[
            "https://www.cgtn.com/2025/sci-tech.html",
        ],
    ),
    NewsSource(
        name="The Korea Herald",
        country="Hàn Quốc",
        rss_urls=[],
        page_urls=[
            "https://www.koreaherald.com/Business/Technology",
        ],
    ),
    NewsSource(
        name="Science Japan",
        country="Nhật Bản",
        rss_urls=[],
        page_urls=[
            "https://sj.jst.go.jp/news/",
        ],
    ),
    NewsSource(
        name="Focus Taiwan",
        country="Đài Loan",
        rss_urls=[],
        page_urls=[
            "https://focustaiwan.tw/sci-tech",
        ],
    ),
]


STARTUP_SOURCES = [
    NewsSource(
        name="VietnamNet Startup",
        country="Việt Nam",
        rss_urls=[],
        page_urls=[
            "https://vietnamnet.vn/startup-tag15748264718166199567.html",
            "https://vietnamnet.vn/khoi-nghiep-tag6743468381068574019.html",
        ],
    ),
    NewsSource(
        name="Vietnam News Startup",
        country="Việt Nam",
        rss_urls=[],
        page_urls=[
            "https://vietnamnews.vn/tags/273233/startup.html",
            "https://vietnamnews.vn/tags/277/start-ups.html",
        ],
    ),
    NewsSource(
        name="Báo Đầu tư - Không gian khởi nghiệp",
        country="Việt Nam",
        rss_urls=[],
        page_urls=[
            "https://baodautu.vn/khong-gian-khoi-nghiep-d44/",
        ],
    ),
    NewsSource(
        name="Nhân Dân - Khởi nghiệp đổi mới sáng tạo",
        country="Việt Nam",
        rss_urls=[],
        page_urls=[
            "https://nhandan.vn/doi-moi-sang-tao-tag2497.html",
            "https://nhandan.vn/doi-moi-sang-tao-tag16113.html",
        ],
    ),
    NewsSource(
        name="TechCrunch Startups",
        country="Mỹ",
        rss_urls=[
            "https://techcrunch.com/category/startups/feed/",
        ],
        page_urls=[
            "https://techcrunch.com/category/startups/",
            "https://techcrunch.com/startups/",
        ],
    ),
    NewsSource(
        name="TechCrunch Funding",
        country="Mỹ",
        rss_urls=[
            "https://techcrunch.com/tag/funding/feed/",
        ],
        page_urls=[
            "https://techcrunch.com/tag/funding/",
            "https://techcrunch.com/funding/",
        ],
    ),
    NewsSource(
        name="Crunchbase News",
        country="Mỹ",
        rss_urls=[
            "https://news.crunchbase.com/feed/",
        ],
        page_urls=[
            "https://news.crunchbase.com/",
            "https://news.crunchbase.com/venture/",
        ],
    ),
    NewsSource(
        name="DealStreetAsia Vietnam",
        country="Singapore",
        rss_urls=[],
        page_urls=[
            "https://www.dealstreetasia.com/countries/vietnam",
            "https://www.dealstreetasia.com/rss-feeds/",
        ],
    ),
    NewsSource(
        name="EU-Startups",
        country="Châu Âu",
        rss_urls=[
            "https://www.eu-startups.com/feed/",
        ],
        page_urls=[
            "https://www.eu-startups.com/",
        ],
    ),
    NewsSource(
        name="Sifted",
        country="Châu Âu",
        rss_urls=[
            "https://sifted.eu/feed",
        ],
        page_urls=[
            "https://sifted.eu/articles",
        ],
    ),
    NewsSource(
        name="Tech.eu",
        country="Châu Âu",
        rss_urls=[
            "https://tech.eu/feed/",
        ],
        page_urls=[
            "https://tech.eu/category/startups/",
            "https://tech.eu/",
        ],
    ),
]


TECH_KEYWORDS = [
    "science",
    "technology",
    "tech",
    "ai",
    "artificial intelligence",
    "machine learning",
    "robot",
    "robotics",
    "chip",
    "semiconductor",
    "quantum",
    "space",
    "satellite",
    "cyber",
    "security",
    "startup",
    "research",
    "innovation",
    "computer",
    "energy",
    "biotech",
    "khoa học",
    "công nghệ",
    "trí tuệ nhân tạo",
    "bán dẫn",
    "an ninh mạng",
]


STARTUP_KEYWORDS = [
    "startup",
    "start-up",
    "startups",
    "start-ups",
    "founder",
    "entrepreneur",
    "innovation",
    "venture",
    "funding",
    "raises",
    "raised",
    "seed",
    "series a",
    "series b",
    "series c",
    "accelerator",
    "incubator",
    "unicorn",
    "m&a",
    "ipo",
    "khởi nghiệp",
    "đổi mới sáng tạo",
    "gọi vốn",
    "quỹ đầu tư",
    "nhà đầu tư",
    "vốn mạo hiểm",
    "kỳ lân",
    "ươm tạo",
    "tăng tốc",
    "cuộc thi",
]
