
import os
import json
import math
import urllib.request
from datetime import datetime, timedelta, timezone

USERNAME = "lakshyasainiprimary-netizen"
TOKEN = os.environ["GITHUB_TOKEN"]

today = datetime.now(timezone.utc).date()
start = today - timedelta(days=365)

query = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
          }
        }
      }
    }
  }
}
"""

payload = {
    "query": query,
    "variables": {
        "login": USERNAME,
        "from": start.isoformat() + "T00:00:00Z",
        "to": (today + timedelta(days=1)).isoformat() + "T00:00:00Z"
    }
}

request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps(payload).encode(),
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }
)

with urllib.request.urlopen(request) as response:
    result = json.loads(response.read())

if result.get("errors"):
    raise RuntimeError(result["errors"])

calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = [
    sum(day["contributionCount"] for day in week["contributionDays"])
    for week in calendar["weeks"]
]

total = calendar["totalContributions"]

WIDTH = 960
HEIGHT = 300
LEFT = 36
RIGHT = 924
BASELINE = 218
STEP = (RIGHT - LEFT) / len(weeks)

path = []

for i, count in enumerate(weeks):
    x0 = LEFT + i * STEP
    mid = x0 + STEP / 2
    x1 = x0 + STEP

    if count == 0:
        path.append(f"M {x0:.2f} {BASELINE} L {x1:.2f} {BASELINE}")
    else:
        height = min(145, 22 + 24 * math.log1p(count))
        peak = BASELINE - height

        path.append(
            f"M {x0:.2f} {BASELINE} "
            f"L {mid - 2:.2f} {BASELINE} "
            f"L {mid - 0.5:.2f} {peak:.2f} "
            f"L {mid + 1:.2f} {BASELINE + 13} "
            f"L {mid + 2.5:.2f} {BASELINE} "
            f"L {x1:.2f} {BASELINE}"
        )

heartbeat = " ".join(path)

grid = ""
for y in [58, 98, 138, 178, 218, 258]:
    grid += (
        f'<line x1="30" y1="{y}" x2="930" y2="{y}" '
        'stroke="#17334D" stroke-width="1"/>'
    )

for i in range(13):
    x = LEFT + i * (RIGHT - LEFT) / 12
    grid += (
        f'<line x1="{x:.2f}" y1="35" x2="{x:.2f}" y2="265" '
        'stroke="#17334D" stroke-width="1"/>'
    )

svg = f"""<svg xmlns="http://www.w3.org/2000/svg"
width="960" height="300" viewBox="0 0 960 300">

<defs>
  <linearGradient id="line" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#0077AA"/>
    <stop offset="50%" stop-color="#00D9FF"/>
    <stop offset="100%" stop-color="#75F0FF"/>
  </linearGradient>

  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="3" result="blur"/>
    <feMerge>
      <feMergeNode in="blur"/>
      <feMergeNode in="SourceGraphic"/>
    </feMerge>
  </filter>

  <clipPath id="chart">
    <rect x="30" y="35" width="900" height="230"/>
  </clipPath>
</defs>

<rect width="960" height="300" rx="18" fill="#0B1020"/>

<text x="36" y="27" fill="#00D9FF"
font-family="monospace" font-size="15" font-weight="bold">
GITHUB CONTRIBUTION MONITOR
</text>

<text x="924" y="27" text-anchor="end"
fill="#7D9BB5" font-family="monospace" font-size="12">
{total} CONTRIBUTIONS / YEAR
</text>

{grid}

<g clip-path="url(#chart)">
  <path d="{heartbeat}"
    fill="none"
    stroke="url(#line)"
    stroke-width="2.5"
    stroke-linecap="round"
    stroke-linejoin="round"
    filter="url(#glow)"/>

  <g filter="url(#glow)">
    <line x1="{LEFT}" y1="38" x2="{LEFT}" y2="260"
      stroke="#00D9FF" stroke-width="2" opacity="0.9">
      <animateTransform
        attributeName="transform"
        type="translate"
        values="0 0; {RIGHT-LEFT} 0; 0 0"
        dur="8s"
        repeatCount="indefinite"/>
    </line>
  </g>
</g>

<text x="36" y="283" fill="#7D9BB5"
font-family="monospace" font-size="11">
365-DAY ACTIVITY
</text>

<text x="924" y="283" text-anchor="end"
fill="#00D9FF" font-family="monospace" font-size="11">
LIVE-STYLE ACTIVITY
</text>

</svg>
"""

with open("contribution-pulse.svg", "w", encoding="utf-8") as file:
    file.write(svg)

print("Contribution pulse graph generated successfully!")
