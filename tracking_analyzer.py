import asyncio
from playwright.async_api import async_playwright
from urllib.parse import urlparse
import time
import csv
from collections import Counter

# -------- CONFIG --------
REPEATS = 3
CONCURRENCY_LIMIT = 5
OUTPUT_FILE = "output.csv"

# -------- URLS --------
URLS = [

    # -------- E-commerce (6) --------
    {"url": "https://amazon.in", "category": "E-commerce"},
    {"url": "https://flipkart.com", "category": "E-commerce"},
    {"url": "https://ebay.com", "category": "E-commerce"},
    {"url": "https://walmart.com", "category": "E-commerce"},
    {"url": "https://aliexpress.com", "category": "E-commerce"},
    {"url": "https://target.com", "category": "E-commerce"},

    # -------- News (6) --------
    {"url": "https://nytimes.com", "category": "News"},
    {"url": "https://bbc.com", "category": "News"},
    {"url": "https://cnn.com", "category": "News"},
    {"url": "https://theguardian.com", "category": "News"},
    {"url": "https://forbes.com", "category": "News"},
    {"url": "https://reuters.com", "category": "News"},

    # -------- Education (6) --------
    {"url": "https://wikipedia.org", "category": "Education"},
    {"url": "https://khanacademy.org", "category": "Education"},
    {"url": "https://coursera.org", "category": "Education"},
    {"url": "https://edx.org", "category": "Education"},
    {"url": "https://udemy.com", "category": "Education"},
    {"url": "https://mit.edu", "category": "Education"},

    # -------- Tech (6) --------
    {"url": "https://github.com", "category": "Tech"},
    {"url": "https://stackoverflow.com", "category": "Tech"},
    {"url": "https://medium.com", "category": "Tech"},
    {"url": "https://techcrunch.com", "category": "Tech"},
    {"url": "https://vercel.com", "category": "Tech"},
    {"url": "https://cloudflare.com", "category": "Tech"},

    # -------- Social (6) --------
    {"url": "https://reddit.com", "category": "Social"},
    {"url": "https://twitter.com", "category": "Social"},
    {"url": "https://instagram.com", "category": "Social"},
    {"url": "https://facebook.com", "category": "Social"},
    {"url": "https://linkedin.com", "category": "Social"},
    {"url": "https://pinterest.com", "category": "Social"},

    # -------- Media (6) --------
    {"url": "https://youtube.com", "category": "Media"},
    {"url": "https://netflix.com", "category": "Media"},
    {"url": "https://spotify.com", "category": "Media"},
    {"url": "https://hotstar.com", "category": "Media"},
    {"url": "https://primevideo.com", "category": "Media"},
    {"url": "https://soundcloud.com", "category": "Media"},

    # -------- Finance (5) --------
    {"url": "https://paypal.com", "category": "Finance"},
    {"url": "https://stripe.com", "category": "Finance"},
    {"url": "https://visa.com", "category": "Finance"},
    {"url": "https://mastercard.com", "category": "Finance"},
    {"url": "https://investopedia.com", "category": "Finance"},

    # -------- Corporate (5) --------
    {"url": "https://apple.com", "category": "Corporate"},
    {"url": "https://microsoft.com", "category": "Corporate"},
    {"url": "https://adobe.com", "category": "Corporate"},
    {"url": "https://ibm.com", "category": "Corporate"},
    {"url": "https://oracle.com", "category": "Corporate"},

    # -------- Travel (4) --------
    {"url": "https://booking.com", "category": "Travel"},
    {"url": "https://airbnb.com", "category": "Travel"},
    {"url": "https://tripadvisor.com", "category": "Travel"},
    {"url": "https://expedia.com", "category": "Travel"}
]


# -------- DOMAIN HELPERS --------

def get_base_domain(url):
    domain = urlparse(url).netloc.replace("www.", "")
    parts = domain.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else domain


def is_third_party(url, main_domain):
    return get_base_domain(url) != main_domain


# -------- ANALYSIS --------

