from playwright.sync_api import sync_playwright
import os
from config.settings import ScraperConfig, DataPaths


def run(categories=None, headless=False):
    DataPaths.ensure_directories()
    if categories is None:
        categories = ScraperConfig.CATEGORIES[:3]
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, slow_mo=50)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                       'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080},
            locale='en-US',
            timezone_id='America/Los_Angeles'
        )
        for c in categories:
            url = ScraperConfig.get_category_url('alibaba', c)
            print('Playwright loading:', url)
            page = context.new_page()
            try:
                page.goto(url, timeout=120000)
                page.wait_for_load_state('networkidle', timeout=120000)
                html = page.content()
                out = os.path.join(DataPaths.RAW_DATA_DIR, f'alibaba_playwright_{c}.html')
                with open(out, 'w', encoding='utf-8') as fh:
                    fh.write(html)
                print('Saved', out)
            except Exception as e:
                print('Playwright fetch failed for', c, e)
            finally:
                try:
                    page.close()
                except Exception:
                    pass
        try:
            browser.close()
        except Exception:
            pass


if __name__ == '__main__':
    run()
