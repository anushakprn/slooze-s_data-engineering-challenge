import os
from dataclasses import dataclass
from typing import List, Dict
import json


@dataclass
class ScraperConfig:
    """Configuration for web scraping"""
    # Target product categories
    CATEGORIES = [
        "face-mask",
        "industrial-robots",
        "textile-machinery",
        "electronic-components",
        "solar-panels"
    ]

    # Scraping settings
    MAX_RETRIES = 3
    RETRY_DELAY = 2
    PAGE_LOAD_TIMEOUT = 30
    # Increase timeout for pages that load slowly (seconds)
    PAGE_LOAD_TIMEOUT = 60
    SCROLL_PAUSE_TIME = 1
    MAX_PAGES = 5

    # Output settings
    OUTPUT_FORMAT = "csv"  # or "json", "parquet"
    SAVE_RAW_DATA = True
    SAVE_PROCESSED_DATA = True

    # Respectful scraping
    REQUEST_DELAY = 2  # seconds between requests
    RANDOM_DELAY = True
    USE_PROXY = False

    @classmethod
    def get_category_url(cls, platform: str, category: str) -> str:
        """Get URL for specific platform and category"""
        urls = {
            "indiamart": f"https://www.indiamart.com/impcat/{category}.html",
            "alibaba": f"https://www.alibaba.com/trade/search?fsb=y&IndexArea=product_en&CatId=&SearchText={category}"
        }
        return urls.get(platform, "")


class DataPaths:
    """Path configuration for data storage"""
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR = os.path.join(BASE_DIR, "data")
    RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
    PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")
    LOGS_DIR = os.path.join(BASE_DIR, "logs")

    @classmethod
    def ensure_directories(cls):
        """Create necessary directories"""
        for dir_path in [cls.RAW_DATA_DIR, cls.PROCESSED_DATA_DIR, cls.LOGS_DIR]:
            os.makedirs(dir_path, exist_ok=True)