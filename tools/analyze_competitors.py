"""
Tool: analyze_competitors.py
Sends scraped competitor data to Claude via OpenRouter for structured analysis.
Usage: python tools/analyze_competitors.py
"""

import json
import os
import glob
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
PROFILE_PATH = ".tmp/business_profile.json"


def load_profile():
    with open(PROFILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_raw_files():
    files = glob.glob(".tmp/competitor_*_raw.json")
    if not files:
        raise FileNotFoundError("No raw competitor files found. Run scrape_competitor.py --all first.")
    return files


def analyze_competitor(client, profile, raw_data):
    name = raw_data["name"]
    website = raw_data["website"]
    homepage = raw_data.get("homepage_text", "")[:2000]
    search_snippets = "\n".join([
        f"[{r.get('source', '')}]: {r.get('content', '')}"
        for r in raw_data.get("search_results", [])[:8]
    ])

    prompt = f"""You are a senior market research analyst. Analyze the following competitor data and return a structured JSON analysis.

OUR COMPANY CONTEXT:
- Name: {profile.get('company_name')}
- Industry: {profile.get('industry')}
- Products: {', '.join(profile.get('products_services', []))}
- Target Market: {profile.get('target_market')}
- Geography: {profile.get('geography')}

COMPETITOR: {name} ({website})

HOMEPAGE TEXT:
{homepage}

SEARCH RESULTS:
{search_snippets}

Return ONLY a valid JSON object with these exact keys:
{{
  "name": "{name}",
  "website": "{website}",
  "tagline": "their main tagline or value proposition",
  "target_audience": "who they serve",
  "main_products": ["product1", "product2"],
  "pricing_model": "subscription / freemium / usage-based / unknown",
  "pricing_tiers": "brief description of pricing tiers if known",
  "key_features": ["feature1", "feature2", "feature3"],
  "strengths": ["strength1", "strength2"],
  "weaknesses": ["weakness1", "weakness2"],
  "marketing_angle": "their main marketing message",
  "social_presence": "strong / moderate / weak / unknown",
  "customer_reviews_sentiment": "positive / mixed / negative / unknown",
  "threat_level": "high / medium / low",
  "threat_reason": "why this competitor is high/medium/low threat to us"
}}"""

    print(f"  [*] Analyzing: {name}")
    response = client.chat.completions.create(
        model="anthropic/claude-haiku-4.5",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )

    content = response.choices[0].message.content.strip()
    if "```" in content:
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    return json.loads(content)


def main():
    os.makedirs(".tmp", exist_ok=True)
    profile = load_profile()
    raw_files = load_raw_files()

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=OPENROUTER_API_KEY,
    )

    print(f"\n[*] Analyzing {len(raw_files)} competitors...\n")
    analyses = []

    for filepath in raw_files:
        with open(filepath, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        try:
            analysis = analyze_competitor(client, profile, raw_data)
            analyses.append(analysis)

            stem = os.path.basename(filepath).replace("_raw.json", "")
            out_path = os.path.join(".tmp", f"{stem}_analysis.json")
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(analysis, f, indent=2, ensure_ascii=False)
            print(f"  ✓ Saved: {out_path}")

        except Exception as e:
            print(f"  [!] Failed to analyze {filepath}: {e}")

    # Save combined analyses
    combined_path = ".tmp/all_competitors_analysis.json"
    with open(combined_path, "w", encoding="utf-8") as f:
        json.dump(analyses, f, indent=2, ensure_ascii=False)

    print(f"\n✓ All analyses saved to {combined_path}")

if __name__ == "__main__":
    main()
