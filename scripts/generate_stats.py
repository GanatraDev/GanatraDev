import json
import os
import urllib.request

USER = os.environ.get("GH_USER", "GanatraDev")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


user = get(f"https://api.github.com/users/{USER}")
repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
own = [r for r in repos if not r["fork"]]

stars = sum(r["stargazers_count"] for r in own)
langs = {}
for r in own:
    if r["language"]:
        langs[r["language"]] = langs.get(r["language"], 0) + 1
top = ", ".join(k for k, _ in sorted(langs.items(), key=lambda kv: -kv[1])[:3]) or "-"

rows = [
    ("Public repos", user["public_repos"]),
    ("Stars earned", stars),
    ("Followers", user["followers"]),
    ("Top languages", top),
]

lines = "".join(
    f'<text x="25" y="{70 + i * 28}" class="k">{k}</text>'
    f'<text x="200" y="{70 + i * 28}" class="v">{v}</text>'
    for i, (k, v) in enumerate(rows)
)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="420" height="190" viewBox="0 0 420 190">
<style>
.t{{font:600 18px 'Segoe UI',Ubuntu,sans-serif;fill:#0969da}}
.k{{font:14px 'Segoe UI',Ubuntu,sans-serif;fill:#57606a}}
.v{{font:600 14px 'Segoe UI',Ubuntu,sans-serif;fill:#24292f}}
</style>
<rect x="0.5" y="0.5" width="419" height="189" rx="6" fill="#ffffff" stroke="#d0d7de"/>
<text x="25" y="35" class="t">{USER}'s GitHub Stats</text>
{lines}
</svg>
"""

os.makedirs("assets", exist_ok=True)
with open("assets/stats.svg", "w") as f:
    f.write(svg)
