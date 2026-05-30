import time
import random
import re
import json
import subprocess
from playwright.sync_api import sync_playwright

SEARCH_TERMS = [
    "latest technology news", "Python programming tips", "best movies 2025",
    "artificial intelligence news", "best smartphones 2025", "cricket score today",
    "space exploration news", "electric vehicles india", "cloud computing basics",
    "data science career", "VLSI design overview", "deep learning applications",
    "how does GPS work", "quantum computing explained", "5G technology explained",
    "machine learning project ideas", "free online courses 2025", "how does a CPU work",
    "signal processing basics", "semiconductor chip design", "startup ideas india 2025",
    "history of computers", "best programming languages 2025", "how internet works",
    "renewable energy sources", "space missions 2025", "python data analysis",
    "what is blockchain", "neural network basics", "top engineering skills",
]


def delay(a=2, b=4): time.sleep(random.uniform(a, b))
def log(msg): print(f"[MS Rewards] {msg}")


def get_search_points(page):
    """Read DailySearchPointsEarned and DailySearchPointsLimit from reportActivity API"""
    captured = {}

    def handle(r):
        if "reportActivity" in r.url:
            try:
                captured["body"] = r.text()
            except:
                pass

    # Register listener BEFORE navigating so we catch the response
    page.on("response", handle)
    page.goto("https://www.bing.com/search?q=msrewards+check",
              wait_until="domcontentloaded")
    delay(2, 3)
    try:
        page.click('#id_rh_w', timeout=5000)
        delay(2, 3)
    except:
        pass

    body = captured.get("body", "")
    earned = re.search(r'"DailySearchPointsEarned":(\d+)', body)
    limit = re.search(r'"DailySearchPointsLimit":(\d+)', body)
    if earned and limit:
        e, l = int(earned.group(1)), int(limit.group(1))
        log(f"  Search points: {e}/{l}")
        return e, l
    log("  Could not read search points — body length: " + str(len(body)))
    return None, None


def do_search(page, query):
    try:
        page.goto("https://www.bing.com", wait_until="domcontentloaded")
        delay(1, 2)
        sb = page.wait_for_selector(
            'textarea[name="q"], input[name="q"]', timeout=5000)
        sb.click()
        sb.fill("")
        sb.type(query, delay=random.randint(60, 130))
        sb.press("Enter")
        delay(2, 4)
        return True
    except Exception as e:
        log(f"  Search error: {e}")
        return False


def claim_daily_tasks(page):
    log("Opening MS Rewards Earn page...")
    page.goto("https://rewards.microsoft.com/earn",
              wait_until="domcontentloaded")
    delay(3, 5)
    try:
        clicked = 0
        for card in page.query_selector_all('a[href], div[role="button"]'):
            try:
                html = card.inner_html()
                if "Completed" in html or "completed" in html:
                    continue
                if not any(x in html for x in ["+5", "+10", "+15", "+20", "+30", "+50", "+100"]):
                    continue
                card.click()
                delay(2, 4)
                if len(page.context.pages) > 1:
                    page.context.pages[-1].close()
                clicked += 1
                log(f"  ✓ Task {clicked} opened")
                page.goto("https://rewards.microsoft.com/earn",
                          wait_until="domcontentloaded")
                delay(2, 3)
            except:
                continue
        log(f"  {clicked} tasks clicked.")
    except Exception as e:
        log(f"  Task error: {e}")


def run():
    log("Closing Edge...")
    subprocess.run("taskkill /F /IM msedge.exe /T", shell=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=r"C:\Users\bala mandula\AppData\Local\Microsoft\Edge\User Data",
            channel="msedge", headless=False, args=["--start-maximized"]
        )
        page = browser.new_page()

        # Step 1: Tasks
        claim_daily_tasks(page)

        # Step 2: Check current search points
        earned, limit = get_search_points(page)
        if earned is not None and earned >= limit:
            log("✅ Daily search limit already reached. Nothing to do!")
            time.sleep(5)
            browser.close()
            return

        # Step 3: Searches — stop when earned >= limit
        log("Starting searches...")
        terms = SEARCH_TERMS.copy()
        random.shuffle(terms)
        i = 0
        while True:
            q = terms[i % len(terms)]
            do_search(page, q)
            i += 1
            log(f"  Search {i}: {q[:45]}")

            # Check every 3 searches
            if i % 3 == 0:
                earned, limit = get_search_points(page)
                if earned is not None and earned >= limit:
                    log("✅ Search limit reached — stopping!")
                    break
                if earned is None and i >= 30:
                    log("  Could not verify — stopping at 30 as safety limit")
                    break

        log("✅ All done! Closing in 5 seconds...")
        time.sleep(5)
        browser.close()


if __name__ == "__main__":
    run()
