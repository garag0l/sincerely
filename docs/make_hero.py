#!/usr/bin/env python3
"""docs/hero.svg: the Sincerely mark. A cream envelope, a wax seal with an S, a nib. Floats gently."""
from pathlib import Path

SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 220" width="720" height="220" role="img" aria-label="Sincerely: a sealed envelope">
<defs>
  <radialGradient id="wax" cx="38%" cy="35%" r="65%"><stop offset="0" stop-color="#d0493d"/><stop offset=".55" stop-color="#a3271f"/><stop offset="1" stop-color="#6e1711"/></radialGradient>
  <linearGradient id="paper" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbf6ec"/><stop offset="1" stop-color="#efe6d3"/></linearGradient>
  <filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#1d2430" flood-opacity=".18"/></filter>
</defs>
<rect width="720" height="220" rx="16" fill="#1d2430"/>
<g filter="url(#sh)">
  <animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="5s" repeatCount="indefinite"/>
  <rect x="60" y="52" width="240" height="150" rx="8" fill="url(#paper)" stroke="#d9d0bf"/>
  <path d="M60 60 L180 140 L300 60" fill="none" stroke="#d9d0bf" stroke-width="2"/>
  <path d="M60 202 L160 126 M300 202 L200 126" stroke="#d9d0bf" stroke-width="2"/>
  <circle cx="180" cy="134" r="26" fill="url(#wax)"/>
  <circle cx="180" cy="134" r="18" fill="none" stroke="#f3d7c9" stroke-opacity=".35"/>
  <text x="180" y="142" text-anchor="middle" font-family="Iowan Old Style,Palatino,Georgia,serif" font-size="24" font-weight="700" fill="#f6f1e7">S</text>
</g>
<text x="352" y="108" font-family="Iowan Old Style,Palatino,Georgia,serif" font-size="46" font-weight="600" fill="#f6f1e7">Sincerely</text>
<text x="354" y="144" font-family="Iowan Old Style,Palatino,Georgia,serif" font-size="19" fill="#aaa397">Does it sound like you wrote it?</text>
<text x="354" y="178" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="13" fill="#7bc47f">score 100/100  sounds like a person</text>
</svg>
'''
Path(__file__).resolve().parent.joinpath("hero.svg").write_text(SVG, encoding="utf-8")
print("wrote docs/hero.svg")
