"""
Tool: discover_competitors.py
Uses Tavily to search for competitors based on the business profile,
then uses OpenRouter/Claude to rank and filter results.
Usage: python tools/discover_competitors.py
"""

import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.stdout.reconfigure(encoding="utf-8")
from tavily import TavilyClient
from openai import OpenAI

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
PROFILE_PATH = ".tmp/business_profile.json"
OUTPUT_PATH = ".tmp/competitors_list.json"


def load_profile():
    if not os.path.exists(PROFILE_PATH):
        raise FileNotFoundError(f"Business profile not found. Run save_business_profile.py first.")
    with open(PROFILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def search_competitors(profile):
    client = TavilyClient(api_key=TAVILY_API_KEY)

    industry = profile.get("industry", "")
    geography = profile.get("geography", "")
    products = ", ".join(profile.get("products_services", []))

    queries = [
        f"top {industry} SaaS competitors {geography} 2024 2025",
        f"best {industry} software companies alternatives {geography}",
        f"companies offering {products} software {geography}",
    ]

    print(f"\n[*] Searching for competitors in: {industry} | {geography}")

    raw_results = []
    for query in queries:
        print(f"  >> {query}")
        results = client.search(query=query, max_results=5, include_answer=True)
        raw_results.extend(results.get("results", []))

    return raw_results


def rank_with_ai(profile, raw_results):
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=OPENROUTER_API_KEY,
    )

    results_text = "\n".join([
        f"- Title: {r.get('title', '')}\n  URL: {r.get('url', '')}\n  Snippet: {r.get('content', '')[:300]}"
        for r in raw_results
    ])

    prompt = f"""You are a market research analyst. Based on the following business profile and search results, identify the top 5-8 direct competitors.

BUSINESS PROFILE:
- Company: {profile.get('company_name')}
- Industry: {profile.get('industry')}
- Products/Services: {', '.join(profile.get('products_services', []))}
- Target Market: {profile.get('target_market')}
- Geography: {profile.get('geography')}

SEARCH RESULTS:
{results_text}

Return ONLY a valid JSON array. Each item must have:
- "name": company name
- "website": company website URL
- "description": 1-2 sentence description of what they do
- "relevance_reason": why they are a direct competitor

Example format:
[
  {{
    "name": "CompanyX",
    "website": "https://companyx.com",
    "description": "They offer AI automation tools for SMBs.",
    "relevance_reason": "Direct competitor in AI SaaS automation for MENA market."
  }}
]"""

    print("\n[*] Ranking and filtering competitors with AI...")
    response = client.chat.completions.create(
        model="anthropic/claude-haiku-4.5",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )

    content = response.choices[0].message.content.strip()

    # Extract JSON from markdown code block if present
    if "```" in content:
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    return json.loads(content)


def main():
    os.makedirs(".tmp", exist_ok=True)
    profile = load_profile()
    raw_results = search_competitors(profile)
    competitors = rank_with_ai(profile, raw_results)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(competitors, f, indent=2, ensure_ascii=False)

    print(f"\n[OK] Found {len(competitors)} competitors. Saved to {OUTPUT_PATH}\n")
    for i, c in enumerate(competitors, 1):
        print(f"  {i}. {c['name']} - {c['website']}")

if __name__ == "__main__":
    main()
