"""
generate_report.py
------------------
Reads subcategorize_progress.json and generates PHOTO_REPORT.html —
a full Digital Alchemy-branded analysis report with:
  - Executive Summary
  - Social Media Audit
  - Content Strategy Intelligence
  - Spending Audit
  - Business & Monetization Opportunities
  - Full Category Drill-down

Usage:
    python generate_report.py
"""

import json
from pathlib import Path
from collections import defaultdict, Counter
from datetime import datetime

# Update this to match your photos folder
BASE_DIR = Path(r"C:\YOUR\PHOTOS\FOLDER\HERE")
PROGRESS_FILE = BASE_DIR / "subcategorize_progress.json"
OUTPUT_FILE = BASE_DIR / "PHOTO_REPORT.html"

# Social platforms (for social media audit section)
SOCIAL_PLATFORMS = {
    "Facebook", "Twitter & X", "Instagram", "TikTok",
    "Snapchat", "Reddit", "YouTube", "BLK Dating App", "Dating Apps", "Messages & Texts"
}

# Spending categories
SPENDING_CATS = {"Receipts & Shopping"}

# AI/productivity categories
AI_CATS = {"ChatGPT & AI Tools"}


def load_data():
    if not PROGRESS_FILE.exists():
        # Fall back to organize_progress.json if subcategorize hasn't run yet
        fallback = BASE_DIR / "organize_progress.json"
        if fallback.exists():
            with open(fallback) as f:
                raw = json.load(f)
            # Convert to subcategorize format
            return {
                "processed": {
                    k: {"category": v, "subcategory": "Other", "description": ""}
                    for k, v in raw.get("processed", {}).items()
                },
                "errors": raw.get("errors", [])
            }
        return {"processed": {}, "errors": []}
    with open(PROGRESS_FILE) as f:
        return json.load(f)


def analyze(data):
    processed = data["processed"]
    items = list(processed.values())

    # Category counts
    cat_counts = Counter(item["category"] for item in items)

    # Sub-category counts per category
    subcat_counts = defaultdict(Counter)
    for item in items:
        subcat_counts[item["category"]][item["subcategory"]] += 1

    # Descriptions by category/subcategory
    descriptions = defaultdict(lambda: defaultdict(list))
    for item in items:
        if item.get("description"):
            descriptions[item["category"]][item["subcategory"]].append(item["description"])

    return cat_counts, subcat_counts, descriptions, len(items)


def pct(n, total):
    return f"{n/total*100:.1f}%" if total else "0%"


def bar(n, max_n, width=20):
    filled = int((n / max_n) * width) if max_n else 0
    return "█" * filled + "░" * (width - filled)


