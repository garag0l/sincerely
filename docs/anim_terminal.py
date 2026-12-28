#!/usr/bin/env python3
"""Reusable animated-terminal SVG generator for repo READMEs (span-aware).

On GitHub the command types out, the output streams in, and a cursor blinks, in a
gentle loop. The base (un-animated) state is the FINISHED frame, so any renderer
that ignores SMIL shows the complete terminal, never a blank box.

Standard library only. Each line is a list of (text, colour) spans, so a line can
mix colours (e.g. a YAML key and its value). Import build_svg() from make_demo.py.

    rows = [
        ([("$ mytool input", None)], True),     # prompt line (bold)
        ([("OK", "#56d364"), (" all good", None)], False),
    ]
"""
from xml.sax.saxutils import escape

FG, MUTED, BG, BAR = "#e6edf3", "#8b949e", "#0d1117", "#161b22"
CHAR_W, LINE_H, PAD, FONT, TOP = 8.1, 20, 18, 13.5, 44
CYCLE = 9.0


def _line_len(spans):
    return sum(len(t) for t, _ in spans)


def build_svg(rows, aria, cycle=CYCLE):
    """rows: list of (spans, is_prompt); spans: list of (text, colour_or_None)."""
    width = int(PAD * 2 + CHAR_W * max(_line_len(s) for s, _ in rows))
    prompt = rows[0] if rows and rows[0][1] else None
    body_rows = rows[1:] if prompt else rows
    height = TOP + LINE_H * len(rows) + PAD
    cmd_len = _line_len(prompt[0]) if prompt else 0
    cmd_w = int(CHAR_W * cmd_len) + 6
    body_top = TOP + (LINE_H if prompt else 0)
    body_h = LINE_H * len(body_rows) + PAD

    type_end = 1.6 / cycle
    stream_end = 4.6 / cycle
    hold_end = 8.4 / cycle

    def spans_to_text(spans, x, y, bold=False):
        parts = []
        cx = x
        for text, col in spans:
            if text == "":
                continue
            fill = col or FG
            weight = ' font-weight="bold"' if bold else ''
            parts.append(f'<text x="{cx:.1f}" y="{y}" fill="{fill}"{weight}>{escape(text)}</text>')
            cx += len(text) * CHAR_W
        return parts

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'role="img" aria-label="{escape(aria)}">',
        '<defs>',
        f'<clipPath id="cmd"><rect x="0" y="0" width="{cmd_w}" height="{TOP + LINE_H}">'
        f'<animate attributeName="width" values="0;{cmd_w};{cmd_w};{cmd_w};0" '
        f'keyTimes="0;{type_end:.3f};{hold_end:.3f};0.995;1" dur="{cycle}s" repeatCount="indefinite"/>'
        f'</rect></clipPath>',
        f'<clipPath id="body"><rect x="0" y="{body_top}" width="{width}" height="{body_h}">'
        f'<animate attributeName="height" values="0;0;{body_h};{body_h};0" '
        f'keyTimes="0;{type_end:.3f};{stream_end:.3f};{hold_end:.3f};1" dur="{cycle}s" repeatCount="indefinite"/>'
        f'</rect></clipPath>',
        '</defs>',
        f'<rect width="100%" height="100%" rx="10" fill="{BG}"/>',
        f'<rect width="100%" height="32" rx="10" fill="{BAR}"/><rect y="20" width="100%" height="12" fill="{BAR}"/>',
        '<circle cx="20" cy="16" r="6" fill="#ff5f56"/><circle cx="40" cy="16" r="6" fill="#ffbd2e"/><circle cx="60" cy="16" r="6" fill="#27c93f"/>',
        f'<g font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,\'Liberation Mono\',monospace" font-size="{FONT}" xml:space="preserve">',
    ]

    if prompt:
        y = TOP + FONT
        out.append('<g clip-path="url(#cmd)">')
        out += spans_to_text(prompt[0], PAD, y, bold=True)
        out.append('</g>')
        cur_x = PAD + int(CHAR_W * cmd_len) + 2
        out.append(f'<rect x="{cur_x}" y="{TOP + 4}" width="8" height="15" fill="{FG}">'
                   f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" '
                   f'dur="1s" repeatCount="indefinite"/></rect>')

    out.append('<g clip-path="url(#body)">')
    for i, (spans, _) in enumerate(body_rows):
        y = body_top + LINE_H * i + FONT
        out += spans_to_text(spans, PAD, y)
    out.append('</g>')
    out.append('</g></svg>')
    return "\n".join(out) + "\n"
