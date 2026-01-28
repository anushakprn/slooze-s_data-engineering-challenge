import re
import os
import pandas as pd
from config.settings import DataPaths


def parse_price(price_str):
    if pd.isna(price_str):
        return None
    s = str(price_str)
    # Remove currency symbols and non-numeric characters except ., and ,
    m = re.search(r"(\d+[\d,\. ]*)", s)
    if not m:
        return None
    num = m.group(1)
    num = num.replace(' ', '').replace(',', '')
    try:
        return float(num)
    except Exception:
        return None


def normalize_location(loc):
    if pd.isna(loc):
        return None
    s = str(loc).strip()
    # unify separators
    s = s.replace('\t', ',').replace('\n', ',')
    parts = [p.strip() for p in s.split(',') if p.strip()]
    if not parts:
        return None
    city = parts[0].title()
    state = parts[1].title() if len(parts) > 1 else None
    return {'raw': s, 'city': city, 'state': state}


def run_etl(input_path: str, output_path: str):
    df = pd.read_csv(input_path)

    # Standardize column names
    df.columns = [c.strip().lower() for c in df.columns]

    # Parse price
    if 'price' in df.columns:
        df['price_numeric'] = df['price'].apply(parse_price)

    # Normalize location
    if 'location' in df.columns:
        locs = df['location'].apply(normalize_location)
        df['location_raw'] = locs.apply(lambda x: x['raw'] if isinstance(x, dict) else None)
        df['city'] = locs.apply(lambda x: x['city'] if isinstance(x, dict) else None)
        df['state'] = locs.apply(lambda x: x['state'] if isinstance(x, dict) else None)

    # Trim product and company
    for col in ['product_name', 'company']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Remove duplicates
    if set(['product_name', 'company']).issubset(df.columns):
        df = df.drop_duplicates(subset=['product_name', 'company'])

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"ETL: saved processed data to {output_path}")


if __name__ == '__main__':
    src = os.path.join(DataPaths.PROCESSED_DATA_DIR, 'sample.csv')
    dst = os.path.join(DataPaths.PROCESSED_DATA_DIR, 'sample_processed.csv')
    if not os.path.exists(src):
        # also accept project-relative path
        src = 'data/processed/sample.csv'
    run_etl(src, dst)
