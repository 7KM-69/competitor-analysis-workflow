# Competitor Analysis & Research Workflow

> **Built on the WAT Framework** (Workflows · Agents · Tools) — an architecture that separates AI reasoning from deterministic execution to maximize reliability.

A fully automated pipeline that researches your competitors, generates strategic insights, and delivers a **professionally branded PDF report** — all driven by AI.

---

## What It Does

1. **Profiles your business** — saves your company details as a structured reference
2. **Discovers competitors** — searches the web using Tavily AI and filters results with Claude
3. **Scrapes competitor data** — collects pricing, features, reviews, and marketing angles
4. **Analyzes with AI** — structured breakdown of each competitor's strengths, weaknesses, and threat level
5. **Generates Gap Analysis** — identifies market opportunities and strategic recommendations
6. **Outputs a branded PDF** — professional report matching your company's visual identity

---

## Project Structure

```
├── tools/                        # Python scripts (deterministic execution)
│   ├── save_business_profile.py  # Step 1: Save your business data
│   ├── discover_competitors.py   # Step 2: Find competitors via Tavily + Claude
│   ├── scrape_competitor.py      # Step 3: Collect competitor website data
│   ├── analyze_competitors.py    # Step 4: AI-powered competitor analysis
│   ├── generate_insights.py      # Step 5: Gap analysis & recommendations
│   └── generate_pdf_report.py    # Step 6: Generate branded PDF report
│
├── workflows/                    # Markdown SOPs (instructions for each workflow)
│   ├── competitor_analysis.md    # Full end-to-end workflow guide
│   └── market_monitoring.md      # Guide for ongoing competitor monitoring
│
├── assets/
│   └── report_template.html      # Branded HTML template for PDF generation
│
├── Brand Asset/                  # Your company's visual identity files
│   ├── Brand logo.png
│   └── Brand Asset Specification.html
│
├── .tmp/                         # Auto-generated intermediate files (gitignored)
├── .env                          # Your API keys (gitignored — never committed)
├── .env.example                  # Template showing required environment variables
├── requirements.txt              # Python dependencies
└── CLAUDE.md                     # WAT framework instructions for AI agents
```

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| AI Reasoning | Claude (via OpenRouter) | Competitor analysis & insights |
| Web Search | Tavily API | Competitor discovery & data collection |
| Web Scraping | requests + BeautifulSoup | Homepage data extraction |
| PDF Generation | Chrome Headless | HTML → PDF conversion |
| Framework | WAT (Workflows, Agents, Tools) | Architecture pattern |

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API keys
```bash
cp .env.example .env
```
Then edit `.env` and add your keys:
```
OPENROUTER_API_KEY=your_openrouter_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

**Get your keys:**
- OpenRouter: [openrouter.ai](https://openrouter.ai) — supports Claude, GPT, and more
- Tavily: [app.tavily.com](https://app.tavily.com) — free tier: 1,000 searches/month

---

## Usage

Run the steps in order (from the project root directory):

```bash
# Step 1 — Save your business profile
python tools/save_business_profile.py

# Step 2 — Discover competitors
python tools/discover_competitors.py

# Step 3 — Scrape all competitor websites
python tools/scrape_competitor.py --all

# Step 4 — AI analysis of each competitor
python tools/analyze_competitors.py

# Step 5 — Generate strategic insights & gap analysis
python tools/generate_insights.py

# Step 6 — Generate branded PDF report
python tools/generate_pdf_report.py
```

The final report is saved to: `.tmp/NovaTech_Competitor_Report_[DATE].pdf`

> **Note:** On Windows, run with `python -X utf8 tools/script_name.py` to ensure correct character encoding.

---

## Customizing the Brand

To adapt the report to your own brand:

1. Replace `Brand Asset/Brand logo.png` with your logo
2. Edit `assets/report_template.html` — update the CSS color variables:
   - `#1E293B` → your primary color
   - `#0EA5E9` → your accent color
   - `#F59E0B` → your highlight color

---

## Monitoring Competitors Over Time

After the initial report, use the lightweight monitoring workflow to track changes without running the full pipeline:

```bash
# Re-scrape a single competitor
python tools/scrape_competitor.py

# Re-analyze and regenerate insights
python tools/analyze_competitors.py
python tools/generate_insights.py
python tools/generate_pdf_report.py
```

See [`workflows/market_monitoring.md`](workflows/market_monitoring.md) for a full guide on what signals to monitor and how often.

---

## The WAT Framework

This project is built on the **WAT architecture**:

- **Workflows** (`workflows/`) — Plain-language SOPs that define objectives, steps, and edge cases
- **Agents** — The AI that reads workflows, makes decisions, and coordinates tools
- **Tools** (`tools/`) — Deterministic Python scripts that do the actual execution

This separation keeps the system reliable: AI handles reasoning, code handles execution.

---

## Requirements

- Python 3.10+
- Google Chrome (for PDF generation via headless mode)
- OpenRouter API key
- Tavily API key

---

## License

MIT License — free to use, modify, and distribute.
