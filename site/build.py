"""Build the offline reader and its GitHub preview. No network, no JavaScript dependencies."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
study = root / 'studies'
report = json.loads((study/'01-review/results.json').read_text())
probe = json.loads((study/'02-behavior/expected.json').read_text())
page = (root/'site/reader.html').read_text().replace('/*DATA*/null', json.dumps(report)).replace('/*PROBE*/null', json.dumps(probe))
triage = json.loads((study/'03-triage/results.json').read_text())
page = page.replace('/*TRIAGE*/null', json.dumps(triage))
(root/'index.html').write_text(page)
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 335" width="960" height="335">
<rect width="960" height="335" fill="#122c32"/>
<g font-family="Arial,sans-serif" fill="#f9f6ed">
<text x="38" y="42" font-size="14" letter-spacing="2" fill="#a3c5c0">AGENTIC ENGINEERING   /   FIELD STUDY 01</text>
<text x="38" y="91" font-weight="bold" font-size="31">Who merged the PR after requesting changes?</text>
<text x="38" y="124" font-size="18" fill="#c6deda">Share merged by the last requester among PRs without a later User approval</text>''']
for i,(key,label) in enumerate([('all','All agents'),('exclude_copilot','Excl. Copilot')]):
    stats = report['checks'][key]
    n,k = stats['n'],stats['matches']
    y = 173 + 55*i
    svg.append(f'''<text x="38" y="{y}" font-size="18">{label}</text>
    <rect x="190" y="{y-18}" width="485" height="22" fill="#355056"/>
    <rect x="190" y="{y-18}" width="{485*k/n:.1f}" height="22" fill="#a8edb0"/>
    <text x="698" y="{y}" font-size="21" font-weight="bold">{k/n:.2%}</text>
    <text x="800" y="{y}" font-size="16" fill="#c6deda">{k:,} / {n:,}</text>''')
svg.append(f'''<path d="M38 260H922" stroke="#506369"/>
<text x="38" y="301" font-size="17" fill="#ffe0a0">Only {report['overlap']['repos']} repositories contribute PRs to both Copilot and non-Copilot groups.</text></g></svg>''')
(root/'site/figure.svg').write_text(''.join(svg))
