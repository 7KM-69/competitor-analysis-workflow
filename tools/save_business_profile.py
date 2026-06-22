"""
Tool: save_business_profile.py
Saves business information to .tmp/business_profile.json for use across all workflow tools.
Usage: python tools/save_business_profile.py
"""

import json
import os

def get_input(prompt, required=True):
    while True:
        value = input(prompt).strip()
        if value or not required:
            return value
        print("  [!] This field is required.")

def main():
    os.makedirs(".tmp", exist_ok=True)
    output_path = ".tmp/business_profile.json"

    print("\n" + "="*60)
    print("  NovaTech WAT — Business Profile Setup")
    print("="*60)
    print("Fill in your business details. Press Enter to skip optional fields.\n")

    profile = {
        "company_name": get_input("Company Name: "),
        "tagline": get_input("Tagline / Value Proposition: ", required=False),
        "industry": get_input("Industry (e.g. AI SaaS, B2B Software): "),
        "target_market": get_input("Target Market / ICP (e.g. SMBs in MENA): "),
        "geography": get_input("Geographic Focus (e.g. Saudi Arabia, UAE, Global): "),
        "products_services": get_input("Main Products / Services (comma-separated): "),
        "key_features": get_input("Key Features / Differentiators (comma-separated): "),
        "pricing_model": get_input("Pricing Model (e.g. subscription, freemium, usage-based): ", required=False),
        "known_competitors": get_input("Known Competitors (comma-separated, optional): ", required=False),
        "strengths": get_input("Your Strengths (comma-separated): "),
        "weaknesses": get_input("Areas You Want to Improve (comma-separated, optional): ", required=False),
        "additional_context": get_input("Any additional context for the analysis (optional): ", required=False),
    }

    # Clean up comma-separated fields into lists
    list_fields = ["products_services", "key_features", "known_competitors", "strengths", "weaknesses"]
    for field in list_fields:
        if profile[field]:
            profile[field] = [item.strip() for item in profile[field].split(",") if item.strip()]
        else:
            profile[field] = []

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Business profile saved to {output_path}")
    print(json.dumps(profile, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
