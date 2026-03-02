import asyncio
import random
import time
import os
import requests
from playwright.async_api import async_playwright

# Use environment variables for secrets
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
URL = "https://in.bookmyshow.com/sports/icc-men-s-t20-world-cup-2026-semi-final-2/ET00474271"

CHECK_INTERVAL = 180  # seconds

def send_telegram(msg):
    if not BOT_TOKEN or not CHAT_ID:
        print("Telegram secrets not set. Skipping notification.")
        return
    requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": msg}
    )

async def check_ticket():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox"]
        )

        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        )

        page = await context.new_page()

        try:
            print("Checking ticket status...")
            await page.goto(URL, timeout=60000)

            # Random delay to mimic human behavior
            await page.wait_for_timeout(random.randint(4000, 7000))

            # Check button or price section
            content = await page.content()

            if "Book Now" in content or "₹" in content:
                send_telegram("🚨🔥 Semi Final 2 Tickets LIVE! BOOK NOW!")
                print("Tickets Live!")
                return True
            else:
                print("Still coming soon...")

        except Exception as e:
            print("Error:", e)

        finally:
            await browser.close()

    return False


async def main():
    # If running in GitHub Actions, we typically want a single check per run
    # as GHA handles the scheduling (e.g., every 15 mins).
    run_once = os.getenv("RUN_ONCE", "false").lower() == "true" or os.getenv("GITHUB_ACTIONS") == "true"
    
    while True:
        result = await check_ticket()
        if result or run_once:
            break  # stop after success or if single-run mode
            
        sleep_time = CHECK_INTERVAL + random.randint(-20, 20)
        print(f"Sleeping {sleep_time} seconds...\n")
        time.sleep(sleep_time)


asyncio.run(main())