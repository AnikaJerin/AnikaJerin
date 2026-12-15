"""Generate the dashboard data and README card from GitHub profile activity."""

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
LOGIN = "AnikaJerin"
PERIODS = (30, 90, 365)


def collect(now):
    end = now.date()
    cutoff = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    ranges = []
    fields = []
    for period in PERIODS:
        start = end - timedelta(days=period - 1)
        ranges.append(start)
        calendar = "contributionCalendar { weeks { contributionDays { date contributionCount } } }" if period == 365 else ""
        fields.append(f'p{period}: contributionsCollection(from:"{start}T00:00:00Z", to:"{cutoff}") {{ totalCommitContributions {calendar} }}')
    searches = [
        f'p{period}: search(type: ISSUE, query:"is:pr is:merged is:public author:{LOGIN} -user:{LOGIN} merged:{start}..{end}") {{ issueCount }}'
        for period, start in zip(PERIODS, ranges)
    ]
    query = f'{{ user(login:"{LOGIN}") {{ {" ".join(fields)} }} {" ".join(searches)} }}'
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={
            "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
            "Content-Type": "application/json",
            "User-Agent": "anika-profile-activity",
        },
    )
    with urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError(result.get("errors") or "GitHub did not return the profile")

    result = result["data"]
    user = result["user"]
    weeks = user["p365"]["contributionCalendar"]["weeks"]
    days = {
        day["date"]: day["contributionCount"]
        for week in weeks
        for day in week["contributionDays"]
        if ranges[-1].isoformat() <= day["date"] <= end.isoformat()
    }
    if len(days) != 365:
        raise RuntimeError("GitHub returned an incomplete contribution calendar")
    return {
        "updated": now.isoformat(),
        "days": dict(sorted(days.items())),
        "commits": {str(p): user[f"p{p}"]["totalCommitContributions"] for p in PERIODS},
        "merged": {str(p): result[f"p{p}"]["issueCount"] for p in PERIODS},
    }


def make_card(data):
    metrics = (
        ("Contributions · 365 days", sum(data["days"].values()) if data else "—"),
        ("Commit contributions · 90 days", data["commits"]["90"] if data else "—"),
        ("External PRs merged · 90 days", data["merged"]["90"] if data else "—"),
    )
    updated = f'Data through {data["updated"][:10]} UTC' if data else "Awaiting first GitHub sync"
    labels = "".join(
        f'<text x="{x}" y="102" class="value">{value:,}</text><text x="{x}" y="123" class="muted">{label}</text>'
        if isinstance(value, int)
        else f'<text x="{x}" y="102" class="value">{value}</text><text x="{x}" y="123" class="muted">{label}</text>'
        for x, (label, value) in zip((22, 205, 400), metrics)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="630" height="175" viewBox="0 0 630 175" role="img">
  <title>GitHub activity</title>
  <desc>{", ".join(f"{label}: {value}" for label, value in metrics)}. {updated}.</desc>
  <style>
    text {{ font-family: system-ui, sans-serif; fill: #f4efff; }}
    .muted {{ fill: #c0b5d7; font-size: 13px; }}
    .value {{ font-size: 29px; font-weight: 700; }}
  </style>
  <rect x=".5" y=".5" width="629" height="174" rx="17" fill="#171425" stroke="#4f4168"/>
  <text x="22" y="36" font-size="22" font-weight="700">GitHub activity</text>
  <text x="22" y="57" class="muted">{updated}</text>
  {labels}
  <path d="M22 137H608" stroke="#4f4168"/>
  <text x="22" y="158" font-size="13" fill="#c9b2ff">Explore activity →</text>
</svg>
'''


if __name__ == "__main__":
    data = None
    if os.getenv("OFFLINE_PREVIEW") != "1":
        data = collect(datetime.now(timezone.utc).replace(microsecond=0))
        (ROOT / "docs/activity.json").write_text(json.dumps(data) + "\n", encoding="utf-8")
    (ROOT / "assets/github-activity.svg").write_text(make_card(data), encoding="utf-8")
