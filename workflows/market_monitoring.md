# Workflow: Market Monitoring (Manual)

**Objective:** Keep tabs on competitor activity between full analysis runs. Run this when you want a quick pulse-check without regenerating the full report.

**Trigger:** Manual — run whenever you want to check for market changes.

**Inputs Required:**
- `.tmp/competitors_list.json` (from previous analysis run)
- `.env` with API keys

---

## When to Run This

| Situation | Action |
|-----------|--------|
| Competitor launches new product | Run Step 1 for that competitor only |
| Quarterly review | Run all steps, generate updated PDF |
| Heard about pricing change | Run Step 1 → Step 2 for that competitor |
| Preparing for sales call | Run full workflow → generate fresh PDF |

---

## Step 1 — Quick Scrape (Single Competitor)

```bash
python tools/scrape_competitor.py
```

Enter the competitor name and URL when prompted. Updates their `_raw.json` file.

---

## Step 2 — Re-Analyze Updated Competitor

```bash
python tools/analyze_competitors.py
```

Re-runs analysis on all raw files (including just-updated ones).

---

## Step 3 — Refresh Insights (Optional)

```bash
python tools/generate_insights.py
```

Re-generates insights if enough has changed to warrant a new strategic view.

---

## Step 4 — Generate Fresh PDF (Optional)

```bash
python tools/generate_pdf_report.py
```

Only needed if you want an updated report document.

---

## What to Watch For

Based on the initial analysis, monitor these signals:

| Signal | Why It Matters |
|--------|---------------|
| Competitor pricing page changes | Indicates repositioning or growth pressure |
| New feature announcements | May close a gap you're exploiting |
| New customer testimonials | Signals which verticals they're winning |
| Job postings (engineering/sales) | Reveals their strategic focus areas |
| Blog / content topics | Shows their thought leadership direction |

---

## Quick Competitor Check (No API needed)

Manually visit these pages every 2-4 weeks:
- Competitor pricing pages
- Their changelog / release notes
- G2 / Capterra / Trustpilot reviews
- LinkedIn company page (follower growth, posts)

Document any notable changes directly in `.tmp/competitors_list.json` under an `"notes"` field.
