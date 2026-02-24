"""
HTML report generator — Organic botanical style for natural health practitioners.
"""

from datetime import datetime


def generate_html_report(
    brand: str,
    location: str,
    brand_data: dict,
    competitors_data: list,
    kimi_analysis: str,
    kimi_competitive: str,
) -> str:
    chatgpt     = brand_data.get("chatgpt", {})
    google      = brand_data.get("google", {})
    chatgpt_resp= brand_data.get("chatgpt_response", {})
    sq_result   = brand_data.get("search_query_result", {})
    sq_text     = brand_data.get("search_query_text", "")
    sq_advice   = brand_data.get("kimi_query_advice", "")

    total_mentions    = chatgpt.get("mentions", 0)    + google.get("mentions", 0)
    total_impressions = chatgpt.get("impressions", 0) + google.get("impressions", 0)
    total_volume      = chatgpt.get("ai_search_volume", 0) + google.get("ai_search_volume", 0)
    date_str = datetime.now().strftime("%B %d, %Y")

    # ── Sources ──
    sources_html = ""
    for i, s in enumerate(chatgpt.get("top_sources", [])[:8], 1):
        domain   = s.get("domain", s) if isinstance(s, dict) else str(s)
        mentions = s.get("mentions", 0) if isinstance(s, dict) else 0
        m_str    = f'<span class="src-count">{mentions:,}</span>' if mentions else ""
        sources_html += f"""
        <div class="src-row">
          <span class="src-rank">{i:02d}</span>
          <span class="src-domain">{domain}</span>
          {m_str}
        </div>"""

    # ── Competitor rows ──
    comp_rows = ""
    for comp in competitors_data:
        c_cm = comp.get("chatgpt", {}).get("mentions", 0)
        c_gm = comp.get("google",  {}).get("mentions", 0)
        c_cv = comp.get("chatgpt", {}).get("ai_search_volume", 0)
        c_gv = comp.get("google",  {}).get("ai_search_volume", 0)
        comp_rows += f"""
        <tr>
          <td class="td-name">{comp.get('name','?')}</td>
          <td class="td-val green">{c_cm:,}</td>
          <td class="td-val terra">{c_gm:,}</td>
          <td class="td-val">{c_cv:,}</td>
          <td class="td-val">{c_gv:,}</td>
        </tr>"""

    # ── Search query section ──
    sq_section = ""
    if sq_text and sq_result.get("response_text"):
        mentioned = sq_result.get("brand_mentioned", False)
        if mentioned:
            badge = '<span class="badge badge-green">✓ Practice mentioned</span>'
        else:
            badge = '<span class="badge badge-terra">✗ Not mentioned — opportunity</span>'
        sq_resp = (sq_result.get("response_text", "") or "")[:1500]
        sq_resp = sq_resp.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        sq_section = f"""
        <div class="section">
          <div class="section-label">Search Query Analysis</div>
          <div class="card card-terra">
            <div class="query-label">Query: "{sq_text}"</div>
            {badge}
            <div class="prose" style="margin-top:1rem;">{sq_resp}</div>
          </div>
        </div>"""
        if sq_advice:
            sq_safe = sq_advice.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            sq_section += f"""
        <div class="section">
          <div class="section-label">How to Get Cited for This Query</div>
          <div class="card">
            <div class="prose">{sq_safe}</div>
          </div>
        </div>"""

    # ── Competitor section ──
    comp_section = ""
    if competitors_data:
        comp_section = f"""
        <div class="section">
          <div class="section-label">Competitive Landscape</div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th class="th-left">Practice / Brand</th>
                  <th>ChatGPT Mentions</th>
                  <th>Google AI Mentions</th>
                  <th>ChatGPT Volume</th>
                  <th>Google AI Volume</th>
                </tr>
              </thead>
              <tbody>
                <tr class="tr-you">
                  <td class="td-name td-you">{brand} <span class="you-tag">you</span></td>
                  <td class="td-val green">{chatgpt.get('mentions',0):,}</td>
                  <td class="td-val terra">{google.get('mentions',0):,}</td>
                  <td class="td-val">{chatgpt.get('ai_search_volume',0):,}</td>
                  <td class="td-val">{google.get('ai_search_volume',0):,}</td>
                </tr>
                {comp_rows}
              </tbody>
            </table>
          </div>
        </div>"""

        if kimi_competitive:
            kc_safe = kimi_competitive.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            comp_section += f"""
        <div class="section">
          <div class="section-label">Competitive Intelligence</div>
          <div class="card">
            <div class="prose">{kc_safe}</div>
          </div>
        </div>"""

    # ── Kimi analysis ──
    analysis_safe = (kimi_analysis or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Visibility Report — {brand}</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;0,700;0,800;1,400;1,600&family=Nunito:wght@300;400;500;600&family=Fira+Code:wght@300;400;500&display=swap" rel="stylesheet">
<style>
  /* ── Reset ── */
  *, *::before, *::after {{ margin:0; padding:0; box-sizing:border-box; }}

  /* ── Tokens ── */
  :root {{
    --cream:   #F5EFE0;
    --cream-d: #EAE0CB;
    --surface: #FDFAF4;
    --card:    #FFFFFF;
    --card-w:  #FBF7EE;
    --forest:  #2C4A2E;
    --forest-m:#3D6B41;
    --sage:    #5E8B60;
    --sage-l:  rgba(94,139,96,0.12);
    --terra:   #C4714A;
    --terra-l: rgba(196,113,74,0.08);
    --sand:    #C9B99A;
    --text:    #2A2018;
    --muted:   #7A6856;
    --dim:     #A89880;
    --border:  rgba(94,139,96,0.2);
    --shadow:  0 2px 16px rgba(44,74,46,0.08);
  }}

  /* ── Base ── */
  body {{
    background: var(--cream);
    background-image:
      radial-gradient(ellipse 100% 50% at 0% 0%, rgba(94,139,96,0.08) 0%, transparent 50%),
      radial-gradient(ellipse 80% 40% at 100% 100%, rgba(196,113,74,0.06) 0%, transparent 50%);
    color: var(--text);
    font-family: 'Nunito', sans-serif;
    font-size: 14px;
    line-height: 1.6;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .page {{ max-width: 860px; margin: 0 auto; padding: 3.5rem 2.5rem 4rem; }}

  /* ── Header ── */
  .header {{
    border-bottom: 2px solid var(--border);
    padding-bottom: 2.5rem;
    margin-bottom: 3rem;
  }}
  .header-top {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 2rem;
  }}
  .logo {{
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-family: 'Fira Code', monospace;
    font-size: 0.65rem;
    color: var(--terra);
    letter-spacing: 0.2em;
    text-transform: uppercase;
  }}
  .logo-line {{ display:inline-block; width:18px; height:1.5px; background:var(--terra); }}
  .report-date {{
    font-family: 'Fira Code', monospace;
    font-size: 0.65rem;
    color: var(--dim);
    letter-spacing: 0.08em;
  }}
  .brand-name {{
    font-family: 'Playfair Display', serif;
    font-size: 2.6rem;
    font-weight: 800;
    color: var(--forest);
    line-height: 1.15;
    letter-spacing: -0.01em;
    margin-bottom: 0.5rem;
  }}
  .brand-name em {{ font-style: italic; color: var(--terra); }}
  .brand-meta {{
    font-family: 'Fira Code', monospace;
    font-size: 0.65rem;
    color: var(--dim);
    letter-spacing: 0.1em;
    text-transform: uppercase;
  }}

  /* ── Section ── */
  .section {{ margin-bottom: 3rem; }}
  .section-label {{
    display: flex;
    align-items: center;
    gap: 0.65rem;
    font-family: 'Fira Code', monospace;
    font-size: 0.62rem;
    color: var(--muted);
    letter-spacing: 0.18em;
    text-transform: uppercase;
    border-bottom: 1.5px solid var(--border);
    padding-bottom: 0.6rem;
    margin-bottom: 1.25rem;
  }}
  .section-label::before {{
    content: '';
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--terra);
    flex-shrink: 0;
  }}

  /* ── Metrics grid ── */
  .metrics-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1rem;
  }}
  .metric-card {{
    background: var(--card);
    border: 1.5px solid var(--border);
    border-radius: 14px;
    padding: 1.25rem 1.5rem;
    box-shadow: var(--shadow);
  }}
  .metric-label {{
    font-family: 'Fira Code', monospace;
    font-size: 0.6rem;
    color: var(--dim);
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 0.4rem;
  }}
  .metric-value {{
    font-family: 'Playfair Display', serif;
    font-size: 1.9rem;
    font-weight: 700;
    color: var(--forest);
    line-height: 1;
  }}
  .metric-sub {{
    font-size: 0.72rem;
    color: var(--dim);
    margin-top: 0.35rem;
  }}

  /* ── Platform grid ── */
  .platform-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
  }}
  .platform-card {{
    background: var(--card);
    border: 1.5px solid var(--border);
    border-radius: 14px;
    padding: 1.4rem;
    box-shadow: var(--shadow);
  }}
  .platform-card.chatgpt {{ border-top: 3px solid var(--forest); }}
  .platform-card.google  {{ border-top: 3px solid var(--terra);  }}
  .platform-name {{
    font-family: 'Playfair Display', serif;
    font-size: 1rem;
    font-weight: 700;
    margin-bottom: 1rem;
  }}
  .platform-name.chatgpt {{ color: var(--forest); }}
  .platform-name.google  {{ color: var(--terra);  }}
  .p-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.55rem 0;
    border-bottom: 1px solid rgba(94,139,96,0.1);
    font-size: 0.82rem;
  }}
  .p-row:last-child {{ border: none; padding-bottom: 0; }}
  .p-label {{ color: var(--muted); }}
  .p-val   {{ font-family: 'Fira Code', monospace; font-size: 0.82rem; color: var(--text); }}

  /* ── Cards ── */
  .card {{
    background: var(--card-w);
    border: 1.5px solid var(--border);
    border-radius: 14px;
    padding: 1.6rem 1.75rem;
    box-shadow: var(--shadow);
  }}
  .card-terra {{ border-left: 4px solid var(--terra); }}
  .card-sage  {{ border-left: 4px solid var(--sage);  }}

  /* ── Quote card ── */
  .card-quote {{
    background: var(--card-w);
    border: 1.5px solid var(--border);
    border-left: 4px solid var(--sage);
    border-radius: 14px;
    padding: 1.6rem 1.75rem;
    box-shadow: var(--shadow);
    position: relative;
    overflow: hidden;
  }}
  .quote-mark {{
    position: absolute;
    top: -0.5rem;
    right: 1.25rem;
    font-family: 'Playfair Display', serif;
    font-size: 5rem;
    color: rgba(94,139,96,0.08);
    line-height: 1;
    user-select: none;
  }}
  .quote-prose {{ position: relative; }}
  .quote-source {{
    margin-top: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-family: 'Fira Code', monospace;
    font-size: 0.62rem;
    color: var(--dim);
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }}
  .quote-source::before {{
    content: '';
    display: inline-block;
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--terra);
  }}

  /* ── Prose ── */
  .prose {{
    font-size: 0.875rem;
    line-height: 1.85;
    color: var(--muted);
    white-space: pre-wrap;
  }}

  /* ── Badge ── */
  .badge {{
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.28rem 0.8rem;
    border-radius: 20px;
    font-family: 'Fira Code', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.08em;
    margin-bottom: 1rem;
  }}
  .badge-green {{ background:rgba(94,139,96,0.12); border:1px solid rgba(94,139,96,0.3); color:var(--forest-m); }}
  .badge-terra {{ background:var(--terra-l); border:1px solid rgba(196,113,74,0.3); color:var(--terra); }}
  .query-label {{
    font-family: 'Fira Code', monospace;
    font-size: 0.62rem;
    color: var(--dim);
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 0.75rem;
  }}

  /* ── Sources ── */
  .sources-wrap {{
    background: var(--card);
    border: 1.5px solid var(--border);
    border-radius: 14px;
    padding: 0.25rem 1.25rem;
    box-shadow: var(--shadow);
  }}
  .src-row {{
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 0.65rem 0;
    border-bottom: 1px solid rgba(94,139,96,0.1);
  }}
  .src-row:last-child {{ border: none; }}
  .src-rank   {{ font-family:'Fira Code',monospace; font-size:0.68rem; color:var(--sage); min-width:24px; font-weight:500; }}
  .src-domain {{ font-size:0.85rem; color:var(--muted); flex:1; }}
  .src-count  {{ font-family:'Fira Code',monospace; font-size:0.68rem; color:var(--dim); }}

  /* ── Table ── */
  .table-wrap {{ background:var(--card); border:1.5px solid var(--border); border-radius:14px; overflow:hidden; box-shadow:var(--shadow); }}
  table {{ width:100%; border-collapse:collapse; }}
  thead tr {{ background:rgba(94,139,96,0.06); border-bottom:1.5px solid var(--border); }}
  th {{
    padding: 0.7rem 1rem;
    font-family: 'Fira Code', monospace;
    font-size: 0.6rem;
    color: var(--dim);
    letter-spacing: 0.12em;
    text-transform: uppercase;
    text-align: right;
    font-weight: 400;
  }}
  th.th-left {{ text-align: left; }}
  tbody tr {{ border-bottom: 1px solid rgba(94,139,96,0.1); }}
  tbody tr:last-child {{ border: none; }}
  tbody tr:hover {{ background: rgba(94,139,96,0.03); }}
  .tr-you {{ background: rgba(196,113,74,0.05) !important; border-bottom: 1.5px solid rgba(196,113,74,0.18) !important; }}
  td {{ padding: 0.75rem 1rem; font-size: 0.85rem; color: var(--text); }}
  .td-name {{ font-family:'Nunito',sans-serif; font-weight:600; color:var(--forest); }}
  .td-you  {{ color:var(--terra) !important; }}
  .td-val  {{ font-family:'Fira Code',monospace; font-size:0.8rem; text-align:right; color:var(--muted); }}
  .green   {{ color:var(--forest-m) !important; font-weight:500; }}
  .terra   {{ color:var(--terra)    !important; font-weight:500; }}
  .you-tag {{
    font-size: 0.58rem;
    font-family: 'Fira Code', monospace;
    color: var(--terra);
    background: rgba(196,113,74,0.1);
    padding: 0.12rem 0.38rem;
    border-radius: 4px;
    margin-left: 0.35rem;
    letter-spacing: 0.06em;
    vertical-align: middle;
  }}

  /* ── Footer ── */
  .footer {{
    border-top: 1.5px solid var(--border);
    padding-top: 1.5rem;
    margin-top: 3rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .footer-brand {{
    font-family: 'Playfair Display', serif;
    font-size: 0.8rem;
    color: var(--muted);
    font-style: italic;
  }}
  .footer-meta {{
    font-family: 'Fira Code', monospace;
    font-size: 0.6rem;
    color: var(--dim);
    letter-spacing: 0.08em;
    text-align: right;
  }}

  /* ── Print ── */
  @media print {{
    body {{ background: white; }}
    .section {{ page-break-inside: avoid; }}
  }}
</style>
</head>
<body>
<div class="page">

  <!-- Header -->
  <div class="header">
    <div class="header-top">
      <div class="logo">
        <span class="logo-line"></span>
        AI VISIBILITY INTELLIGENCE
      </div>
      <div class="report-date">{date_str}</div>
    </div>
    <div class="brand-name">Visibility Report<br><em>{brand}</em></div>
    <div class="brand-meta">
      Location: {location} &nbsp;·&nbsp;
      Platforms: ChatGPT + Google AI &nbsp;·&nbsp;
      Powered by Kimi AI
    </div>
  </div>

  <!-- Overview Metrics -->
  <div class="section">
    <div class="section-label">Overview Metrics</div>
    <div class="metrics-grid">
      <div class="metric-card">
        <div class="metric-label">Total AI Mentions</div>
        <div class="metric-value">{total_mentions:,}</div>
        <div class="metric-sub">Across all AI platforms</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">AI Search Volume</div>
        <div class="metric-value">{total_volume:,}</div>
        <div class="metric-sub">Monthly AI searches</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">Total Impressions</div>
        <div class="metric-value">{total_impressions:,}</div>
        <div class="metric-sub">Estimated impressions</div>
      </div>
    </div>
  </div>

  <!-- Platform Breakdown -->
  <div class="section">
    <div class="section-label">Platform Breakdown</div>
    <div class="platform-grid">
      <div class="platform-card chatgpt">
        <div class="platform-name chatgpt">ChatGPT</div>
        <div class="p-row"><span class="p-label">Mentions</span><span class="p-val">{chatgpt.get('mentions',0):,}</span></div>
        <div class="p-row"><span class="p-label">AI Search Volume</span><span class="p-val">{chatgpt.get('ai_search_volume',0):,}</span></div>
        <div class="p-row"><span class="p-label">Impressions</span><span class="p-val">{chatgpt.get('impressions',0):,}</span></div>
      </div>
      <div class="platform-card google">
        <div class="platform-name google">Google AI</div>
        <div class="p-row"><span class="p-label">Mentions</span><span class="p-val">{google.get('mentions',0):,}</span></div>
        <div class="p-row"><span class="p-label">AI Search Volume</span><span class="p-val">{google.get('ai_search_volume',0):,}</span></div>
        <div class="p-row"><span class="p-label">Impressions</span><span class="p-val">{google.get('impressions',0):,}</span></div>
      </div>
    </div>
  </div>

  <!-- Kimi Analysis -->
  <div class="section">
    <div class="section-label">AI Analysis</div>
    <div class="card card-sage">
      <div class="prose">{analysis_safe}</div>
    </div>
  </div>

  {sq_section}

  <!-- Top Sources -->
  <div class="section">
    <div class="section-label">Top Cited Sources (ChatGPT)</div>
    <div class="sources-wrap">
      {sources_html if sources_html else '<div class="src-row"><span class="src-domain">No source data available.</span></div>'}
    </div>
  </div>

  {comp_section}

  <!-- Footer -->
  <div class="footer">
    <div class="footer-brand">AI Visibility Intelligence &mdash; Confidential Report</div>
    <div class="footer-meta">DataForSEO &amp; Kimi AI<br>{date_str}</div>
  </div>

</div>
</body>
</html>"""
