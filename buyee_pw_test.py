from playwright.sync_api import sync_playwright

url = "https://buyee.jp/item/search/query/AVS/category/2084195255?sort=end&order=d&translationType=98"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page(locale="ja-JP")
    page.goto(url, timeout=60000)
    page.wait_for_selector("li.itemCard", timeout=30000)

    for card in page.query_selector_all("li.itemCard")[:10]:
        a = card.query_selector(".itemCard__itemName a")
        if not a:
            continue
        href = a.get_attribute("href").split("?")[0]
        print(href.rstrip("/").split("/")[-1], "|", a.inner_text().strip()[:70])

    browser.close()