def monetization_insights(cat_counts, subcat_counts, descriptions):
    insights = []
    total = sum(cat_counts.values())

    # AI content
    ai_count = cat_counts.get("ChatGPT & AI Tools", 0)
    if ai_count > 50:
        ai_subs = subcat_counts.get("ChatGPT & AI Tools", {})
        top_ai = max(ai_subs, key=ai_subs.get) if ai_subs else "AI Tools"
        insights.append({
            "icon": "🤖",
            "title": f"{ai_count} AI Tool Screenshots = Validated Course Market",
            "body": f"You've screenshotted AI tools {ai_count} times. Your most captured topic: <strong>{top_ai}</strong>. "
                    f"This is documented proof your audience (and you) are deep in AI. "
                    f"A Digital Alchemy module on AI prompt engineering or specific tools would have instant credibility.",
            "action": "Create a '30 AI Tools I Actually Use' content series. Each screenshot is a ready-made post."
        })

    # Facebook dominance
    fb_count = cat_counts.get("Facebook", 0)
    if fb_count > 200:
        fb_subs = subcat_counts.get("Facebook", {})
        top_fb = sorted(fb_subs.items(), key=lambda x: x[1], reverse=True)[:2]
        top_str = " and ".join(f"{s[0]} ({s[1]})" for s in top_fb)
        insights.append({
            "icon": "📘",
            "title": f"Facebook is Your #1 Platform ({fb_count} screenshots)",
            "body": f"Top content you save: {top_str}. You're clearly active in Facebook groups and consuming "
                    f"high volumes of content there. Facebook Groups are still one of the best free community-building tools.",
            "action": "Launch a Digital Alchemy Facebook Group. Your existing engagement pattern shows you know what works there."
        })

    # Dating apps
    dating_count = cat_counts.get("Dating Apps", 0) + cat_counts.get("BLK Dating App", 0)
    if dating_count > 100:
        insights.append({
            "icon": "💬",
            "title": f"{dating_count} Dating App Screenshots = Untapped Content Niche",
            "body": "You've documented your dating app experience extensively. "
                    "Dating + AI is a rapidly growing content niche — AI-written bios, conversation starters, "
                    "profile optimization. Your real screenshots make for authentic, relatable content.",
            "action": "Consider a 'Using AI to Level Up Your Dating Profile' video/post series. Authentic + trending."
        })

    # Receipts / spending
    receipt_count = cat_counts.get("Receipts & Shopping", 0)
    if receipt_count > 50:
        spend_subs = subcat_counts.get("Receipts & Shopping", {})
        top_spend = max(spend_subs, key=spend_subs.get) if spend_subs else "Shopping"
        insights.append({
            "icon": "💳",
            "title": f"{receipt_count} Receipts Captured — Spending Audit Alert",
            "body": f"Your top spending category: <strong>{top_spend}</strong>. "
                    "Multiple screenshots of the same category = recurring purchases or comparison shopping.",
            "action": "Review the Receipts & Shopping folder for subscriptions you forgot about. Common savings: $50-200/month."
        })

    # Twitter/X
    twitter_count = cat_counts.get("Twitter & X", 0)
    if twitter_count > 200:
        tw_subs = subcat_counts.get("Twitter & X", {})
        top_tw = sorted(tw_subs.items(), key=lambda x: x[1], reverse=True)[:2]
        top_str = " and ".join(f"{s[0]} ({s[1]})" for s in top_tw)
        insights.append({
            "icon": "🐦",
            "title": f"Twitter/X Power User ({twitter_count} screenshots)",
            "body": f"Top content types you save: {top_str}. "
                    "High Twitter consumption = you're tapped into real-time conversations. "
                    "Threads that go viral are proven content formats.",
            "action": "Screenshot your most-saved Twitter content types and turn each one into a LinkedIn or IG carousel."
        })

    # YouTube
    yt_count = cat_counts.get("YouTube", 0)
    if yt_count > 50:
        yt_subs = subcat_counts.get("YouTube", {})
        top_yt = max(yt_subs, key=yt_subs.get) if yt_subs else "Content"
        insights.append({
            "icon": "▶️",
            "title": f"{yt_count} YouTube Screenshots — Content Research Gold",
            "body": f"Most captured YouTube content type: <strong>{top_yt}</strong>. "
                    "Every screenshotted YouTube video is proof of what content you find valuable enough to save.",
            "action": f"Create Digital Alchemy versions of your top {top_yt} YouTube content. You already know it resonates."
        })

    return insights


