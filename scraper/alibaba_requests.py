import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from typing import List
from config.settings import ScraperConfig, DataPaths
from fake_useragent import UserAgent
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ua = UserAgent()


class AlibabaRequestsScraper:
    """Requests-based scraper for Alibaba search pages."""

    def __init__(self, delay: float = None, max_retries: int = 3):
        self.delay = delay if delay is not None else ScraperConfig.REQUEST_DELAY
        self.session = requests.Session()
        retries = Retry(total=max_retries, backoff_factor=1,
                        status_forcelist=[429, 500, 502, 503, 504])
        self.session.mount('https://', HTTPAdapter(max_retries=retries))
        self.session.headers.update({
            'User-Agent': ua.chrome,
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
        })
        DataPaths.ensure_directories()

    def scrape_category(self, category: str, max_pages: int = 1) -> pd.DataFrame:
        url = ScraperConfig.get_category_url('alibaba', category)
        if not url:
            return pd.DataFrame()

        all_products: List[dict] = []

        selectors = [
            ".organic-gallery-offer-outter",
            ".element-offer",
            ".list-gallery__item"
        ]

        for page in range(1, max_pages + 1):
            page_url = f"{url}&page={page}" if page > 1 else url
            try:
                resp = self.session.get(page_url, timeout=20)
                resp.raise_for_status()
            except Exception as e:
                print(f"Request failed for {page_url}: {e}")
                break

            soup = BeautifulSoup(resp.text, 'html.parser')

            elements = []
            for sel in selectors:
                found = soup.select(sel)
                if found:
                    elements = found
                    break

            if not elements:
                # fallback: look for product links
                elements = soup.select('a[href*="/product/"]')

            for el in elements:
                try:
                    # If element is a link, take its parent container
                    container = el
                    if el.name == 'a':
                        container = el.parent

                    # Product name
                    name_el = container.select_one('.elements-title-normal__content') or container.select_one('.title') or container.select_one('h2') or container.select_one('h3')
                    product_name = name_el.get_text(strip=True) if name_el else None

                    # Company / supplier
                    company_el = container.select_one('.company-name')
                    company = company_el.get_text(strip=True) if company_el else None

                    # Location
                    location_el = container.select_one('.location')
                    location = location_el.get_text(strip=True) if location_el else None

                    # Price
                    price_el = container.select_one('.price')
                    price = price_el.get_text(strip=True) if price_el else None

                    # Description (fallback)
                    desc_el = container.select_one('.description') or container.select_one('.info') or container.select_one('p')
                    description = desc_el.get_text(strip=True) if desc_el else None

                    data = {
                        'product_name': product_name,
                        'company': company,
                        'location': location,
                        'price': price,
                        'description': description,
                        'category': category,
                        'platform': 'alibaba'
                    }
                    all_products.append(data)
                except Exception:
                    continue

            time.sleep(self.delay + random.uniform(0, 1.0))

        df = pd.DataFrame(all_products)
        if not df.empty:
            df.columns = [c.strip().lower() for c in df.columns]
            df = df.drop_duplicates(subset=['product_name', 'company'])
            timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
            out_path = f"{DataPaths.RAW_DATA_DIR}/alibaba_{category}_{timestamp}.csv"
            df.to_csv(out_path, index=False, encoding='utf-8-sig')
            print(f"Saved {len(df)} products to {out_path}")

        return df


if __name__ == '__main__':
    scraper = AlibabaRequestsScraper()
    cats = ScraperConfig.CATEGORIES[:3]
    frames = []
    for c in cats:
        print(f"Scraping Alibaba category: {c}")
        df = scraper.scrape_category(c, max_pages=1)
        if not df.empty:
            frames.append(df)

    if frames:
        all_df = pd.concat(frames, ignore_index=True)
        out = f"{DataPaths.PROCESSED_DATA_DIR}/alibaba_requests_sample.csv"
        all_df.to_csv(out, index=False, encoding='utf-8-sig')
        print(f"Combined saved to: {out}")
