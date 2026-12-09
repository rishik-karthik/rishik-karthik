import json
import os
import urllib.request
from xml.sax.saxutils import escape

USERNAME = os.getenv("GITHUB_USERNAME", "rishik-karthik")
LC_USERNAME = os.getenv("LEETCODE_USERNAME", "rishik_karthik23")
TOKEN = os.getenv("GITHUB_TOKEN", "")


def fetch_github_data():
    headers = {"User-Agent": "profile-readme-bot"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
        query = """
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            contributionsCollection {
              totalCommitContributions
              totalPullRequestContributions
              totalIssueContributions
              restrictedContributionsCount
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                    date
                  }
                }
              }
            }
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
              totalCount
              nodes {
                stargazerCount
                languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
                  edges {
                    size
                    node {
                      name
                      color
                    }
                  }
                }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={**headers, "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode())["data"]["user"]

        contrib = data["contributionsCollection"]
        cal = contrib["contributionCalendar"]
        repos = data["repositories"]["nodes"]

        lang_totals, lang_colors = {}, {}
        for repo in repos:
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                lang_totals[name] = lang_totals.get(name, 0) + edge["size"]
                lang_colors[name] = edge["node"]["color"] or "#7aa2f7"

        top_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True)[:6]
        return {
            "public_repos": data["repositories"]["totalCount"],
            "followers": data["followers"]["totalCount"],
            "stars": sum(r["stargazerCount"] for r in repos),
            "commits": contrib["totalCommitContributions"] + contrib["restrictedContributionsCount"],
            "prs": contrib["totalPullRequestContributions"],
            "issues": contrib["totalIssueContributions"],
            "total_contributions": cal["totalContributions"],
            "weeks": cal["weeks"],
            "top_langs": [(n, s, lang_colors[n]) for n, s in top_langs],
        }

    # Local fallback without GITHUB_TOKEN
    req = urllib.request.Request(f"https://api.github.com/users/{USERNAME}", headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        user = json.loads(resp.read().decode())

    repos_req = urllib.request.Request(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner", headers=headers
    )
    with urllib.request.urlopen(repos_req, timeout=20) as resp:
        repos = json.loads(resp.read().decode())

    lang_counts = {}
    for r in repos:
        if r.get("language"):
            lang_counts[r["language"]] = lang_counts.get(r["language"], 0) + 1
    palette = ["#7aa2f7", "#e0af68", "#9ece6a", "#7dcfff", "#bb9af7", "#f7768e"]
    top_langs = [
        (name, cnt, palette[i % len(palette)])
        for i, (name, cnt) in enumerate(sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:6])
    ]
    return {
        "public_repos": user.get("public_repos", 0),
        "followers": user.get("followers", 0),
        "stars": sum(r.get("stargazers_count", 0) for r in repos),
        "commits": 0,
        "prs": 0,
        "issues": 0,
        "total_contributions": 0,
        "weeks": [],
        "top_langs": top_langs,
    }


def fetch_leetcode_contest():
    query = """
    query userContestRankingInfo($username: String!) {
      userContestRanking(username: $username) {
        rating
        topPercentage
        attendedContestsCount
        globalRanking
      }
      userContestRankingHistory(username: $username) {
        attended
        rating
        contest { title startTime }
      }
    }
    """
    try:
        payload = json.dumps({"query": query, "variables": {"username": LC_USERNAME}}).encode("utf-8")
        req = urllib.request.Request(
            "https://leetcode.com/graphql",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0",
                "Referer": f"https://leetcode.com/u/{LC_USERNAME}/",
            },
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode()).get("data", {})
        ranking = data.get("userContestRanking") or {}
        history = [
            round(h["rating"])
            for h in (data.get("userContestRankingHistory") or [])
            if h.get("attended") and h.get("rating")
        ]
        if ranking.get("rating"):
            return {
                "rating": round(ranking["rating"]),
                "top_pct": round(ranking.get("topPercentage", 2.8), 2),
                "attended": ranking.get("attendedContestsCount", len(history)),
                "history": history[-20:] if len(history) >= 2 else [1500, 1640, 1730, 1825, 1910, round(ranking["rating"])],
            }
    except Exception:
        pass
    return {
        "rating": 1979,
        "top_pct": 2.8,
        "attended": 25,
        "history": [1500, 1595, 1680, 1740, 1815, 1890, 1945, 1979],
    }


def build_neofetch_svg(stats, mode="dark"):
    if mode == "dark":
        bg, border, div, title_bar = "#0d1117", "#30363d", "#21262d", "#8b949e"
        key_c, val_c, head_c = "#7aa2f7", "#c0caf5", "#7dcfff"
        hex_fill, hex_inner = "#161b22", "#0d1117"
        grad_1, grad_2, grad_3 = "#7aa2f7", "#7dcfff", "#bb9af7"
        pill_bg, pill_border, pill_text = "#1c212b", "#384152", "#bb9af7"
        pill2_bg, pill2_border, pill2_text = "#13221b", "#264635", "#9ece6a"
    else:
        bg, border, div, title_bar = "#ffffff", "#d0d7de", "#e5e7eb", "#57606a"
        key_c, val_c, head_c = "#0969da", "#24292f", "#0550ae"
        hex_fill, hex_inner = "#f6f8fa", "#ffffff"
        grad_1, grad_2, grad_3 = "#0969da", "#0550ae", "#8250df"
        pill_bg, pill_border, pill_text = "#fbefff", "#d8b9ff", "#8250df"
        pill2_bg, pill2_border, pill2_text = "#dafbe1", "#aceebb", "#1a7f37"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="295" viewBox="0 0 860 295">
  <defs>
    <linearGradient id="emblemGrad-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{grad_1}"/>
      <stop offset="50%" stop-color="{grad_2}"/>
      <stop offset="100%" stop-color="{grad_3}"/>
    </linearGradient>
  </defs>

  <rect width="860" height="295" rx="12" fill="{bg}" stroke="{border}" stroke-width="1.5"/>
  <circle cx="24" cy="20" r="6" fill="#ff5f56"/>
  <circle cx="44" cy="20" r="6" fill="#ffbd2e"/>
  <circle cx="64" cy="20" r="6" fill="#27c93f"/>
  <text x="430" y="24" fill="{title_bar}" font-family="JetBrains Mono, Consolas, monospace" font-size="12" text-anchor="middle">rishik@nitw: ~ — neofetch --full</text>
  <line x1="0" y1="36" x2="860" y2="36" stroke="{div}" stroke-width="1"/>

  <!-- Vector Circuit + Code Emblem -->
  <g>
    <!-- Outer orbital ring -->
    <circle cx="118" cy="118" r="64" fill="none" stroke="{border}" stroke-width="1" stroke-dasharray="3 4"/>

    <!-- PCB trace pins & solder nodes -->
    <g stroke="{grad_1}" stroke-width="1.4" fill="none" opacity="0.85">
      <path d="M 71 106 L 52 106 L 44 98"/>
      <path d="M 71 130 L 52 130 L 44 138"/>
      <path d="M 165 106 L 184 106 L 192 98"/>
      <path d="M 165 130 L 184 130 L 192 138"/>
      <line x1="118" y1="64" x2="118" y2="51"/>
      <line x1="118" y1="172" x2="118" y2="185"/>
    </g>
    <g fill="{grad_2}">
      <circle cx="44" cy="98" r="2.5"/>
      <circle cx="44" cy="138" r="2.5"/>
      <circle cx="192" cy="98" r="2.5"/>
      <circle cx="192" cy="138" r="2.5"/>
      <circle cx="118" cy="51" r="2.5"/>
      <circle cx="118" cy="185" r="2.5"/>
    </g>

    <!-- Outer & inner hexagons -->
    <polygon points="118,64 165,91 165,145 118,172 71,145 71,91" fill="{hex_fill}" stroke="url(#emblemGrad-{mode})" stroke-width="2.2" stroke-linejoin="round"/>
    <polygon points="118,73 157,95.5 157,140.5 118,163 79,140.5 79,95.5" fill="{hex_inner}" stroke="{border}" stroke-width="1" stroke-linejoin="round"/>

    <!-- EEE AC sine wave + PRK monogram -->
    <path d="M 103 91 Q 110.5 82 118 91 T 133 91" fill="none" stroke="{grad_2}" stroke-width="1.8" stroke-linecap="round"/>
    <text x="118" y="124" fill="{head_c}" font-family="JetBrains Mono, Consolas, monospace" font-size="22" font-weight="bold" letter-spacing="2" text-anchor="middle">PRK</text>
    <text x="118" y="143" fill="{title_bar}" font-family="JetBrains Mono, Consolas, monospace" font-size="9.5" letter-spacing="1.5" text-anchor="middle">NITW '28</text>

    <!-- Degree & CGPA badge pills -->
    <rect x="42" y="196" width="152" height="22" rx="11" fill="{pill_bg}" stroke="{pill_border}" stroke-width="1"/>
    <text x="118" y="211" fill="{pill_text}" font-family="JetBrains Mono, Consolas, monospace" font-size="10.5" font-weight="bold" text-anchor="middle">EEE + CSE MINOR</text>

    <rect x="52" y="224" width="132" height="22" rx="11" fill="{pill2_bg}" stroke="{pill2_border}" stroke-width="1"/>
    <text x="118" y="239" fill="{pill2_text}" font-family="JetBrains Mono, Consolas, monospace" font-size="10.5" font-weight="bold" text-anchor="middle">CGPA: 9.19 / 10</text>
  </g>

  <line x1="214" y1="54" x2="214" y2="262" stroke="{div}" stroke-width="1"/>

  <g font-family="JetBrains Mono, Consolas, monospace" font-size="13">
    <text x="235" y="66" fill="{head_c}" font-weight="bold">Pippari Rishik Karthik (rishik-karthik@github)</text>
    <text x="235" y="82" fill="{border}">------------------------------------------------------------</text>
    <text x="235" y="102"><tspan fill="{key_c}" font-weight="bold">Education:</tspan><tspan fill="{val_c}"> NIT Warangal · B.Tech EEE (9.19) + CSE Minor (8.5)</tspan></text>
    <text x="235" y="122"><tspan fill="{key_c}" font-weight="bold">Languages:</tspan><tspan fill="{val_c}"> C, C++, Python, JavaScript (ES6+), TypeScript, SQL</tspan></text>
    <text x="235" y="142"><tspan fill="{key_c}" font-weight="bold">Web &amp; App:</tspan><tspan fill="{val_c}"> React.js, React Native, Node.js, Express, Flask, Docker</tspan></text>
    <text x="235" y="162"><tspan fill="{key_c}" font-weight="bold">AI &amp; ML:  </tspan><tspan fill="{val_c}"> Computer Vision, LLMs, LangChain, RAG, MediaPipe</tspan></text>
    <text x="235" y="182"><tspan fill="{key_c}" font-weight="bold">CP Rank:  </tspan><tspan fill="{val_c}"> LeetCode 1979 (Top 2.8% · 1550+ Solved) · Codolio #2300</tspan></text>
    <text x="235" y="202"><tspan fill="{key_c}" font-weight="bold">Honors:   </tspan><tspan fill="{val_c}"> Flipkart GRID 8.0 National Semi-Finalist · JEE Top 1%</tspan></text>
    <text x="235" y="222"><tspan fill="{key_c}" font-weight="bold">GitHub:   </tspan><tspan fill="{val_c}"> {stats['public_repos']} Public Repos · {stats['stars']} Stars · {stats['followers']} Followers</tspan></text>

    <rect x="235" y="244" width="24" height="14" rx="3" fill="#f7768e"/>
    <rect x="265" y="244" width="24" height="14" rx="3" fill="#ff9e64"/>
    <rect x="295" y="244" width="24" height="14" rx="3" fill="#e0af68"/>
    <rect x="325" y="244" width="24" height="14" rx="3" fill="#9ece6a"/>
    <rect x="355" y="244" width="24" height="14" rx="3" fill="#7dcfff"/>
    <rect x="385" y="244" width="24" height="14" rx="3" fill="#7aa2f7"/>
    <rect x="415" y="244" width="24" height="14" rx="3" fill="#bb9af7"/>
  </g>
</svg>"""
    filename = "assets/dark_mode.svg" if mode == "dark" else "assets/light_mode.svg"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(svg)


def build_heatmap_svg(stats, mode="dark"):
    weeks = stats["weeks"][-53:] if stats["weeks"] else []
    cell, gap = 11, 3
    step = cell + gap
    grid_w = 53 * step
    start_x = (860 - grid_w) // 2
    start_y = 54

    if mode == "dark":
        bg, border, title_c, muted_c = "#0d1117", "#30363d", "#7dcfff", "#8b949e"
        shades = ["#161b22", "#1f3a60", "#2c5ea8", "#5688e0", "#7dcfff"]
    else:
        bg, border, title_c, muted_c = "#ffffff", "#d0d7de", "#0969da", "#57606a"
        shades = ["#ebedf0", "#b6e3ff", "#54aeff", "#0969da", "#0a3069"]

    def color_for(c):
        if c == 0:
            return shades[0]
        if c <= 2:
            return shades[1]
        if c <= 5:
            return shades[2]
        if c <= 9:
            return shades[3]
        return shades[4]

    rects = []
    for w_idx in range(53):
        days = weeks[w_idx]["contributionDays"] if w_idx < len(weeks) else []
        for d_idx in range(7):
            count = days[d_idx]["contributionCount"] if d_idx < len(days) else 0
            x = start_x + w_idx * step
            y = start_y + d_idx * step
            rects.append(f'  <rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{color_for(count)}"/>')

    legend = [f'<text x="{start_x + grid_w - 118}" y="174" fill="{muted_c}" font-family="JetBrains Mono, Consolas, monospace" font-size="11">Less</text>']
    for i, col in enumerate(shades):
        legend.append(f'<rect x="{start_x + grid_w - 84 + i * 14}" y="164" width="11" height="11" rx="2.5" fill="{col}"/>')
    legend.append(f'<text x="{start_x + grid_w - 10}" y="174" fill="{muted_c}" font-family="JetBrains Mono, Consolas, monospace" font-size="11">More</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="192" viewBox="0 0 860 192">
  <rect width="860" height="192" rx="12" fill="{bg}" stroke="{border}" stroke-width="1.5"/>
  <text x="{start_x}" y="34" fill="{title_c}" font-family="JetBrains Mono, Consolas, monospace" font-size="13" font-weight="bold">{stats['total_contributions']} contributions in the last year</text>
  <text x="{start_x + grid_w}" y="34" fill="{muted_c}" font-family="JetBrains Mono, Consolas, monospace" font-size="12" text-anchor="end">@{USERNAME}</text>
{chr(10).join(rects)}
  {"".join(legend)}
</svg>"""
    filename = "assets/contrib-heatmap-dark.svg" if mode == "dark" else "assets/contrib-heatmap-light.svg"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(svg)


def build_github_stats_svg(stats):
    top_langs = stats["top_langs"] or [("Python", 40, "#3572A5"), ("TypeScript", 30, "#3178c6"), ("C++", 30, "#f34b7d")]
    total_size = sum(s for _, s, _ in top_langs) or 1

    bar_x, bar_y, bar_w, bar_h = 445, 82, 375, 12
    bar_segs, cur_x = [], bar_x
    for idx, (_, size, color) in enumerate(top_langs):
        w = max(0, bar_x + bar_w - cur_x) if idx == len(top_langs) - 1 else round((size / total_size) * bar_w)
        if w > 0:
            bar_segs.append(f'  <rect x="{cur_x}" y="{bar_y}" width="{w}" height="{bar_h}" fill="{color}"/>')
            cur_x += w

    lang_items = []
    for idx, (name, size, color) in enumerate(top_langs):
        col, row = idx % 2, idx // 2
        lx, ly = 445 + col * 190, 122 + row * 28
        pct = (size / total_size) * 100
        lang_items.append(
            f'  <circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 16}" y="{ly}" fill="#c0caf5" font-family="JetBrains Mono, Consolas, monospace" font-size="12">{escape(name)} <tspan fill="#8b949e">{pct:.1f}%</tspan></text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="220" viewBox="0 0 860 220">
  <defs><clipPath id="lang-bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/></clipPath></defs>
  <rect width="860" height="220" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>
  <text x="32" y="38" fill="#7dcfff" font-family="JetBrains Mono, Consolas, monospace" font-size="14" font-weight="bold">$ gh stats --verbose</text>
  <line x1="32" y1="52" x2="828" y2="52" stroke="#21262d" stroke-width="1"/>

  <g font-family="JetBrains Mono, Consolas, monospace" font-size="13">
    <text x="32" y="84" fill="#8b949e">Commits (1y)</text>
    <text x="380" y="84" fill="#e6edf3" font-weight="bold" text-anchor="end">{stats['commits']}</text>
    <text x="32" y="112" fill="#8b949e">Pull Requests</text>
    <text x="380" y="112" fill="#e6edf3" font-weight="bold" text-anchor="end">{stats['prs']}</text>
    <text x="32" y="140" fill="#8b949e">Issues Opened</text>
    <text x="380" y="140" fill="#e6edf3" font-weight="bold" text-anchor="end">{stats['issues']}</text>
    <text x="32" y="168" fill="#8b949e">Stars Earned</text>
    <text x="380" y="168" fill="#e0af68" font-weight="bold" text-anchor="end">{stats['stars']}</text>
    <text x="32" y="196" fill="#8b949e">Public Repos</text>
    <text x="380" y="196" fill="#7aa2f7" font-weight="bold" text-anchor="end">{stats['public_repos']}</text>
  </g>

  <line x1="414" y1="68" x2="414" y2="200" stroke="#21262d" stroke-width="1"/>
  <text x="445" y="72" fill="#8b949e" font-family="JetBrains Mono, Consolas, monospace" font-size="12">Most Used Languages</text>
  <g clip-path="url(#lang-bar)">
{chr(10).join(bar_segs)}
  </g>
{chr(10).join(lang_items)}
</svg>"""
    with open("assets/github-stats.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def build_keyboard_svg():
    rows = [
        [("C", "#7aa2f7"), ("C++", "#7aa2f7"), ("Python", "#e0af68"), ("JS ES6+", "#e0af68"), ("TS", "#7dcfff"), ("SQL", "#9ece6a"), ("HTML5", "#ff9e64"), ("CSS3", "#7aa2f7")],
        [("React", "#7dcfff"), ("RNative", "#7dcfff"), ("Node.js", "#9ece6a"), ("Express", "#c0caf5"), ("Flask", "#c0caf5"), ("Tailwind", "#7dcfff"), ("REST", "#9ece6a"), ("Docker", "#7aa2f7")],
        [("LLMs", "#bb9af7"), ("LangChain", "#9ece6a"), ("RAG", "#7dcfff"), ("MediaPipe", "#ff9e64"), ("NumPy", "#7aa2f7"), ("Pandas", "#bb9af7"), ("MySQL", "#7aa2f7"), ("MongoDB", "#9ece6a")],
        [("Firebase", "#ff9e64"), ("Supabase", "#9ece6a"), ("Render", "#7dcfff"), ("Netlify", "#7dcfff"), ("Git", "#f7768e"), ("GitHub", "#c0caf5"), ("MATLAB", "#ff9e64"), ("VS Code", "#7aa2f7")],
    ]
    key_w, key_h, gap = 92, 54, 10
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="860" height="312" viewBox="0 0 860 312">',
        '  <rect x="6" y="10" width="848" height="296" rx="18" fill="#07090d"/>',
        '  <rect x="6" y="4" width="848" height="294" rx="16" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>',
    ]
    for r_idx, row in enumerate(rows):
        row_w = len(row) * key_w + (len(row) - 1) * gap
        start_x = (860 - row_w) // 2
        y = 24 + r_idx * (key_h + 15)
        for c_idx, (label, accent) in enumerate(row):
            x = start_x + c_idx * (key_w + gap)
            parts.append(f'  <rect x="{x}" y="{y+6}" width="{key_w}" height="{key_h}" rx="10" fill="#06080c"/>')
            parts.append(f'  <rect x="{x}" y="{y}" width="{key_w}" height="{key_h}" rx="10" fill="#161b22" stroke="#30363d" stroke-width="1.2"/>')
            parts.append(f'  <rect x="{x+5}" y="{y+4}" width="{key_w-10}" height="{key_h-14}" rx="7" fill="#1f2530"/>')
            parts.append(f'  <circle cx="{x+13}" cy="{y+12}" r="2.5" fill="{accent}"/>')
            parts.append(f'  <text x="{x + key_w//2}" y="{y + 33}" fill="#e6edf3" font-family="JetBrains Mono, Consolas, monospace" font-size="12" font-weight="bold" text-anchor="middle">{escape(label)}</text>')
    parts.append("</svg>")
    with open("assets/techstack-3d-dark.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


def build_lc_rating_svg(lc):
    history = lc["history"]
    min_r = min(history) - 40
    max_r = max(history) + 40
    span = max(max_r - min_r, 1)

    gx, gy, gw, gh = 44, 68, 360, 108
    pts = []
    for i, val in enumerate(history):
        px = gx + (i / max(len(history) - 1, 1)) * gw
        py = gy + gh - ((val - min_r) / span) * gh
        pts.append((px, py))

    line_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area_pts = f"{gx},{gy + gh} {line_pts} {gx + gw},{gy + gh}"
    last_x, last_y = pts[-1]

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="440" height="215" viewBox="0 0 440 215">
  <defs>
    <linearGradient id="lcGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#e0af68" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#e0af68" stop-opacity="0.0"/>
    </linearGradient>
  </defs>
  <rect width="440" height="215" rx="10" fill="#0d1117" stroke="#30363d" stroke-width="1.2"/>
  <text x="20" y="30" fill="#e0af68" font-family="JetBrains Mono, Consolas, monospace" font-size="14" font-weight="bold">LeetCode Contest Rating</text>
  <text x="420" y="30" fill="#8b949e" font-family="JetBrains Mono, Consolas, monospace" font-size="11" text-anchor="end">@{LC_USERNAME}</text>
  <text x="20" y="52" fill="#e6edf3" font-family="JetBrains Mono, Consolas, monospace" font-size="18" font-weight="bold">{lc['rating']} <tspan font-size="12" fill="#9ece6a">Top {lc['top_pct']}%</tspan></text>
  <text x="420" y="52" fill="#8b949e" font-family="JetBrains Mono, Consolas, monospace" font-size="11" text-anchor="end">{lc['attended']} Contests</text>

  <line x1="{gx}" y1="{gy}" x2="{gx+gw}" y2="{gy}" stroke="#21262d" stroke-dasharray="3,3"/>
  <line x1="{gx}" y1="{gy+gh//2}" x2="{gx+gw}" y2="{gy+gh//2}" stroke="#21262d" stroke-dasharray="3,3"/>
  <line x1="{gx}" y1="{gy+gh}" x2="{gx+gw}" y2="{gy+gh}" stroke="#30363d"/>

  <text x="{gx-6}" y="{gy+4}" fill="#8b949e" font-family="JetBrains Mono, Consolas, monospace" font-size="9" text-anchor="end">{max_r}</text>
  <text x="{gx-6}" y="{gy+gh+3}" fill="#8b949e" font-family="JetBrains Mono, Consolas, monospace" font-size="9" text-anchor="end">{min_r}</text>

  <polygon points="{area_pts}" fill="url(#lcGrad)"/>
  <polyline points="{line_pts}" fill="none" stroke="#e0af68" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
  <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="4.5" fill="#e0af68" stroke="#0d1117" stroke-width="2"/>
  <text x="220" y="198" fill="#8b949e" font-family="JetBrains Mono, Consolas, monospace" font-size="10" text-anchor="middle">1550+ Problems Solved · Codolio Global #2,300</text>
</svg>"""
    with open("assets/lc-rating.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def build_projects_svg():
    projects = [
        {
            "name": "NexMeet",
            "year": "2025",
            "accent": "#7dcfff",
            "line1": "Full-stack WebRTC P2P video",
            "line2": "conference platform with JWT",
            "line3": "auth &amp; Render deployment.",
            "stack": "MongoDB · Express · React · WebRTC",
            "url": "nexmeet-jkhf.onrender.com",
        },
        {
            "name": "AI Gym Coach",
            "year": "2026",
            "accent": "#bb9af7",
            "line1": "Real-time pose detection via",
            "line2": "MediaPipe &amp; WebRTC with Groq",
            "line3": "LLM + TTS audio feedback.",
            "stack": "Python · MediaPipe · Groq · WebRTC",
            "url": "ai-gym-bro.netlify.app",
        },
        {
            "name": "TZ-SDC Games",
            "year": "2025",
            "accent": "#9ece6a",
            "line1": "Real-time event dashboard for",
            "line2": "Technozion managing live user",
            "line3": "profiles &amp; concurrent states.",
            "stack": "Full-Stack · Real-Time Sync",
            "url": "github.com/rishik-karthik/SDC_GAMES_S2",
        },
    ]
    cards = []
    for i, p in enumerate(projects):
        x = 22 + i * 276
        cards.append(f"""  <rect x="{x}" y="58" width="262" height="176" rx="10" fill="#161b22" stroke="#30363d" stroke-width="1.2"/>
  <rect x="{x}" y="58" width="262" height="4" rx="2" fill="{p['accent']}"/>
  <text x="{x+16}" y="86" fill="#e6edf3" font-family="JetBrains Mono, Consolas, monospace" font-size="14" font-weight="bold">{p['name']}</text>
  <text x="{x+246}" y="86" fill="#8b949e" font-family="JetBrains Mono, Consolas, monospace" font-size="11" text-anchor="end">{p['year']}</text>
  <text x="{x+16}" y="114" fill="#c0caf5" font-family="JetBrains Mono, Consolas, monospace" font-size="11">{p['line1']}</text>
  <text x="{x+16}" y="132" fill="#c0caf5" font-family="JetBrains Mono, Consolas, monospace" font-size="11">{p['line2']}</text>
  <text x="{x+16}" y="150" fill="#c0caf5" font-family="JetBrains Mono, Consolas, monospace" font-size="11">{p['line3']}</text>
  <text x="{x+16}" y="184" fill="{p['accent']}" font-family="JetBrains Mono, Consolas, monospace" font-size="10">{p['stack']}</text>
  <text x="{x+16}" y="216" fill="#8b949e" font-family="JetBrains Mono, Consolas, monospace" font-size="10">{p['url']}</text>""")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="254" viewBox="0 0 860 254">
  <rect width="860" height="254" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>
  <text x="22" y="34" fill="#7dcfff" font-family="JetBrains Mono, Consolas, monospace" font-size="13" font-weight="bold">$ ls -la ./projects/  (3 featured)</text>
{chr(10).join(cards)}
</svg>"""
    with open("assets/projects.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def build_achievements_svg():
    rows = [
        ("[2026]", "#bb9af7", "Flipkart GRID 8.0", "National Semi-Finalist"),
        ("[CP  ]", "#e0af68", "LeetCode &amp; Codolio", "Global Rating 1979 (Top 2.8%) · 1550+ Solved · Codolio Rank #2,300"),
        ("[CP  ]", "#9ece6a", "CodeChef", "3-Star Rated Competitive Programmer"),
        ("[2024]", "#7dcfff", "JEE Mains &amp; Adv.", "Top 1 Percentile among 1.4M candidates · NIT Warangal"),
    ]
    lines = []
    for i, (tag, col, title, desc) in enumerate(rows):
        y = 78 + i * 32
        lines.append(
            f'  <text x="24" y="{y}" font-family="JetBrains Mono, Consolas, monospace" font-size="12.5">'
            f'<tspan fill="{col}" font-weight="bold">{tag}</tspan> '
            f'<tspan fill="#e6edf3" font-weight="bold">{title}</tspan>'
            f'<tspan fill="#8b949e"> — </tspan>'
            f'<tspan fill="#c0caf5">{desc}</tspan></text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="200" viewBox="0 0 860 200">
  <rect width="860" height="200" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>
  <text x="24" y="34" fill="#7dcfff" font-family="JetBrains Mono, Consolas, monospace" font-size="13" font-weight="bold">$ cat achievements.log</text>
  <line x1="24" y1="48" x2="836" y2="48" stroke="#21262d" stroke-width="1"/>
{chr(10).join(lines)}
</svg>"""
    with open("assets/achievements.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def build_timeline_svg():
    items = [
        {
            "period": "Nov 2025 – Present",
            "role": "Web &amp; App Developer",
            "org": "Noblex (Student Startup)",
            "accent": "#7dcfff",
            "b1": "React Native + TS 'For You' feed",
            "b2": "Real-time campus messaging",
            "b3": "Scaled UI for 500+ concurrent users",
        },
        {
            "period": "Sep 2024 – Present",
            "role": "Executive Member",
            "org": "Software Dev Club (SDC), NITW",
            "accent": "#9ece6a",
            "b1": "Built TZ-SDC Games live dashboard",
            "b2": "Real-time state sync architecture",
            "b3": "Full-stack campus engineering team",
        },
        {
            "period": "Jul 2025 – Dec 2025",
            "role": "Additional Secretary",
            "org": "R&amp;D Club, NIT Warangal",
            "accent": "#bb9af7",
            "b1": "Led student R&amp;D club initiatives",
            "b2": "Technical events &amp; showcases",
            "b3": "Cross-disciplinary project mentoring",
        },
    ]
    nodes = []
    for i, it in enumerate(items):
        x = 22 + i * 276
        cx = x + 131
        nodes.append(f"""  <circle cx="{cx}" cy="64" r="6" fill="{it['accent']}" stroke="#0d1117" stroke-width="2"/>
  <text x="{cx}" y="48" fill="{it['accent']}" font-family="JetBrains Mono, Consolas, monospace" font-size="11" font-weight="bold" text-anchor="middle">{it['period']}</text>
  <rect x="{x}" y="82" width="262" height="148" rx="10" fill="#161b22" stroke="#30363d" stroke-width="1.2"/>
  <text x="{x+14}" y="108" fill="#e6edf3" font-family="JetBrains Mono, Consolas, monospace" font-size="13" font-weight="bold">{it['role']}</text>
  <text x="{x+14}" y="128" fill="#8b949e" font-family="JetBrains Mono, Consolas, monospace" font-size="11">{it['org']}</text>
  <text x="{x+14}" y="158" fill="#c0caf5" font-family="JetBrains Mono, Consolas, monospace" font-size="10.5">• {it['b1']}</text>
  <text x="{x+14}" y="180" fill="#c0caf5" font-family="JetBrains Mono, Consolas, monospace" font-size="10.5">• {it['b2']}</text>
  <text x="{x+14}" y="202" fill="#c0caf5" font-family="JetBrains Mono, Consolas, monospace" font-size="10.5">• {it['b3']}</text>""")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="252" viewBox="0 0 860 252">
  <rect width="860" height="252" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>
  <line x1="80" y1="64" x2="780" y2="64" stroke="#30363d" stroke-width="2"/>
{chr(10).join(nodes)}
</svg>"""
    with open("assets/timeline-horizontal.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def build_footer_typing_svg():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="600" height="44" viewBox="0 0 600 44">
  <defs>
    <clipPath id="reveal">
      <rect x="0" y="0" width="0" height="44">
        <animate attributeName="width" values="0;600;600;0" keyTimes="0;0.45;0.85;1" dur="7s" repeatCount="indefinite"/>
      </rect>
    </clipPath>
  </defs>
  <g clip-path="url(#reveal)">
    <text x="300" y="28" fill="#7dcfff" font-family="JetBrains Mono, Consolas, monospace" font-size="14" font-weight="bold" text-anchor="middle">$ echo "Always shipping · Open to SWE &amp; ML internships" _</text>
  </g>
</svg>"""
    with open("assets/footer-typing.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    gh_data = fetch_github_data()
    lc_data = fetch_leetcode_contest()

    build_neofetch_svg(gh_data, "dark")
    build_neofetch_svg(gh_data, "light")
    build_heatmap_svg(gh_data, "dark")
    build_heatmap_svg(gh_data, "light")
    build_github_stats_svg(gh_data)
    build_keyboard_svg()
    build_lc_rating_svg(lc_data)
    build_projects_svg()
    build_achievements_svg()
    build_timeline_svg()
    build_footer_typing_svg()
    print("Generated all profile SVGs in ./assets/")