def generate_html(cat_counts, subcat_counts, descriptions, total, insights):
    # Social media breakdown
    social_total = sum(cat_counts.get(c, 0) for c in SOCIAL_PLATFORMS)
    social_data = {c: cat_counts[c] for c in SOCIAL_PLATFORMS if c in cat_counts}
    social_sorted = sorted(social_data.items(), key=lambda x: x[1], reverse=True)
    max_social = social_sorted[0][1] if social_sorted else 1

    # Full category sorted
    all_cats_sorted = sorted(cat_counts.items(), key=lambda x: x[1], reverse=True)
    max_cat = all_cats_sorted[0][1] if all_cats_sorted else 1

    # Spending breakdown
    spend_subs = subcat_counts.get("Receipts & Shopping", {})
    spend_sorted = sorted(spend_subs.items(), key=lambda x: x[1], reverse=True)

    # AI topics
    ai_subs = subcat_counts.get("ChatGPT & AI Tools", {})
    ai_sorted = sorted(ai_subs.items(), key=lambda x: x[1], reverse=True)

    # Build sub-category drill-down HTML
    drilldown_html = ""
    for cat, count in all_cats_sorted:
        subs = subcat_counts.get(cat, {})
        subs_sorted = sorted(subs.items(), key=lambda x: x[1], reverse=True)
        sub_rows = ""
        for sub, n in subs_sorted:
            descs = descriptions[cat][sub][:3]  # up to 3 sample descriptions
            desc_html = ""
            if descs:
                desc_html = "<ul class='desc-list'>" + "".join(f"<li>{d}</li>" for d in descs) + "</ul>"
            sub_rows += f"""
            <tr>
              <td class="sub-name">{sub}</td>
              <td class="sub-count">{n}</td>
              <td class="sub-pct">{pct(n, count)}</td>
              <td class="sub-desc">{desc_html}</td>
            </tr>"""
        drilldown_html += f"""
        <div class="category-block">
          <h3 class="cat-title">{cat} <span class="cat-count">{count} files</span></h3>
          <table class="sub-table">
            <thead><tr><th>Sub-category</th><th>Count</th><th>%</th><th>Sample Content</th></tr></thead>
            <tbody>{sub_rows}</tbody>
          </table>
        </div>"""

    # Insight cards HTML
    insight_cards = ""
    for ins in insights:
        insight_cards += f"""
        <div class="insight-card">
          <div class="insight-icon">{ins['icon']}</div>
          <div class="insight-body">
            <h3>{ins['title']}</h3>
            <p>{ins['body']}</p>
            <div class="action-box">
              <span class="action-label">ACTION:</span> {ins['action']}
            </div>
          </div>
        </div>"""

    # Social platform bars
    social_bars = ""
    for plat, n in social_sorted:
        social_bars += f"""
        <div class="platform-row">
          <div class="platform-name">{plat}</div>
          <div class="platform-bar-wrap">
            <div class="platform-bar" style="width:{int(n/max_social*100)}%"></div>
          </div>
          <div class="platform-num">{n} <span class="platform-pct">({pct(n, social_total)})</span></div>
        </div>"""

    # Top content types across all platforms (cross-platform subcategory aggregation)
    cross_counts = Counter()
    for cat, subs in subcat_counts.items():
        for sub, n in subs.items():
            if sub not in ("Other", "Random", "Personal"):
                cross_counts[sub] += n
    top_cross = cross_counts.most_common(10)
    cross_rows = ""
    for topic, n in top_cross:
        cross_rows += f"<tr><td>{topic}</td><td>{n}</td><td>{pct(n, total)}</td></tr>"

    # Spend rows
    spend_rows = "".join(
        f"<tr><td>{sub}</td><td>{n}</td><td>{pct(n, cat_counts.get('Receipts & Shopping', 1))}</td></tr>"
        for sub, n in spend_sorted
    )

    now = datetime.now().strftime("%B %d, %Y")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Digital Alchemy — Photo Intelligence Report</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  :root {{
    --bg: #0A0B0D;
    --card: #12131A;
    --border: #1E1F2B;
    --green: #40FF78;
    --gold: #FFDB40;
    --purple: #7A30FF;
    --blue: #00C8FF;
    --text: #E8E9F0;
    --muted: #6B6C7E;
  }}
  body {{ background: var(--bg); color: var(--text); font-family: 'Space Grotesk', sans-serif; line-height: 1.6; padding: 2rem; }}
  .header {{ text-align: center; padding: 3rem 0 2rem; border-bottom: 1px solid var(--border); margin-bottom: 3rem; }}
  .header h1 {{ font-size: 2.5rem; font-weight: 700; color: var(--green); letter-spacing: -0.5px; }}
  .header .subtitle {{ color: var(--muted); margin-top: 0.5rem; font-family: 'JetBrains Mono', monospace; font-size: 0.9rem; }}
  .header .meta {{ margin-top: 1rem; color: var(--muted); font-size: 0.85rem; }}
  .section {{ margin-bottom: 3rem; }}
  .section-title {{ font-size: 1.4rem; font-weight: 700; color: var(--gold); margin-bottom: 1.5rem; padding-bottom: 0.5rem; border-bottom: 1px solid var(--border); display: flex; align-items: center; gap: 0.75rem; }}
  .section-title::before {{ content: ''; display: block; width: 4px; height: 1.4rem; background: var(--gold); border-radius: 2px; }}
  .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin-bottom: 2rem; }}
  .stat-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1.25rem; text-align: center; }}
  .stat-number {{ font-size: 2.2rem; font-weight: 700; color: var(--green); font-family: 'JetBrains Mono', monospace; }}
  .stat-label {{ color: var(--muted); font-size: 0.8rem; margin-top: 0.25rem; text-transform: uppercase; letter-spacing: 0.5px; }}
  .cat-bar-list {{ display: flex; flex-direction: column; gap: 0.6rem; }}
  .cat-row {{ display: flex; align-items: center; gap: 1rem; }}
  .cat-name {{ width: 200px; font-size: 0.9rem; flex-shrink: 0; }}
  .cat-bar-wrap {{ flex: 1; background: var(--border); border-radius: 4px; height: 8px; overflow: hidden; }}
  .cat-bar {{ height: 100%; background: linear-gradient(90deg, var(--green), var(--blue)); border-radius: 4px; transition: width 0.3s; }}
  .cat-num {{ width: 60px; text-align: right; font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; color: var(--muted); }}
  .platform-row {{ display: flex; align-items: center; gap: 1rem; margin-bottom: 0.6rem; }}
  .platform-name {{ width: 160px; font-size: 0.9rem; flex-shrink: 0; }}
  .platform-bar-wrap {{ flex: 1; background: var(--border); border-radius: 4px; height: 10px; overflow: hidden; }}
  .platform-bar {{ height: 100%; background: linear-gradient(90deg, var(--purple), var(--blue)); border-radius: 4px; }}
  .platform-num {{ width: 80px; text-align: right; font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; }}
  .platform-pct {{ color: var(--muted); }}
  .insight-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1.5rem; margin-bottom: 1.25rem; display: flex; gap: 1.25rem; }}
  .insight-icon {{ font-size: 2rem; flex-shrink: 0; }}
  .insight-body h3 {{ font-size: 1rem; font-weight: 600; color: var(--green); margin-bottom: 0.5rem; }}
  .insight-body p {{ color: var(--text); font-size: 0.9rem; margin-bottom: 0.75rem; line-height: 1.6; }}
  .action-box {{ background: rgba(64,255,120,0.07); border-left: 3px solid var(--green); padding: 0.6rem 0.9rem; border-radius: 0 6px 6px 0; font-size: 0.85rem; }}
  .action-label {{ color: var(--green); font-weight: 700; margin-right: 0.4rem; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.875rem; }}
  th {{ background: var(--border); color: var(--muted); text-align: left; padding: 0.6rem 0.75rem; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.5px; }}
  td {{ padding: 0.6rem 0.75rem; border-bottom: 1px solid var(--border); vertical-align: top; }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td {{ background: rgba(255,255,255,0.02); }}
  .category-block {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1.25rem; margin-bottom: 1.25rem; }}
  .cat-title {{ font-size: 1rem; font-weight: 600; margin-bottom: 1rem; color: var(--blue); }}
  .cat-count {{ color: var(--muted); font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; font-weight: 400; margin-left: 0.5rem; }}
  .sub-name {{ font-weight: 500; color: var(--text); }}
  .sub-count {{ font-family: 'JetBrains Mono', monospace; color: var(--green); }}
  .sub-pct {{ color: var(--muted); font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; }}
  .sub-desc {{ color: var(--muted); font-size: 0.8rem; }}
  .desc-list {{ padding-left: 1rem; }}
  .desc-list li {{ margin-bottom: 0.2rem; }}
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1.25rem; }}
  .card h4 {{ color: var(--gold); font-size: 0.9rem; margin-bottom: 1rem; text-transform: uppercase; letter-spacing: 0.5px; }}
  .footer {{ text-align: center; padding: 2rem 0; color: var(--muted); font-size: 0.8rem; border-top: 1px solid var(--border); margin-top: 3rem; }}
  .footer a {{ color: var(--green); text-decoration: none; }}
  @media (max-width: 768px) {{ .two-col {{ grid-template-columns: 1fr; }} .cat-name {{ width: 140px; }} }}
