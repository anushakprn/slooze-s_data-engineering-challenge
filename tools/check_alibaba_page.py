import requests
from bs4 import BeautifulSoup

url = "https://www.alibaba.com/trade/search?fsb=y&IndexArea=product_en&CatId=&SearchText=face-mask"
print("Fetching:", url)
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9'
}
resp = requests.get(url, headers=headers, timeout=20)
print('Status:', resp.status_code)
soup = BeautifulSoup(resp.text, 'html.parser')
# check selectors
selectors = ['.organic-gallery-offer-outter', '.element-offer', '.list-gallery__item', '.J-offer-wrapper', '.organic-gallery-offer', '.offer-item']
for sel in selectors:
    found = soup.select(sel)
    print(f"Selector {sel}: found {len(found)}")
# show a snippet
print('\n--- snippet ---\n')
print(resp.text[:2000])
