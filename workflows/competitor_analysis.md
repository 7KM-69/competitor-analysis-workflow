# Workflow: Competitor Analysis & Research

**Objective:** Produce a branded PDF report analyzing competitors in NovaTech's market, identifying what works, market gaps, and strategic recommendations.

**Trigger:** Manual — run when a fresh competitive analysis is needed.

**Inputs Required:**
- Business details (answered interactively in Step 1)
- `.env` with `OPENROUTER_API_KEY` and `TAVILY_API_KEY`

**Output:** `.tmp/NovaTech_Competitor_Report_[DATE].pdf`

---

## Step 1 — Save Business Profile

**Tool:** `tools/save_business_profile.py`

```bash
python tools/save_business_profile.py
```

- Answer the prompts with NovaTech's current details
- Output: `.tmp/business_profile.json`
- **Skip if** `.tmp/business_profile.json` already exists and is up to date

---

## Step 2 — Discover Competitors

**Tool:** `tools/discover_competitors.py`

```bash
python tools/discover_competitors.py
```

- Uses Tavily to search for competitors in NovaTech's space
- Uses Claude (via OpenRouter) to rank and filter to the 5-8 most relevant
- Output: `.tmp/competitors_list.json`

**If the list looks wrong:** Edit `.tmp/competitors_list.json` manually to add/remove competitors before proceeding.

---

## Step 3 — Scrape All Competitors

**Tool:** `tools/scrape_competitor.py`

```bash
python tools/scrape_competitor.py --all
```

- Scrapes each competitor from `competitors_list.json`
- Output: `.tmp/competitor_[name]_raw.json` for each

**Edge cases:**
- If a site blocks scraping, Tavily search results will still provide coverage
- For paywalled pricing pages, the tool will note "pricing unknown"

---

## Step 4 — Analyze Competitors with AI

**Tool:** `tools/analyze_competitors.py`

```bash
python tools/analyze_competitors.py
```

- Sends each raw file to Claude for structured analysis
- Output: `.tmp/competitor_[name]_analysis.json` + `.tmp/all_competitors_analysis.json`

**Note:** This step makes API calls per competitor. Check OpenRouter credits before running on large lists.

---

## Step 5 — Generate Strategic Insights

**Tool:** `tools/generate_insights.py`

```bash
python tools/generate_insights.py
```

- Compares NovaTech's profile against all competitor analyses
- Produces Gap Analysis, opportunities, and recommendations
- Output: `.tmp/insights_report.json`

---

## Step 6 — Generate PDF Report

**Tool:** `tools/generate_pdf_report.py`

```bash
python tools/generate_pdf_report.py
```

- Renders the branded HTML template with all data
- Converts to PDF via WeasyPrint
- Output: `.tmp/NovaTech_Competitor_Report_[DATE].pdf`

**If WeasyPrint fails:** The HTML version is saved at `.tmp/report_[DATE].html` — open in browser and print to PDF as fallback.

---

## Full Run (All Steps)

```bash
python tools/save_business_profile.py
python tools/discover_competitors.py
python tools/scrape_competitor.py --all
python tools/analyze_competitors.py
python tools/generate_insights.py
python tools/generate_pdf_report.py
```

---

## Notes & Lessons Learned

- Tavily free tier: 1,000 searches/month — each full run uses ~30-40 searches
- OpenRouter Claude 3.5 Sonnet: most cost-effective model for this workflow
- WeasyPrint requires GTK on Windows — install via: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer
- `.tmp/` files are disposable — all important output is the final PDF