</style>
</head>
<body>

<div class="header">
  <h1>Photo Intelligence Report</h1>
  <div class="subtitle">// Digital Alchemy Academy — DB Creations LLC</div>
  <div class="meta">Generated {now} &nbsp;|&nbsp; {total:,} photos analyzed</div>
</div>

<!-- EXECUTIVE SUMMARY -->
<div class="section">
  <div class="section-title">Executive Summary</div>
  <div class="stats-grid">
    <div class="stat-card">
      <div class="stat-number">{total:,}</div>
      <div class="stat-label">Total Photos</div>
    </div>
    <div class="stat-card">
      <div class="stat-number">{len(cat_counts)}</div>
      <div class="stat-label">Categories</div>
    </div>
    <div class="stat-card">
      <div class="stat-number">{sum(len(v) for v in subcat_counts.values())}</div>
      <div class="stat-label">Sub-categories</div>
    </div>
    <div class="stat-card">
      <div class="stat-number">{pct(social_total, total)}</div>
      <div class="stat-label">Social Media</div>
    </div>
    <div class="stat-card">
      <div class="stat-number">#{list(cat_counts.keys())[list(cat_counts.values()).index(max(cat_counts.values()))][:3].strip()}</div>
      <div class="stat-label">Top Platform</div>
    </div>
  </div>

  <div class="cat-bar-list">
    {''.join(f"""<div class="cat-row"><div class="cat-name">{cat}</div><div class="cat-bar-wrap"><div class="cat-bar" style="width:{int(n/max_cat*100)}%"></div></div><div class="cat-num">{n}</div></div>""" for cat, n in all_cats_sorted)}
  </div>
