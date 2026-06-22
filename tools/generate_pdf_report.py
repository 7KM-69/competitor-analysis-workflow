"""
Tool: generate_pdf_report.py
Combines all analysis data into a branded HTML report and converts it to PDF using WeasyPrint.
Usage: python tools/generate_pdf_report.py
"""

import json
import os
import base64
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

PROFILE_PATH      = ".tmp/business_profile.json"
COMPETITORS_PATH  = ".tmp/all_competitors_analysis.json"
INSIGHTS_PATH     = ".tmp/insights_report.json"
TEMPLATE_PATH     = "assets/report_template.html"
LOGO_PATH         = "Brand Asset/Brand logo.png"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_template():
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        return f.read()


def logo_as_base64():
    if not os.path.exists(LOGO_PATH):
        return ""
    with open(LOGO_PATH, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/png;base64,{data}"


def badge(level):
    level = (level or "unknown").lower()
    cls = {"high": "badge-high", "medium": "badge-medium", "low": "badge-low"}.get(level, "badge-low")
    return f'<span class="badge {cls}">{level}</span>'


def li(items, css_class=""):
    if not items:
        return "<li>—</li>"
    cls = f' class="{css_class}"' if css_class else ""
    return "".join(f"<li{cls}>{item}</li>" for item in items)


def build_competitors_table(competitors):
    rows = ""
    for i, c in enumerate(competitors, 1):
        rows += f"""<tr>
          <td>{i}</td>
          <td><strong>{c.get('name','')}</strong><br><small style="color:#0EA5E9">{c.get('website','')}</small></td>
          <td>{c.get('target_audience','—')}</td>
          <td>{c.get('pricing_model','—')}</td>
          <td>{badge(c.get('threat_level',''))}</td>
        </tr>"""
    return rows


def build_competitor_profiles(competitors):
    html = ""
    for c in competitors:
        features_tags = "".join(f'<span class="tag">{f}</span>' for f in c.get("key_features", []))
        products_tags = "".join(f'<span class="tag">{p}</span>' for p in c.get("main_products", []))
        html += f"""
<div class="competitor-block">
  <div class="competitor-header">
    <div>
      <div class="competitor-name">{c.get('name','')}</div>
      <div class="competitor-url">{c.get('website','')}</div>
    </div>
    <div>{badge(c.get('threat_level',''))}</div>
  </div>

  <p><em>"{c.get('tagline','')}"</em></p>
  <p><strong>Target Audience:</strong> {c.get('target_audience','—')}</p>
  <p><strong>Pricing:</strong> {c.get('pricing_model','—')} — {c.get('pricing_tiers','')}</p>
  <p><strong>Marketing Angle:</strong> {c.get('marketing_angle','—')}</p>

  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px;">
    <div>
      <strong style="color:#16A34A;">Strengths</strong>
      <ul>{li(c.get('strengths',[]), 'check')}</ul>
    </div>
    <div>
      <strong style="color:#DC2626;">Weaknesses</strong>
      <ul>{li(c.get('weaknesses',[]), 'cross')}</ul>
    </div>
  </div>

  <div>
    <strong>Key Features:</strong>
    <div class="tag-list">{features_tags}</div>
  </div>
  <div style="margin-top:8px;">
    <strong>Main Products:</strong>
    <div class="tag-list">{products_tags}</div>
  </div>
  <p style="margin-top:8px;"><strong>Threat Reason:</strong> {c.get('threat_reason','—')}</p>
</div>
"""
    return html


def build_opportunities(gaps):
    html = ""
    for g in gaps:
        priority_color = {"high": "#DC2626", "medium": "#F59E0B", "low": "#16A34A"}.get(
            (g.get("priority") or "").lower(), "#94A3B8"
        )
        html += f"""
<div class="opportunity-card">
  <div class="opportunity-title">
    {g.get('gap','—')}
    <span style="float:right;font-size:8pt;color:{priority_color};font-weight:bold;">
      {(g.get('priority') or '').upper()} PRIORITY
    </span>
  </div>
  <div class="opportunity-action"><strong>Opportunity:</strong> {g.get('opportunity','—')}</div>
</div>"""
    return html


def build_improvements_table(improvements):
    rows = ""
    for item in improvements:
        rows += f"""<tr>
          <td><strong>{item.get('area','—')}</strong></td>
          <td>{item.get('why','—')}</td>
          <td>{item.get('action','—')}</td>
        </tr>"""
    return rows


def build_recommendations(recs):
    html = ""
    for r in recs:
        html += f"""
<div class="rec-card">
  <div class="rec-meta">{r.get('timeframe','').upper()}</div>
  <div class="rec-title">{r.get('recommendation','—')}</div>
  <div class="rec-body">{r.get('rationale','')}</div>
</div>"""
    return html


def render_template(template, profile, competitors, insights):
    now = datetime.now()
    logo_src = logo_as_base64()

    # Market trends
    trends_html = li(insights.get("market_trends", []))

    # Monitoring
    monitoring_html = li(insights.get("monitoring_priorities", []))

    replacements = {
        "{{ LOGO_PATH }}": logo_src,
        "{{ COMPANY_NAME }}": profile.get("company_name", ""),
        "{{ INDUSTRY }}": profile.get("industry", ""),
        "{{ TARGET_MARKET }}": profile.get("target_market", ""),
        "{{ GEOGRAPHY }}": profile.get("geography", ""),
        "{{ REPORT_DATE }}": now.strftime("%B %d, %Y"),
        "{{ REPORT_YEAR }}": str(now.year),
        "{{ COMPETITOR_COUNT }}": str(len(competitors)),
        "{{ EXECUTIVE_SUMMARY }}": insights.get("executive_summary", ""),
        "{{ MARKET_TRENDS_HTML }}": trends_html,
        "{{ COMPETITORS_TABLE_ROWS }}": build_competitors_table(competitors),
        "{{ COMPETITOR_PROFILES_HTML }}": build_competitor_profiles(competitors),
        "{{ OPPORTUNITIES_HTML }}": build_opportunities(insights.get("gaps_and_opportunities", [])),
        "{{ IMPROVEMENTS_TABLE_ROWS }}": build_improvements_table(insights.get("areas_to_improve", [])),
        "{{ RECOMMENDATIONS_HTML }}": build_recommendations(insights.get("strategic_recommendations", [])),
        "{{ POSITIONING_STATEMENT }}": insights.get("positioning_suggestion", "—"),
        "{{ MONITORING_HTML }}": monitoring_html,
    }

    html = template
    for key, value in replacements.items():
        html = html.replace(key, str(value))
    return html


def main():
    os.makedirs(".tmp", exist_ok=True)

    for path in [PROFILE_PATH, COMPETITORS_PATH, INSIGHTS_PATH]:
        if not os.path.exists(path):
            print(f"[!] Missing: {path}")
            print("    Run the workflow steps in order before generating the PDF.")
            return

    print("[*] Loading data...")
    profile     = load_json(PROFILE_PATH)
    competitors = load_json(COMPETITORS_PATH)
    insights    = load_json(INSIGHTS_PATH)
    template    = load_template()

    print("[*] Rendering HTML report...")
    html_content = render_template(template, profile, competitors, insights)

    date_str = datetime.now().strftime("%Y-%m-%d")
    html_out = f".tmp/report_{date_str}.html"
    with open(html_out, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"  ✓ HTML saved: {html_out}")

    pdf_out = f".tmp/NovaTech_Competitor_Report_{date_str}.pdf"

    # Try WeasyPrint first, fall back to xhtml2pdf
    pdf_generated = False

    try:
        from weasyprint import HTML
        HTML(filename=html_out).write_pdf(pdf_out)
        pdf_generated = True
        print(f"\n[OK] PDF generated via WeasyPrint: {pdf_out}")
    except Exception:
        pass

    if not pdf_generated:
        print("[*] Converting to PDF (xhtml2pdf)...")
        try:
            from xhtml2pdf import pisa
            with open(html_out, "r", encoding="utf-8") as src_f:
                html_str = src_f.read()
            with open(pdf_out, "wb") as dest_f:
                result = pisa.CreatePDF(html_str, dest=dest_f, encoding="utf-8")
            if not result.err:
                pdf_generated = True
                print(f"\n[OK] PDF generated via xhtml2pdf: {pdf_out}")
            else:
                print(f"[!] xhtml2pdf reported errors: {result.err}")
        except Exception as e:
            print(f"[!] xhtml2pdf failed: {e}")

    if not pdf_generated:
        print("[*] Converting to PDF (Chrome headless)...")
        try:
            import subprocess, shutil
            html_abs = os.path.abspath(html_out)
            pdf_abs  = os.path.abspath(pdf_out)
            browsers = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            ]
            browser = next((b for b in browsers if os.path.exists(b)), None)
            if not browser:
                raise FileNotFoundError("No Chrome/Edge found")
            subprocess.run([
                browser,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--print-to-pdf={pdf_abs}",
                "--print-to-pdf-no-header",
                f"file:///{html_abs.replace(os.sep, '/')}",
            ], check=True, capture_output=True)
            pdf_generated = True
            print(f"\n[OK] PDF generated via Chrome headless: {pdf_out}")
        except Exception as e:
            print(f"[!] Chrome headless failed: {e}")
            print(f"\n    HTML report is ready: {html_out}")
            print("    Open in Chrome > Ctrl+P > Save as PDF")

if __name__ == "__main__":
    main()