async def analyze_once(playwright, url):
    browser = await playwright.chromium.launch(headless=True)
    page = await browser.new_page()

    requests = []
    responses = []

    main_domain = get_base_domain(url)

    page.on("request", lambda r: requests.append(r.url))

    async def handle_response(response):
        size = response.headers.get("content-length")
        if size:
            try:
                responses.append({
                    "url": response.url,
                    "size": int(size)
                })
            except:
                pass

    page.on("response", handle_response)

    try:
        start = time.time()
        await page.goto(url, timeout=60000)
        await page.wait_for_timeout(3000)
        load_time = time.time() - start
    except:
        await browser.close()
        return None

    await browser.close()

    total_requests = len(requests)

    third_party = [r for r in requests if is_third_party(r, main_domain)]
    third_count = len(third_party)

    tracking_density = third_count / total_requests if total_requests else 0

    # Data
    total_data = sum(r["size"] for r in responses)
    third_data = sum(
        r["size"] for r in responses if is_third_party(r["url"], main_domain)
    )

    data_ratio = third_data / total_data if total_data else 0

    # Unique domains
    domains = [get_base_domain(r) for r in third_party]
    unique_domains = len(set(domains))

    # Top trackers
    top_domains = dict(Counter(domains).most_common(5))

    return {
        "Total Requests": total_requests,
        "Third-Party Requests": third_count,
        "Tracking Density": tracking_density,
        "Load Time": load_time,
        "Total Data": total_data / 1024,
        "Third-Party Data": third_data / 1024,
        "Data Ratio": data_ratio,
        "Unique Domains": unique_domains,
        "Top Domains": str(top_domains)
    }


# -------- CONCURRENCY CONTROL --------

semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)

async def analyze_site(playwright, item):
    async with semaphore:
        url = item["url"]
        category = item["category"]

        runs = []

        for _ in range(REPEATS):
            result = await analyze_once(playwright, url)
            if result:
                runs.append(result)

        if not runs:
            return None

        avg = {
            "Website": url,
            "Category": category,
            "Total Requests": int(sum(r["Total Requests"] for r in runs)/len(runs)),
            "Third-Party Requests": int(sum(r["Third-Party Requests"] for r in runs)/len(runs)),
            "Tracking Density": round(sum(r["Tracking Density"] for r in runs)/len(runs), 3),
            "Load Time": round(sum(r["Load Time"] for r in runs)/len(runs), 2),
            "Total Data (KB)": round(sum(r["Total Data"] for r in runs)/len(runs), 2),
            "Third-Party Data (KB)": round(sum(r["Third-Party Data"] for r in runs)/len(runs), 2),
            "Data Ratio": round(sum(r["Data Ratio"] for r in runs)/len(runs), 3),
            "Unique Domains": int(sum(r["Unique Domains"] for r in runs)/len(runs)),
            "Top Domains": runs[0]["Top Domains"]
        }

        avg["Label"] = "Tracking-heavy" if avg["Tracking Density"] > 0.5 else "Privacy-aware"

        print(avg)
        return avg


# -------- MAIN --------

async def main():
    async with async_playwright() as playwright:
        tasks = [analyze_site(playwright, item) for item in URLS]
        results = await asyncio.gather(*tasks)

    results = [r for r in results if r]

    # Save main CSV
    if results:
        with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)

    # -------- CATEGORY AGGREGATION --------
    category_summary = {}

    for r in results:
        cat = r["Category"]
        if cat not in category_summary:
            category_summary[cat] = []
        category_summary[cat].append(r)

    print("\n=== CATEGORY SUMMARY ===")

    for cat, items in category_summary.items():
        avg_density = sum(i["Tracking Density"] for i in items)/len(items)
        avg_load = sum(i["Load Time"] for i in items)/len(items)

        print(f"{cat} → Avg Density: {round(avg_density,3)}, Avg Load: {round(avg_load,2)}s")


if __name__ == "__main__":
    asyncio.run(main())