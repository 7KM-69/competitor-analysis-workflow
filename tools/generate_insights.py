"""
Tool: generate_insights.py
Compares NovaTech's profile against all competitor analyses to produce
a strategic Gap Analysis and actionable recommendations.
Usage: python tools/generate_insights.py
"""

import json
import os
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
PROFILE_PATH = ".tmp/business_profile.json"
COMPETITORS_PATH = ".tmp/all_competitors_analysis.json"
OUTPUT_PATH = ".tmp/insights_report.json"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_insights(client, profile, competitors):
    competitors_summary = json.dumps(competitors, indent=2, ensure_ascii=False)

    prompt = f"""You are a senior strategic business analyst. Based on the business profile and competitor analyses below, produce a comprehensive strategic insights report.

OUR BUSINESS PROFILE:
{json.dumps(profile, indent=2, ensure_ascii=False)}

COMPETITOR ANALYSES:
{competitors_summary}

Return ONLY a valid JSON object with this exact structure:
{{
  "executive_summary": "2-3 sentence overview of the competitive landscape",
  "market_trends": [
    "trend 1 observed across competitors",
    "trend 2",
    "trend 3"
  ],
  "what_works_in_market": [
    {{
      "pattern": "what is working well for competitors",
      "examples": ["competitor A does X", "competitor B does Y"],
      "recommendation": "how NovaTech should adopt or adapt this"
    }}
  ],
  "competitor_strengths_summary": [
    {{
      "competitor": "name",
      "top_strength": "their biggest advantage",
      "threat_level": "high/medium/low"
    }}
  ],
  "gaps_and_opportunities": [
    {{
      "gap": "area where competitors are weak or missing",
      "opportunity": "how NovaTech can exploit this",
      "priority": "high/medium/low"
    }}
  ],
  "areas_to_improve": [
    {{
      "area": "what NovaTech should improve",
      "why": "evidence from competitor analysis",
      "action": "specific action to take"
    }}
  ],
  "strategic_recommendations": [
    {{
      "recommendation": "specific strategic action",
      "rationale": "why this matters",
      "timeframe": "short-term (0-3mo) / medium-term (3-6mo) / long-term (6mo+)"
    }}
  ],
  "positioning_suggestion": "recommended unique positioning statement for NovaTech based on gaps found",
  "monitoring_priorities": [
    "what to watch closely about competitor 1",
    "what to watch closely about competitor 2"
  ]
}}"""

    print("[*] Generating strategic insights with AI...")
    response = client.chat.completions.create(
        model="anthropic/claude-haiku-4.5",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=8000,
    )

    content = response.choices[0].message.content.strip()
    if "```" in content:
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        # Attempt to repair truncated JSON by finding the last complete top-level key
        import re
        # Find the last complete closing brace at depth 1
        depth = 0
        last_valid = 0
        for i, ch in enumerate(content):
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    last_valid = i + 1
        if last_valid:
            return json.loads(content[:last_valid])
        raise


def main():
    os.makedirs(".tmp", exist_ok=True)

    if not os.path.exists(PROFILE_PATH):
        print("[!] Business profile not found. Run save_business_profile.py first.")
        return
    if not os.path.exists(COMPETITORS_PATH):
        print("[!] Competitor analyses not found. Run analyze_competitors.py first.")
        return

    profile = load_json(PROFILE_PATH)
    competitors = load_json(COMPETITORS_PATH)

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=OPENROUTER_API_KEY,
    )

    insights = generate_insights(client, profile, competitors)
    insights["generated_at"] = datetime.now().isoformat()
    insights["company"] = profile.get("company_name", "")
    insights["competitors_analyzed"] = len(competitors)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(insights, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Insights report saved to {OUTPUT_PATH}")
    print(f"\n  Executive Summary:")
    print(f"  {insights.get('executive_summary', '')}")
    print(f"\n  Opportunities found: {len(insights.get('gaps_and_opportunities', []))}")
    print(f"  Strategic recommendations: {len(insights.get('strategic_recommendations', []))}")

if __name__ == "__main__":
    main()
