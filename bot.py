import os, json, time
from dotenv import load_dotenv
from discord_webhook import DiscordWebhook
from playwright.sync_api import sync_playwright

load_dotenv()
WEBHOOK = os.getenv("DISCORD_WEBHOOK_URL")

SEARCHES = ["AVS", "T5", "★ ホイール"]
CATEGORY = "2084195255"
KEYWORDS = ["★", "T5", "モデル5", "AVS"]
CHECK_EVERY = 300  # sekundy
SEEN_FILE = "seen.json"

def load_seen():
    if os.path.exists(SEEN_FILE):
        return set(json.load(open(SEEN_FILE, encoding="utf-8")))
    return set()

def save_seen(seen):
    json.dump(list(seen), open(SEEN_FILE, "w", encoding="utf-8"))

def fetch(page, query):
    url = f"https://buyee.jp/item/search/query/{query}/category/{CATEGORY}?sort=end&order=d&translationType=98"
    page.goto(url, timeout=60000)
    try:
        page.wait_for_selector("li.itemCard", timeout=30000)
    except Exception:
        page.screenshot(path=f"blad_{query[:5]}.png")
        raise
    items = []
    for card in page.query_selector_all("li.itemCard"):
        a = card.query_selector(".itemCard__itemName a")
        if not a:
            continue
        aid = a.get_attribute("href").split("?")[0].rstrip("/").split("/")[-1]
        items.append((aid, a.inner_text().strip()))
    return items

def notify(aid, title):
    link = f"https://buyee.jp/item/jdirectitems/auction/{aid}"
    DiscordWebhook(url=WEBHOOK, content=f"🛞 **Nowa aukcja!**\n{title}\n{link}").execute()

def main():
    seen = load_seen()
    first_run = not seen
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel="chromium")
        page = browser.new_page(
            locale="ja-JP",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        )
        while True:
            for q in SEARCHES:
                try:
                    for aid, title in fetch(page, q):
                        if aid in seen:
                            continue
                        seen.add(aid)
                        if not first_run and any(k in title for k in KEYWORDS):
                            notify(aid, title)
                            hit = [k for k in KEYWORDS if k in title]
                            print("Wysłano:", hit, title[:60])
                except Exception as e:
                    print("Błąd przy", q, e)
            save_seen(seen)
            first_run = False
            print("Sprawdzono, czekam...")
            time.sleep(CHECK_EVERY)

if __name__ == "__main__":
    main()