import time
import random
import os
import re
from collections import Counter

import requests
import pandas as pd
import matplotlib.pyplot as plt
from bs4 import BeautifulSoup

from config.settings import ScraperConfig, DataPaths

# -----------------------------
# User Agent (safe fallback)
# -----------------------------
try:
    from fake_useragent import UserAgent
    ua = UserAgent()
    UA_CHROME = ua.chrome
except Exception:
    UA_CHROME = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"

# -----------------------------
# Optional Selenium imports
# -----------------------------
try:
    import undetected_chromedriver as uc
except Exception as e:
    print("undetected_chromedriver not available:", e)
    uc = None

# By default we avoid using undetected_chromedriver automatically in this
# environment because incompatible Chrome/driver versions can cause
# "no such window" / destructor errors. Set USE_UC = True to enable.
USE_UC = False
import atexit
_ACTIVE_DRIVERS = []


def _cleanup_drivers():
    for d in list(_ACTIVE_DRIVERS):
        try:
            d.quit()
        except Exception:
            pass


atexit.register(_cleanup_drivers)

try:
    from selenium.webdriver.chrome.options import Options
except Exception:
    Options = None


def run(category="face-mask", max_pages=1, headless=False):
    DataPaths.ensure_directories()

    driver = None
    soup = None

    # -----------------------------
    # Try Selenium (if available)
    # -----------------------------
    if uc is not None and USE_UC:
        try:
            try:
                options = uc.ChromeOptions()
            except Exception:
                options = Options() if Options else None

            if options:
                if headless:
                    options.add_argument("--headless=new")
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                options.add_argument(f"user-agent={UA_CHROME}")

                try:
                    # prefer starting subprocess to isolate the browser process
                    driver = uc.Chrome(options=options, use_subprocess=True)
                    _ACTIVE_DRIVERS.append(driver)
                except Exception as e:
                    print("Selenium launch failed, falling back to requests:", e)
                    driver = None
        except Exception:
            driver = None

    all_products = []
    base_url = ScraperConfig.get_category_url("alibaba", category)

    # -----------------------------
    # Page loop
    # -----------------------------
    for page in range(1, max_pages + 1):
        url = f"{base_url}&page={page}" if page > 1 else base_url
        print("Loading:", url)

        # Try browser fetch first; if it fails, fall back to requests
        try:
            if driver:
                try:
                    driver.get(url)
                    time.sleep(5 + random.uniform(0, 2))
                    html = driver.page_source
                except Exception as e:
                    print("Browser fetch failed, closing driver and falling back to requests:", e)
                    try:
                        driver.quit()
                    except Exception:
                        pass
                    driver = None
                    # fall through to requests below

            if not driver:
                try:
                    response = requests.get(
                        url,
                        headers={"User-Agent": UA_CHROME},
                        timeout=30
                    )
                    response.raise_for_status()
                    html = response.text

                    timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
                    html_path = os.path.join(
                        DataPaths.RAW_DATA_DIR,
                        f"alibaba_fallback_{category}_{timestamp}.html"
                    )
                    with open(html_path, "w", encoding="utf-8") as f:
                        f.write(html)
                    print("Saved fallback HTML:", html_path)
                except Exception as e2:
                    print("Requests fallback failed:", e2)
                    continue

            soup = BeautifulSoup(html, "html.parser")

        except Exception as e:
            print("Unexpected error during fetch:", e)
            continue

        # -----------------------------
        # Product selectors
        # -----------------------------
        selectors = [
            ".organic-gallery-offer-outter",
            ".element-offer",
            ".list-gallery__item",
            ".J-offer-wrapper"
        ]

        elements = []
        for sel in selectors:
            found = soup.select(sel)
            if found:
                elements = found
                break

        if not elements:
            elements = soup.select('a[href*="/product/"]')

        # -----------------------------
        # Extract data
        # -----------------------------
        for el in elements:
            try:
                container = el if el.name != "a" else el.parent

                def text_or_none(selector):
                    elx = container.select_one(selector)
                    return elx.get_text(strip=True) if elx else None

                data = {
                    "product_name": text_or_none(".elements-title-normal__content")
                                    or text_or_none(".title")
                                    or text_or_none("h2")
                                    or text_or_none("h3"),
                    "company": text_or_none(".company-name"),
                    "location": text_or_none(".location"),
                    "price": text_or_none(".price"),
                    "description": text_or_none(".description")
                                    or text_or_none("p"),
                    "category": category,
                    "platform": "alibaba"
                }

                if any(data.values()):
                    all_products.append(data)

            except Exception:
                continue

    # -----------------------------
    # Cleanup
    # -----------------------------
    if driver:
        try:
            driver.quit()
        except Exception:
            pass

    df = pd.DataFrame(all_products)

    # -----------------------------
    # Save results
    # -----------------------------
    timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")

    if not df.empty:
        out_csv = os.path.join(
            DataPaths.RAW_DATA_DIR,
            f"alibaba_{category}_{timestamp}.csv"
        )
        df.to_csv(out_csv, index=False, encoding="utf-8-sig")
        print(f"Saved {len(df)} rows to {out_csv}")
        return df

    # -----------------------------
    # Fallback analysis
    # -----------------------------
    print("No products found — creating fallback analysis")

    if soup is None:
        print("No HTML available for fallback analysis")
        return df

    text = soup.get_text(separator=" ", strip=True)
    words = re.findall(r"\w{3,}", text.lower())
    counts = Counter(words).most_common(25)

    wc_df = pd.DataFrame(counts, columns=["word", "count"])

    wc_csv = os.path.join(
        DataPaths.RAW_DATA_DIR,
        f"alibaba_fallback_words_{timestamp}.csv"
    )
    wc_df.to_csv(wc_csv, index=False, encoding="utf-8-sig")

    os.makedirs("analysis_out", exist_ok=True)
    img_path = os.path.join(
        "analysis_out",
        f"alibaba_fallback_words_{timestamp}.png"
    )

    if not wc_df.empty:
        plt.figure(figsize=(10, 6))
        wc_df.set_index("word")["count"].sort_values().plot.barh()
        plt.title("Top words from Alibaba fallback fetch")
        plt.tight_layout()
        plt.savefig(img_path)
        plt.close()

    print("Saved fallback CSV:", wc_csv)
    print("Saved visualization:", img_path)

    return df


# -----------------------------
# Run as script
# -----------------------------
if __name__ == "__main__":
    frames = []

    for cat in ScraperConfig.CATEGORIES[:3]:
        print("\nCrawling category:", cat)
        df = run(category=cat, max_pages=1, headless=False)
        if not df.empty:
            frames.append(df)

    if frames:
        combined = pd.concat(frames, ignore_index=True)
        out_path = os.path.join(
            DataPaths.PROCESSED_DATA_DIR,
            "alibaba_combined.csv"
        )
        combined.to_csv(out_path, index=False, encoding="utf-8-sig")
        print("Combined CSV saved to:", out_path)
