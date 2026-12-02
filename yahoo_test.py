import requests
from bs4 import BeautifulSoup

url = "https://auctions.yahoo.co.jp/search/search?p=AVS&auccat=2084195255&s1=new&o1=d"
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

r = requests.get(url, headers=headers, timeout=20)
print("Status:", r.status_code)
soup = BeautifulSoup(r.text, "html.parser")

for a in soup.select("a.Product__titleLink")[:10]:
    aid = a.get("data-auction-id")
    print(aid, "|", a.get_text(strip=True)[:70], "|", f"https://buyee.jp/item/jdirectitems/auction/{aid}")