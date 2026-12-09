### 2. Updated `scripts/generate_svgs.py`


import json
import os
import urllib.request

USERNAME = os.getenv("GITHUB_USERNAME", "rishik-karthik")
TOKEN = os.getenv("GITHUB_TOKEN", "")


def fetch_github_stats():
    headers = {"User-Agent": "profile-readme-bot"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    req = urllib.request.Request(
        f"https://api.github.com/users/{USERNAME}", headers=headers
    )
    with urllib.request.urlopen(req) as resp:
        user = json.loads(resp.read().decode())

    repos_req = urllib.request.Request(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner",
        headers=headers,
    )
    with urllib.request.urlopen(repos_req) as resp:
        repos = json.loads(resp.read().decode())

    stars = sum(r.get("stargazers_count", 0) for r in repos)
    return {
        "public_repos": user.get("public_repos", 0),
        "followers": user.get("followers", 0),
        "stars": stars,
    }


def build_neofetch_svg(stats):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="285" viewBox="0 0 860 285">
  <rect width="860" height="285" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>
  <circle cx="24" cy="20" r="6" fill="#ff5f56"/>
  <circle cx="44" cy="20" r="6" fill="#ffbd2e"/>
  <circle cx="64" cy="20" r="6" fill="#27c93f"/>
  <text x="430" y="24" fill="#8b949e" font-family="JetBrains Mono, monospace" font-size="12" text-anchor="middle">rishik@nitw: ~ — neofetch --full</text>
  <line x1="0" y1="36" x2="860" y2="36" stroke="#21262d" stroke-width="1"/>

  <g font-family="JetBrains Mono, monospace" font-size="13" fill="#7aa2f7" font-weight="bold">
    <text x="32" y="74">       .---.       </text>
    <text x="32" y="92">      /     \\      </text>
    <text x="32" y="110">     |  P R K |    </text>
    <text x="32" y="128">      \\     /      </text>
    <text x="32" y="146">     .-'---'-.     </text>
    <text x="32" y="164">    /  NIT-W  \\    </text>
    <text x="32" y="182">   '-----------'   </text>
    <text x="32" y="214" fill="#bb9af7">  [EEE + CSE Minor]</text>
  </g>

  <g font-family="JetBrains Mono, monospace" font-size="13">
    <text x="235" y="64" fill="#7dcfff" font-weight="bold">Pippari Rishik Karthik (rishik-karthik@github)</text>
    <text x="235" y="80" fill="#30363d">------------------------------------------------------------</text>
    <text x="235" y="100"><tspan fill="#7aa2f7" font-weight="bold">Education:</tspan><tspan fill="#c0caf5"> NIT Warangal · B.Tech EEE (9.19) + CSE Minor (8.5)</tspan></text>
    <text x="235" y="120"><tspan fill="#7aa2f7" font-weight="bold">Languages:</tspan><tspan fill="#c0caf5"> C, C++, Python, JavaScript (ES6+), TypeScript, SQL</tspan></text>
    <text x="235" y="140"><tspan fill="#7aa2f7" font-weight="bold">Web &amp; App:</tspan><tspan fill="#c0caf5"> React.js, React Native, Node.js, Express, Flask, Docker</tspan></text>
    <text x="235" y="160"><tspan fill="#7aa2f7" font-weight="bold">AI &amp; ML:  </tspan><tspan fill="#c0caf5"> Computer Vision, LLMs, LangChain, RAG, MediaPipe</tspan></text>
    <text x="235" y="180"><tspan fill="#7aa2f7" font-weight="bold">CP Rank:  </tspan><tspan fill="#c0caf5"> LeetCode 1979 (Top 2.8% · 1550+ Solved) · Codolio #2300</tspan></text>
    <text x="235" y="200"><tspan fill="#7aa2f7" font-weight="bold">Honors:   </tspan><tspan fill="#c0caf5"> Flipkart GRID 8.0 National Semi-Finalist · JEE Top 1%</tspan></text>
    <text x="235" y="220"><tspan fill="#7aa2f7" font-weight="bold">GitHub:   </tspan><tspan fill="#c0caf5"> {stats['public_repos']} Public Repos · {stats['stars']} Stars · {stats['followers']} Followers</tspan></text>

    <rect x="235" y="240" width="24" height="14" rx="3" fill="#f7768e"/>
    <rect x="265" y="240" width="24" height="14" rx="3" fill="#ff9e64"/>
    <rect x="295" y="240" width="24" height="14" rx="3" fill="#e0af68"/>
    <rect x="325" y="240" width="24" height="14" rx="3" fill="#9ece6a"/>
    <rect x="355" y="240" width="24" height="14" rx="3" fill="#7dcfff"/>
    <rect x="385" y="240" width="24" height="14" rx="3" fill="#7aa2f7"/>
    <rect x="415" y="240" width="24" height="14" rx="3" fill="#bb9af7"/>
  </g>
</svg>"""
    with open("assets/neofetch.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def build_keyboard_svg():
    rows = [
        [("C", "#7aa2f7"), ("C++", "#7aa2f7"), ("Python", "#e0af68"), ("JS ES6+", "#e0af68"), ("TS", "#7dcfff"), ("SQL", "#9ece6a"), ("HTML5", "#ff9e64"), ("CSS3", "#7aa2f7")],
        [("React", "#7dcfff"), ("RNative", "#7dcfff"), ("Node.js", "#9ece6a"), ("Express", "#c0caf5"), ("Flask", "#c0caf5"), ("Tailwind", "#7dcfff"), ("REST", "#9ece6a"), ("Docker", "#7aa2f7")],
        [("LLMs", "#bb9af7"), ("LangChain", "#9ece6a"), ("RAG", "#7dcfff"), ("MediaPipe", "#ff9e64"), ("NumPy", "#7aa2f7"), ("Pandas", "#bb9af7"), ("MySQL", "#7aa2f7"), ("MongoDB", "#9ece6a")],
        [("Firebase", "#ff9e64"), ("Supabase", "#9ece6a"), ("Render", "#7dcfff"), ("Netlify", "#7dcfff"), ("Git", "#f7768e"), ("GitHub", "#c0caf5"), ("Linux", "#e0af68"), ("MATLAB", "#ff9e64")],
    ]
    key_w, key_h, gap = 92, 52, 10
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="860" height="294" viewBox="0 0 860 294">',
        '  <rect width="860" height="294" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>',
    ]
    for r_idx, row in enumerate(rows):
        row_width = len(row) * key_w + (len(row) - 1) * gap
        start_x = (860 - row_width) // 2
        y = 22 + r_idx * (key_h + 14)
        for c_idx, (label, accent) in enumerate(row):
            x = start_x + c_idx * (key_w + gap)
            parts.append(f'  <rect x="{x}" y="{y+5}" width="{key_w}" height="{key_h}" rx="9" fill="#090c10"/>')
            parts.append(f'  <rect x="{x}" y="{y}" width="{key_w}" height="{key_h}" rx="9" fill="#161b22" stroke="#30363d" stroke-width="1.2"/>')
            parts.append(f'  <rect x="{x+5}" y="{y+5}" width="{key_w-10}" height="{key_h-13}" rx="6" fill="#1f242d"/>')
            parts.append(f'  <circle cx="{x+13}" cy="{y+13}" r="2.5" fill="{accent}"/>')
            parts.append(f'  <text x="{x + key_w//2}" y="{y + 33}" fill="#e6edf3" font-family="JetBrains Mono, monospace" font-size="12" font-weight="bold" text-anchor="middle">{label}</text>')
    parts.append("</svg>")
    with open("assets/keyboard.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    build_neofetch_svg(fetch_github_stats())
    build_keyboard_svg()