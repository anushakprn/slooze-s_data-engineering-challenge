import os
import glob
import re
import pandas as pd
import matplotlib.pyplot as plt
from config.settings import DataPaths


def analyze_file(path):
    with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
        html = fh.read()
    size_kb = os.path.getsize(path) / 1024.0
    title = None
    m = re.search(r'<title>(.*?)</title>', html, re.I | re.S)
    if m:
        title = m.group(1).strip()
    text = re.sub(r'<script.*?>.*?</script>', ' ', html, flags=re.I|re.S)
    text = re.sub(r'<style.*?>.*?</style>', ' ', text, flags=re.I|re.S)
    text_only = re.sub(r'<[^>]+>', ' ', text)
    words = re.findall(r"\w{3,}", text_only.lower())
    token_count = len(words)
    punish = 'punish' in text_only.lower() or 'verify' in text_only.lower() or 'blocked' in text_only.lower()
    excerpt = (text_only[:300] + '...') if len(text_only) > 300 else text_only
    return {
        'file': os.path.basename(path),
        'path': path,
        'size_kb': round(size_kb,2),
        'title': title,
        'token_count': token_count,
        'punish_like': punish,
        'excerpt': excerpt
    }


def main():
    files = glob.glob(os.path.join(DataPaths.RAW_DATA_DIR, 'alibaba_fallback_*.html'))
    rows = []
    for f in files:
        rows.append(analyze_file(f))
    if not rows:
        print('No fallback HTML files found')
        return
    df = pd.DataFrame(rows)
    os.makedirs('analysis_out', exist_ok=True)
    out_csv = os.path.join('analysis_out','alibaba_fallback_summary.csv')
    df.to_csv(out_csv, index=False, encoding='utf-8-sig')
    print('Saved summary to', out_csv)
    # plot sizes and token counts
    plt.figure(figsize=(8,4))
    df.plot.bar(x='file', y='size_kb', legend=False)
    plt.title('Fallback HTML sizes (KB)')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    size_png = os.path.join('analysis_out','alibaba_fallback_sizes.png')
    plt.savefig(size_png)
    plt.close()

    plt.figure(figsize=(8,4))
    df.plot.bar(x='file', y='token_count', legend=False, color='C1')
    plt.title('Fallback HTML token counts')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    tokens_png = os.path.join('analysis_out','alibaba_fallback_tokens.png')
    plt.savefig(tokens_png)
    plt.close()
    print('Saved plots to', size_png, 'and', tokens_png)

if __name__ == '__main__':
    main()
