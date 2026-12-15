"""Render the README animation from the saved Python checker outcomes."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COLORS = {'Inkling UD': '#00776b', 'Inkling APEX': '#298d89', 'Qwen4': '#275db8',
          'Swift Qwen4': '#8457a5', 'Qwen3.8': '#a05223', 'Swift Qwen3.8': '#92516b'}
DEADLINES = (0, 60, 120, 240, 600, float('inf'))


def render():
    with (ROOT / 'python-21.csv').open() as f:
        rows = list(csv.DictReader(f))
    out = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 388">
<title>Correct Python answers by deadline, from 0 seconds to full time</title>
<style>
text{font-family:system-ui,sans-serif;font-weight:650;font-size:17px}
.frame{opacity:0;animation:show 18s steps(1,end) infinite}
@keyframes show{0%{opacity:1}16.666667%,100%{opacity:0}}
@media(prefers-reduced-motion:reduce){.frame{animation:none}.first{opacity:1}}
</style>
<rect width="960" height="388" rx="14" fill="#fafaf7"/>
<g fill="#142d40">
<text x="28" y="46" style="font-size:27px">Correct answers delivered by the deadline</text>
<text x="28" y="78" style="font-size:15px;fill:#51636e">Python · 21 questions with checker feedback</text>
<text x="932" y="78" text-anchor="end" fill="#00776b" style="font-size:15px">Open interactive slider ↗</text>''']
    for i, (name, color) in enumerate(COLORS.items()):
        y = 116 + 46 * i
        out.append(f'<text x="28" y="{y+6}" fill="{color}">{name}</text>'
                   f'<rect x="198" y="{y-10}" width="630" height="20" rx="3" fill="#e6eceb"/>')
    for j, limit in enumerate(DEADLINES):
        label = 'Full time' if limit == float('inf') else f'{limit} s'
        cls = 'frame first' if j == 0 else 'frame'
        out.append(f'<g class="{cls}" style="animation-delay:{3*j-18}s">'
                   f'<text x="932" y="46" text-anchor="end" style="font-size:25px">{label}</text>')
        for i, (name, color) in enumerate(COLORS.items()):
            y = 116 + 46 * i
            count = sum(r['model'] == name and r['passed'] == '1' and float(r['seconds']) <= limit
                        for r in rows)
            out.append(f'<rect x="198" y="{y-10}" width="{30*count}" height="20" rx="3" fill="{color}"/>'
                       f'<text x="932" y="{y+6}" text-anchor="end">{count} / 21</text>')
        out.append('</g>')
    out.append('</g></svg>')
    (ROOT / 'deadline-preview.svg').write_text('\n'.join(out) + '\n')


if __name__ == '__main__':
    render()
