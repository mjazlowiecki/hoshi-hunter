import os, json, re
import discord
from discord import app_commands
from discord.ext import tasks
from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))
CATEGORY = "2084195255"
CONFIG_FILE, SEEN_FILE = "config.json", "seen.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

def load(path, default):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else default

def save(path, data):
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

cfg = load(CONFIG_FILE, {"searches": [], "include": [], "exclude": []})
seen = set(load(SEEN_FILE, []))

def matches(title):
    if any(re.search(p, title, re.I) for p in cfg["exclude"]):
        return None
    return [p for p in cfg["include"] if re.search(p, title, re.I)] or None

class Bot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        self.pw = await async_playwright().start()
        self.browser = await self.pw.chromium.launch(headless=True, channel="chromium")
        self.page = await self.browser.new_page(locale="ja-JP", user_agent=UA)
        await self.tree.sync()
        check.start()

bot = Bot()

async def fetch(query):
    url = f"https://buyee.jp/item/search/query/{query}/category/{CATEGORY}?sort=end&order=d&translationType=98"
    await bot.page.goto(url, timeout=60000)
    await bot.page.wait_for_selector("li.itemCard", timeout=30000)
    items = []
    for card in await bot.page.query_selector_all("li.itemCard"):
        a = await card.query_selector(".itemCard__itemName a")
        if a:
            aid = (await a.get_attribute("href")).split("?")[0].rstrip("/").split("/")[-1]
            items.append((aid, (await a.inner_text()).strip()))
    return items

@tasks.loop(minutes=5)
async def check():
    channel = bot.get_channel(CHANNEL_ID)
    first_run = not seen
    for q in cfg["searches"]:
        try:
            for aid, title in await fetch(q):
                if aid in seen:
                    continue
                seen.add(aid)
                hit = None if first_run else matches(title)
                if hit:
                    await channel.send(f"🛞 **Nowa aukcja!** `{', '.join(hit)}`\n{title}\nhttps://buyee.jp/item/jdirectitems/auction/{aid}")
                    print("Wysłano:", hit, title[:60])
        except Exception as e:
            print("Błąd przy", q, e)
    save(SEEN_FILE, list(seen))
    print("Sprawdzono, czekam...")

@check.before_loop
async def before():
    await bot.wait_until_ready()

LISTS = [app_commands.Choice(name=n, value=n) for n in ("searches", "include", "exclude")]

@bot.tree.command(name="dodaj", description="Dodaj wpis do configu")
@app_commands.choices(lista=LISTS)
async def dodaj(inter: discord.Interaction, lista: app_commands.Choice[str], wartosc: str):
    if lista.value != "searches":
        try:
            re.compile(wartosc)
        except re.error:
            return await inter.response.send_message("❌ Niepoprawny regex", ephemeral=True)
    cfg[lista.value].append(wartosc)
    save(CONFIG_FILE, cfg)
    await inter.response.send_message(f"✅ Dodano `{wartosc}` do **{lista.value}**")

@bot.tree.command(name="usun", description="Usuń wpis z configu")
@app_commands.choices(lista=LISTS)
async def usun(inter: discord.Interaction, lista: app_commands.Choice[str], wartosc: str):
    if wartosc not in cfg[lista.value]:
        return await inter.response.send_message("❌ Nie ma takiego wpisu", ephemeral=True)
    cfg[lista.value].remove(wartosc)
    save(CONFIG_FILE, cfg)
    await inter.response.send_message(f"🗑️ Usunięto `{wartosc}` z **{lista.value}**")

@bot.tree.command(name="lista", description="Pokaż aktualny config")
async def lista(inter: discord.Interaction):
    txt = "\n".join(f"**{k}**: " + ", ".join(f"`{v}`" for v in cfg[k]) for k in cfg)
    await inter.response.send_message(txt or "Pusto")

@bot.tree.command(name="sprawdz", description="Sprawdź aukcje teraz")
async def sprawdz(inter: discord.Interaction):
    await inter.response.send_message("🔎 Sprawdzam...")
    check.restart()

bot.run(TOKEN)