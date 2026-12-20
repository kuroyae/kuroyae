"""Render public profile activity with the GitHub CLI and Python stdlib."""
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

query = """query { user(login:"kuroyae") {
  contributionsCollection { contributionCalendar {
    totalContributions weeks { contributionDays { weekday contributionCount } }
  } }
} }"""
data = json.loads(subprocess.check_output(["gh","api","graphql","-f","query="+query]))
calendar = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
counts = {(x, d["weekday"]): d["contributionCount"]
          for x,w in enumerate(weeks) for d in w["contributionDays"]}
assert sum(counts.values()) == calendar["totalContributions"] and len(weeks) >= 52
days = sum(n > 0 for n in counts.values())
peak = max(counts.values())
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 86" width="800" height="86">
<style>
text.stat{font:15px monospace;fill:#dccfee}
.value{font:bold 28px monospace;fill:#ffafd6}
</style>
<rect width="800" height="86" rx="18" fill="#17152b"/>''']
for x,n,label in [(30,sum(counts.values()),"Contributions"),(325,days,"Active days"),(600,peak,"Best day")]:
    svg.append(f'<text class="value" x="{x}" y="42">{n}</text><text class="stat" x="{x}" y="66">{label}</text>')
svg.append("</svg>")
result = "\n".join(svg)
ET.fromstring(result)
Path("assets/totals.svg").write_text(result+"\n")
