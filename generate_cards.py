#!/usr/bin/env python3
"""Generate self-hosted GitHub repo cards (SVG) for the profile README.

Reads the repo list from CARD_REPOS below, fetches metadata from the GitHub API
using GH_TOKEN, and writes one SVG per repo into ./cards/. The SVGs adapt to
GitHub's light/dark theme via prefers-color-scheme, so one file works for both.

Usage in README:
    [![owner/repo](./cards/owner__repo.svg)](https://github.com/owner/repo)
"""
from __future__ import annotations

import os
import sys
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

import requests

CARD_REPOS = [
    "rtre84/guitar_transcription_service_ml",
    "rtre84/Spark-Twitter-Sentiment",
    "rtre84/epat-flow-wolf-swarm-options",
    "rtre84/loopbench",
    "rtre84/gatsby-servingniches",
    "rtre84/store.gatsbyjs.org",
    "rtre84/netlify-stackbit-multi-site-example",
    "rtre84/reef-lambda-payments",
    "cbonoz/vocalcoin",
    "rtre84/crypto-soccer",
    "rtre84/angular4-truffle-crypto-dapp",
]

OUT_DIR = Path("cards")
WIDTH, HEIGHT = 400, 120

# Colors from github-linguist for the languages likely to show up; fallback grey.
LANG_COLORS = {
    "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Python": "#3572A5",
    "Jupyter Notebook": "#DA5B0B", "Scala": "#c22d40", "Java": "#b07219",
    "Elixir": "#6e4a7e", "Erlang": "#B83998", "Solidity": "#AA6746",
    "HTML": "#e34c26", "CSS": "#563d7c", "Shell": "#89e051", "Go": "#00ADD8",
    "Rust": "#dea584", "Vue": "#41b883", "SCSS": "#c6538c",
}

STAR = ("M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 "
        "1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 "
        "1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 "
        ".416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z")
FORK = ("M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 "
        "2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 "
        "0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 "
        "0ZM5 3.25a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 "
        "0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z")
REPO = ("M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 "
        "1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 "
        "1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 "
        "2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 "
        ".25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 "
        "15.7a.25.25 0 0 1-.4-.2Z")


def fmt_count(n: int) -> str:
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def fetch_repo(full_name: str, token: str | None) -> dict:
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = requests.get(f"https://api.github.com/repos/{full_name}", headers=headers, timeout=20)
    r.raise_for_status()
    return r.json()


def render_card(repo: dict, show_owner: bool) -> str:
    name = repo["full_name"] if show_owner else repo["name"]
    desc = repo.get("description") or "No description provided."
    lines = textwrap.wrap(desc, width=58)[:2]
    if len(textwrap.wrap(desc, width=58)) > 2:
        lines[1] = lines[1][:55].rstrip() + "…"
    lang = repo.get("language")
    stars, forks = repo.get("stargazers_count", 0), repo.get("forks_count", 0)

    desc_svg = "".join(
        f'<text class="desc" x="20" y="{62 + i * 18}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )

    x = 20
    footer = []
    if lang:
        color = LANG_COLORS.get(lang, "#8b949e")
        footer.append(f'<circle cx="{x + 6}" cy="101" r="6" fill="{color}"/>'
                      f'<text class="meta" x="{x + 17}" y="105">{escape(lang)}</text>')
        x += 17 + int(len(lang) * 7.2) + 18
    for path, count in ((STAR, stars), (FORK, forks)):
        footer.append(f'<g transform="translate({x},93)"><path class="icon" d="{path}"/></g>'
                      f'<text class="meta" x="{x + 21}" y="105">{fmt_count(count)}</text>')
        x += 21 + len(fmt_count(count)) * 8 + 18

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{escape(repo['full_name'])}">
<title>{escape(repo['full_name'])}</title>
<style>
  .bg {{ fill: #ffffff; stroke: #d0d7de; }}
  .title {{ font: 600 15px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #0969da; }}
  .desc {{ font: 400 13px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #57606a; }}
  .meta {{ font: 400 12px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #57606a; }}
  .icon {{ fill: #57606a; }}
  @media (prefers-color-scheme: dark) {{
    .bg {{ fill: #0d1117; stroke: #30363d; }}
    .title {{ fill: #58a6ff; }}
    .desc, .meta {{ fill: #8b949e; }}
    .icon {{ fill: #8b949e; }}
  }}
</style>
<rect class="bg" x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="6"/>
<g transform="translate(20,20)"><path class="icon" d="{REPO}"/></g>
<text class="title" x="44" y="33">{escape(name)}</text>
{desc_svg}
{''.join(footer)}
</svg>
"""


def card_path(full_name: str) -> Path:
    return OUT_DIR / f"{full_name.replace('/', '__')}.svg"


def main() -> int:
    token = os.environ.get("GH_TOKEN")
    me = os.environ.get("GITHUB_USERNAME", "rtre84").lower()
    OUT_DIR.mkdir(exist_ok=True)
    failures = 0
    for full_name in CARD_REPOS:
        try:
            repo = fetch_repo(full_name, token)
        except requests.RequestException as e:
            # Keep the previously committed card rather than breaking the README.
            print(f"warn: {full_name}: {e}", file=sys.stderr)
            failures += 1
            continue
        show_owner = repo["owner"]["login"].lower() != me
        card_path(full_name).write_text(render_card(repo, show_owner), encoding="utf-8")
        print(f"wrote {card_path(full_name)}")
    return 1 if failures == len(CARD_REPOS) else 0


if __name__ == "__main__":
    sys.exit(main())
