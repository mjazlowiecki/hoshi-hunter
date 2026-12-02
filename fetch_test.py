import requests
from bs4 import BeautifulSoup

url = "https://buyee.jp/item/search/query/AVS/category/2084195255?sort=end&order=d&translationType=98"
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

r = requests.get(url, headers=headers, timeout=20)
print("Status:", r.status_code)

with open("strona.html", "w", encoding="utf-8") as f:
    f.write(r.text)

soup = BeautifulSoup(r.text, "html.parser")
for card in soup.select("li.itemCard")[:10]:
    a = card.select_one(".itemCard__itemName a")
    if not a:
        continue
    title = a.get_text(strip=True)
    link = "https://buyee.jp" + a["href"].split("?")[0]
    auction_id = link.rstrip("/").split("/")[-1]
    print(auction_id, "|", title[:70], "|", link)