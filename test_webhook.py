import os
from dotenv import load_dotenv
from discord_webhook import DiscordWebhook

load_dotenv()
url = os.getenv("DISCORD_WEBHOOK_URL")

webhook = DiscordWebhook(url=url, content="Hoshi Hunter works! ⭐")
response = webhook.execute()
print(response.status_code)