</div>

<!-- SOCIAL MEDIA AUDIT -->
<div class="section">
  <div class="section-title">Social Media Audit</div>
  <p style="color:var(--muted);margin-bottom:1.5rem;font-size:0.9rem">{social_total:,} of {total:,} screenshots ({pct(social_total, total)}) are from social platforms.</p>
  {social_bars}
</div>

<!-- CONTENT STRATEGY -->
<div class="section">
  <div class="section-title">Content Strategy Intelligence</div>
  <p style="color:var(--muted);margin-bottom:1.5rem;font-size:0.9rem">Top topics across all platforms — these are your validated interest areas and content opportunities.</p>
  <div class="card">
    <h4>Most Captured Topics (cross-platform)</h4>
    <table>
      <thead><tr><th>Topic</th><th>Count</th><th>% of All Photos</th></tr></thead>
      <tbody>{cross_rows}</tbody>
    </table>
  </div>
</div>

<!-- BUSINESS & MONETIZATION -->
<div class="section">
  <div class="section-title">Business & Monetization Opportunities</div>
  {insight_cards}
</div>

<!-- SPENDING AUDIT -->
<div class="section">
  <div class="section-title">Spending Audit</div>
  <p style="color:var(--muted);margin-bottom:1.5rem;font-size:0.9rem">{cat_counts.get('Receipts & Shopping', 0)} receipt/shopping screenshots captured.</p>
  <div class="two-col">
    <div class="card">
      <h4>Spending by Category</h4>
      <table>
        <thead><tr><th>Category</th><th>Screenshots</th><th>%</th></tr></thead>
        <tbody>{spend_rows if spend_rows else '<tr><td colspan="3" style="color:var(--muted)">No spending data yet</td></tr>'}</tbody>
      </table>
    </div>
    <div class="card">
      <h4>AI Tools Breakdown</h4>
      <table>
        <thead><tr><th>Topic</th><th>Screenshots</th></tr></thead>
        <tbody>{''.join(f"<tr><td>{sub}</td><td>{n}</td></tr>" for sub, n in ai_sorted) if ai_sorted else '<tr><td colspan="2" style="color:var(--muted)">No AI data yet</td></tr>'}</tbody>
      </table>
    </div>
  </div>
</div>

<!-- FULL DRILL-DOWN -->
<div class="section">
  <div class="section-title">Full Category Drill-down</div>
  {drilldown_html}
</div>

<div class="footer">
  Digital Alchemy Academy &nbsp;|&nbsp; <a href="https://beacons.ai/dbcreations">beacons.ai/dbcreations</a> &nbsp;|&nbsp; <a href="https://digitalalchemy.dev">digitalalchemy.dev</a>
</div>

</body>
</html>"""


def main():
    print("Loading data...")
    data = load_data()
    processed = data.get("processed", {})

    if not processed:
        print("No data found. Run subcategorize_photos.py (or organize_photos.py) first.")
        return

    print(f"Analyzing {len(processed):,} photos...")
    cat_counts, subcat_counts, descriptions, total = analyze(data)

    print("Generating monetization insights...")
    insights = monetization_insights(cat_counts, subcat_counts, descriptions)

    print("Building HTML report...")
    html = generate_html(cat_counts, subcat_counts, descriptions, total, insights)

    OUTPUT_FILE.write_text(html, encoding="utf-8")
    print(f"\nReport saved to: {OUTPUT_FILE}")
    print("Open PHOTO_REPORT.html in your browser!")


if __name__ == "__main__":
    main()
