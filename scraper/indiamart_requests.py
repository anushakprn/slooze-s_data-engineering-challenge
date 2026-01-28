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


class IndiaMartRequestsScraper:
    """Lightweight requests-based scraper for IndiaMART with polite defaults."""

    def __init__(self, delay: float = None, max_retries: int = 3):
        self.delay = delay if delay is not None else ScraperConfig.REQUEST_DELAY
        self.session = requests.Session()
        retries = Retry(total=max_retries, backoff_factor=1,
                        status_forcelist=[429, 500, 502, 503, 504])
        self.session.mount('https://', HTTPAdapter(max_retries=retries))
        # Use a desktop Chrome UA to reduce mobile redirects
        self.session.headers.update({
            'User-Agent': ua.chrome,
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
        })
        DataPaths.ensure_directories()

    def _ensure_desktop_url(self, url: str) -> str:
        # Force desktop domain
        return url.replace('m.indiamart.com', 'www.indiamart.com')

    def scrape_category(self, category: str, max_pages: int = 1) -> pd.DataFrame:
        url = ScraperConfig.get_category_url('indiamart', category)
        if not url:
            return pd.DataFrame()

        all_products: List[dict] = []

        for page in range(1, max_pages + 1):
            page_url = f"{url}?page={page}" if page > 1 else url
            page_url = self._ensure_desktop_url(page_url)

            try:
                resp = self.session.get(page_url, timeout=20)
                resp.raise_for_status()
            except Exception as e:
                print(f"Request failed for {page_url}: {e}")
                break

            # If site redirected to mobile, try desktop explicitly
            if 'm.indiamart.com' in resp.url:
                fixed = self._ensure_desktop_url(resp.url)
                try:
                    resp = self.session.get(fixed, timeout=20)
                    resp.raise_for_status()
                except Exception:
                    pass

            soup = BeautifulSoup(resp.text, 'html.parser')

            # Multiple fallbacks for product wrappers
            product_elements = soup.find_all(class_='prd-wrap') or \
                               soup.find_all(class_='product-listing') or \
                               soup.find_all('article')

            for el in product_elements:
                try:
                    name_tag = el.find('h3') or el.find('h2') or el.find('a')
                    product_name = name_tag.get_text(strip=True) if name_tag else None

                    company_tag = el.find(class_='company-name') or el.find(class_='prd-company') or el.find(class_='seller-name')
                    company = company_tag.get_text(strip=True) if company_tag else None

                    loc_tag = el.find(class_='newLocationUi') or el.find(class_='prd-loc') or el.find(class_='seller-location')
                    location = loc_tag.get_text(strip=True) if loc_tag else None

                    price_tag = el.find(class_='prd-price') or el.find(class_='price')
                    price = price_tag.get_text(strip=True) if price_tag else None

                    desc_tag = el.find(class_='prd-desc') or el.find('p')
                    description = desc_tag.get_text(strip=True) if desc_tag else None

                    data = {
                        'product_name': product_name,
                        'company': company,
                        'location': location,
                        'price': price,
                        'description': description,
                        'category': category,
                        'platform': 'indiamart'
                    }

                    all_products.append(data)
                except Exception:
                    continue

            # respectful delay
            time.sleep(self.delay + random.uniform(0, 1.0))

        df = pd.DataFrame(all_products)

        if not df.empty:
            # Basic cleaning
            df.columns = [c.strip().lower() for c in df.columns]
            df = df.drop_duplicates(subset=['product_name', 'company'])
            # Save raw
            timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
            out_path = f"{DataPaths.RAW_DATA_DIR}/indiamart_{category}_{timestamp}.csv"
            df.to_csv(out_path, index=False, encoding='utf-8-sig')
            print(f"Saved {len(df)} products to {out_path}")

        return df


if __name__ == '__main__':
    scraper = IndiaMartRequestsScraper()
    cats = ScraperConfig.CATEGORIES[:3]
    frames = []
    for c in cats:
        print(f"Scraping category (requests): {c}")
        df = scraper.scrape_category(c, max_pages=1)
        if not df.empty:
            frames.append(df)

    if frames:
        all_df = pd.concat(frames, ignore_index=True)
        out = f"{DataPaths.PROCESSED_DATA_DIR}/indiamart_requests_sample.csv"
        all_df.to_csv(out, index=False, encoding='utf-8-sig')
        print(f"Combined saved to: {out}")
