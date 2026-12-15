"""Generate the README card from GitHub profile activity."""

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
LOGIN = "AnikaJerin"
def collect(now):
    end = now.date()
    cutoff = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    start_90 = end - timedelta(days=89)
    start_365 = end - timedelta(days=364)
    query = f'''{{
      user(login: "{LOGIN}") {{
        p90: contributionsCollection(from: "{start_90}T00:00:00Z", to: "{cutoff}") {{
          totalCommitContributions
        }}
        p365: contributionsCollection(from: "{start_365}T00:00:00Z", to: "{cutoff}") {{
          contributionCalendar {{ weeks {{ contributionDays {{ date contributionCount }} }} }}
        }}
      }}
    }}'''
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
        if start_365.isoformat() <= day["date"] <= end.isoformat()
    }
    if len(days) != 365:
        raise RuntimeError("GitHub returned an incomplete contribution calendar")
    return {
        "updated": now.isoformat(),
        "days": dict(sorted(days.items())),
        "commits": user["p90"]["totalCommitContributions"],
        "active_days": sum(count > 0 for day, count in days.items() if day >= start_90.isoformat()),
    }


def make_card(data):
    metrics = (
        ("Contributions", "365 days", sum(data["days"].values()) if data else "—"),
        ("Commit contributions", "90 days", data["commits"] if data else "—"),
        ("Active days", "90 days", data["active_days"] if data else "—"),
    )
    updated = f'Data through {data["updated"][:10]} UTC' if data else "Awaiting first GitHub sync"
    labels = "".join(
        f'<text x="{x}" y="102" class="value">{format(value, ",") if isinstance(value, int) else value}</text>'
        f'<text x="{x}" y="124" class="label">{label}</text>'
        f'<text x="{x}" y="144" class="muted">Last {period}</text>'
        for x, (label, period, value) in zip((22, 218, 414), metrics)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="630" height="165" viewBox="0 0 630 165" role="img">
  <title>GitHub activity</title>
  <desc>{", ".join(f"{label} in the last {period}: {value}" for label, period, value in metrics)}. {updated}.</desc>
  <style>
    text {{ font-family: system-ui, sans-serif; fill: #f4efff; }}
    .muted {{ fill: #c0b5d7; font-size: 13px; }}
    .label {{ font-size: 15px; }}
    .value {{ font-size: 29px; font-weight: 700; }}
  </style>
  <rect x=".5" y=".5" width="629" height="164" rx="17" fill="#171425" stroke="#4f4168"/>
  <text x="22" y="36" font-size="22" font-weight="700">GitHub activity</text>
  <text x="22" y="57" class="muted">{updated}</text>
  {labels}
</svg>
'''


if __name__ == "__main__":
    data = None
    if os.getenv("OFFLINE_PREVIEW") != "1":
        data = collect(datetime.now(timezone.utc).replace(microsecond=0))
    (ROOT / "assets/github-activity.svg").write_text(make_card(data), encoding="utf-8")
