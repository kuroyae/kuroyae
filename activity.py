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
# Visit every cell in order, starting at the most recent week.
route = [(x, y if i%2 == 0 else 6-y)
         for i,x in enumerate(reversed(range(len(weeks)))) for y in range(7)]
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 230" width="800" height="230">
<style>
text{font:15px monospace;fill:#dccfee}
.value{font:bold 28px monospace;fill:#ffafd6}
@keyframes eat{0%,100%{opacity:1}1%,90%{opacity:0}}
@media(prefers-reduced-motion:reduce){.food{animation:none!important}.snake{display:none}}
</style>
<rect width="800" height="230" rx="18" fill="#17152b"/>''']
for x,n,label in [(30,sum(counts.values()),"Contributions"),(325,days,"Active days"),(600,peak,"Best day")]:
    svg.append(f'<text class="value" x="{x}" y="42">{n}</text><text x="{x}" y="66">{label}</text>')
points = []
for i,cell in enumerate(route):
    col,row = cell
    x,y = 400 + (col-(len(weeks)-1)/2)*14, 92+row*14
    points.append(f'{x:g},{y}')
    rect = f'<rect x="{x-5:g}" y="{y-5}" width="10" height="10" rx="2"'
    svg.append(rect+' fill="#322c4b"/>')
    n = counts.get(cell,0)
    if n:
        color = ['#8765c4','#b786ef','#ef87be','#ffcad6'][min(3,n.bit_length()-1)]
        svg.append(rect+f' fill="{color}" class="food" style="animation:eat 30s {i*24/len(route):.3f}s infinite"/>')
# Equal-length steps keep the tail in sync even at turns.
path = 'M'+' L'.join(points)
svg.append(f'<defs><path id="route" d="{path}"/></defs><g class="snake">')
for i,color in enumerate(['#fff4d1','#ffc0db','#ff94bd','#ec71ad','#b476df','#9165c9','#7558b2']):
    svg.append(f'''<rect x="-5" y="-5" width="10" height="10" rx="3" fill="{color}" opacity="0">
<animateMotion begin="{i*24/len(route):.3f}s" dur="30s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="0;0.8;1"><mpath href="#route"/></animateMotion>
<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.80;0.81;1" begin="{i*24/len(route):.3f}s" dur="30s" repeatCount="indefinite"/></rect>''')
svg.append('</g><text x="30" y="212">PAST YEAR</text><text x="770" y="212" text-anchor="end">kuroyae / github</text></svg>')
result = '\n'.join(svg)
ET.fromstring(result)
Path('assets/activity.svg').write_text(result+'\n')
