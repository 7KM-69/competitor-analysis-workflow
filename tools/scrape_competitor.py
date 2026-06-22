"""
Tool: scrape_competitor.py
Scrapes a competitor's website using Tavily to gather structured data.
Usage: python tools/scrape_competitor.py
       python tools/scrape_competitor.py --all   (processes all from competitors_list.json)
"""

import json
import os
import sys
import re
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
COMPETITORS_PATH = ".tmp/competitors_list.json"


def sanitize_filename(name):
    return re.sub(r'[^a-zA-Z0-9_-]', '_', name.lower())


def scrape_with_tavily(name, website):
    client = TavilyClient(api_key=TAVILY_API_KEY)

    queries = [
        f"site:{website} pricing plans",
        f"site:{website} features",
        f"{name} software reviews features pricing 2025",
        f"{name} customer testimonials case studies",
    ]

    print(f"\n[*] Scraping: {name} ({website})")
    all_content = []

    for query in queries:
        print(f"  → {query}")
        try:
            results = client.search(query=query, max_results=3, include_answer=True)
            answer = results.get("answer", "")
            if answer:
                all_content.append({"source": query, "content": answer})
            for r in results.get("results", []):
                all_content.append({
                    "source": r.get("url", ""),
                    "content": r.get("content", "")[:500]
                })
        except Exception as e:
            print(f"    [!] Query failed: {e}")

    return all_content


def scrape_homepage(website):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(website, headers=headers, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)
        return text[:3000]
    except Exception as e:
        print(f"  [!] Homepage scrape failed: {e}")
        return ""


def process_competitor(competitor):
    name = competitor["name"]
    website = competitor["website"]

    tavily_data = scrape_with_tavily(name, website)
    homepage_text = scrape_homepage(website)

    output = {
        "name": name,
        "website": website,
        "description": competitor.get("description", ""),
        "homepage_text": homepage_text,
        "search_results": tavily_data,
    }

    filename = f".tmp/competitor_{sanitize_filename(name)}_raw.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"  ✓ Saved to {filename}")
    return filename


def main():
    os.makedirs(".tmp", exist_ok=True)

    if "--all" in sys.argv:
        if not os.path.exists(COMPETITORS_PATH):
            print("[!] competitors_list.json not found. Run discover_competitors.py first.")
            sys.exit(1)
        with open(COMPETITORS_PATH, "r", encoding="utf-8") as f:
            competitors = json.load(f)
        print(f"[*] Processing {len(competitors)} competitors...")
        for c in competitors:
            process_competitor(c)
    else:
        name = input("Competitor Name: ").strip()
        website = input("Competitor Website URL: ").strip()
        process_competitor({"name": name, "website": website, "description": ""})

    print("\n✓ Scraping complete.")

if __name__ == "__main__":
    main()
