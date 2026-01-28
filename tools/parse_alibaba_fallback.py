import os
import glob
from bs4 import BeautifulSoup
import pandas as pd
from config.settings import DataPaths


def parse_html_file(path):
    with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
        html = fh.read()
    soup = BeautifulSoup(html, 'html.parser')
    results = []
    # find product-like anchors
    for a in soup.select('a[href*="/product/"]'):
        href = a.get('href')
        text = a.get_text(strip=True)
        # try to find nearby company/price/location in parent or siblings
        parent = a.parent
        company = None
        price = None
        location = None
        # search within parent container for likely selectors
        if parent:
            c_el = parent.select_one('.company-name') or parent.select_one('.supplier-name')
            if c_el:
                company = c_el.get_text(strip=True)
            p_el = parent.select_one('.price') or parent.select_one('.unit-price')
            if p_el:
                price = p_el.get_text(strip=True)
            l_el = parent.select_one('.location') or parent.select_one('.seller-location')
            if l_el:
                location = l_el.get_text(strip=True)
        results.append({
            'product_name': text or None,
            'product_href': href or None,
            'company': company,
            'price': price,
            'location': location,
            'source_file': os.path.basename(path)
        })
    return results


def main():
    os.makedirs(DataPaths.RAW_DATA_DIR, exist_ok=True)
    files = glob.glob(os.path.join(DataPaths.RAW_DATA_DIR, 'alibaba_fallback_*.html'))
    all_rows = []
    for f in files:
        rows = parse_html_file(f)
        all_rows.extend(rows)
    df = pd.DataFrame(all_rows)
    out = os.path.join(DataPaths.RAW_DATA_DIR, 'alibaba_fallback_extracted.csv')
    df.to_csv(out, index=False, encoding='utf-8-sig')
    print('Saved extracted rows to', out)


if __name__ == '__main__':
    main()
