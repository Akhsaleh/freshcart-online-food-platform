"""Precision SVG-in-HTML UML & Architecture Diagram Engine + Headless Chrome Renderer.

Supports:
- UML Class Diagrams & MVC Implementation Class Diagrams (3 compartments, stereotypes, inheritance, composition, association, dependency)
- Entity-Relationship / Relational Schema Diagrams (PK/FK/UQ badges, orthogonal connectors)
- System Sequence Diagrams (SSDs) & Detailed Object Sequence Diagrams (lifelines, activation bars, sync/return arrows, alt/loop/opt fragments)
- Activity Diagrams with Swimlanes, Decision Diamonds, Guards, Fork/Join bars
- Object Diagrams (underlined `obj : Class` snapshots, attribute slots, plain object links)
- Communication (Collaboration) Diagrams (underlined `obj : Class`, association links, nested decimal 1/1.1/1.2 call arrows)
- Layered System Architecture, MVC Lifecycle, Package & Deployment Diagrams, and Jira Scrum Board Visuals
"""

from __future__ import annotations

import html
import os
import subprocess
import tempfile
from typing import Any, Dict, List, Optional, Tuple

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def render_svg_to_png(svg_body: str, width: int, height: int, out_png: str, title: str = "") -> None:
    """Wrap raw SVG elements inside a clean HTML page and render 2x PNG via headless Chrome."""
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    header_h = 44 if title else 12
    total_h = height + header_h + 16
    title_svg = (
        f'<text x="{width / 2}" y="29" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
        f'font-size="18" font-weight="700" fill="#0f172a">{esc(title)}</text>'
        f'<line x1="24" y1="42" x2="{width - 24}" y2="42" stroke="#cbd5e1" stroke-width="1.2"/>'
        if title
        else ""
    )

    html_doc = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  html, body {{
    margin: 0; padding: 0; background: #ffffff;
    width: {width}px; height: {total_h}px; overflow: hidden;
  }}
  svg {{ display: block; }}
</style>
</head>
<body>
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{total_h}" viewBox="0 0 {width} {total_h}">
  <defs>
    <marker id="arrow-filled" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
      <path d="M 1 1 L 11 6 L 1 11 z" fill="#1e293b"/>
    </marker>
    <marker id="arrow-open" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
      <path d="M 1 1.5 L 10.5 6 L 1 10.5" fill="none" stroke="#1e293b" stroke-width="1.8"/>
    </marker>
    <marker id="arrow-inherit" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="11" markerHeight="11" orient="auto-start-reverse">
      <path d="M 1 1 L 13 7 L 1 13 z" fill="#ffffff" stroke="#0f172a" stroke-width="1.8"/>
    </marker>
    <marker id="diamond-comp" viewBox="0 0 16 12" refX="1" refY="6" markerWidth="13" markerHeight="10" orient="auto">
      <path d="M 1 6 L 8 1 L 15 6 L 8 11 z" fill="#0f172a" stroke="#0f172a" stroke-width="1"/>
    </marker>
    <marker id="diamond-agg" viewBox="0 0 16 12" refX="1" refY="6" markerWidth="13" markerHeight="10" orient="auto">
      <path d="M 1 6 L 8 1 L 15 6 L 8 11 z" fill="#ffffff" stroke="#0f172a" stroke-width="1.6"/>
    </marker>
    <filter id="shadow" x="-4%" y="-4%" width="108%" height="108%">
      <feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
  </defs>
  <rect x="0" y="0" width="{width}" height="{total_h}" fill="#ffffff"/>
  {title_svg}
  <g transform="translate(0, {header_h})">
    {svg_body}
  </g>
</svg>
</body>
</html>"""

    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_doc)
        tmp_path = tmp.name

    try:
        cmd = [
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={width},{total_h}",
            "--force-device-scale-factor=2",
            f"--screenshot={os.path.abspath(out_png)}",
            f"file:///{tmp_path.replace(os.sep, '/')}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def uml_class_box(
    x: int,
    y: int,
    w: int,
    name: str,
    attrs: List[str],
    methods: List[str],
    stereotype: str = "",
    abstract: bool = False,
    header_fill: str = "#e0f2fe",
    border_color: str = "#1e293b",
) -> Tuple[str, Dict[str, Tuple[float, float]]]:
    """Render a 3-compartment UML Class box and return (svg, anchor_points)."""
    line_h = 16
    hdr_h = 44 if stereotype else 30
    attr_h = max(24, len(attrs) * line_h + 12)
    meth_h = max(24, len(methods) * line_h + 12)
    total_h = hdr_h + attr_h + meth_h

    parts = [
        f'<g filter="url(#shadow)">',
        f'<rect x="{x}" y="{y}" width="{w}" height="{total_h}" rx="4" fill="#ffffff" stroke="{border_color}" stroke-width="1.6"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{hdr_h}" rx="4" fill="{header_fill}" stroke="{border_color}" stroke-width="1.6"/>',
    ]
    if stereotype:
        parts.append(
            f'<text x="{x + w / 2}" y="{y + 16}" text-anchor="middle" font-family="Segoe UI, Arial" '
            f'font-size="10.5" fill="#475569">{esc(stereotype)}</text>'
        )
        name_y = y + 34
    else:
        name_y = y + 20

    font_style = ' font-style="italic"' if abstract else ""
    parts.append(
        f'<text x="{x + w / 2}" y="{name_y}" text-anchor="middle" font-family="Segoe UI, Arial" '
        f'font-size="13" font-weight="700"{font_style} fill="#0f172a">{esc(name)}</text>'
    )

    # Attrs compartment
    ay = y + hdr_h
    parts.append(f'<line x1="{x}" y1="{ay}" x2="{x + w}" y2="{ay}" stroke="{border_color}" stroke-width="1.2"/>')
    for idx, a in enumerate(attrs):
        parts.append(
            f'<text x="{x + 8}" y="{ay + 16 + idx * line_h}" font-family="Consolas, monospace" '
            f'font-size="10.5" fill="#1e293b">{esc(a)}</text>'
        )

    # Methods compartment
    my = ay + attr_h
    parts.append(f'<line x1="{x}" y1="{my}" x2="{x + w}" y2="{my}" stroke="{border_color}" stroke-width="1.2"/>')
    for idx, m in enumerate(methods):
        parts.append(
            f'<text x="{x + 8}" y="{my + 16 + idx * line_h}" font-family="Consolas, monospace" '
            f'font-size="10.5" fill="#0f766e">{esc(m)}</text>'
        )
    parts.append("</g>")

    anchors = {
        "top": (x + w / 2, y),
        "bottom": (x + w / 2, y + total_h),
        "left": (x, y + total_h / 2),
        "right": (x + w, y + total_h / 2),
        "h": total_h,
    }
    return "\n".join(parts), anchors


def erd_table_box(
    x: int,
    y: int,
    w: int,
    table_name: str,
    columns: List[Tuple[str, str, str]],
    header_fill: str = "#0f766e",
) -> Tuple[str, Dict[str, Tuple[float, float]]]:
    """Render an ERD table box with PK/FK/UQ tags. columns=[(badge, name, type)]."""
    row_h = 15
    hdr_h = 26
    body_h = len(columns) * row_h + 10
    total_h = hdr_h + body_h
    parts = [
        '<g filter="url(#shadow)">',
        f'<rect x="{x}" y="{y}" width="{w}" height="{total_h}" rx="5" fill="#ffffff" stroke="#334155" stroke-width="1.5"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{hdr_h}" rx="5" fill="{header_fill}" stroke="#334155" stroke-width="1.5"/>',
        f'<text x="{x + w / 2}" y="{y + 17}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12" font-weight="700" fill="#ffffff">{esc(table_name)}</text>',
    ]
    for i, (badge, col, typ) in enumerate(columns):
        cy = y + hdr_h + 15 + i * row_h
        b_color = "#dc2626" if "PK" in badge else ("#2563eb" if "FK" in badge else "#64748b")
        if badge:
            parts.append(
                f'<text x="{x + 6}" y="{cy}" font-family="Consolas, monospace" font-size="9.5" font-weight="700" fill="{b_color}">{esc(badge)}</text>'
            )
        parts.append(
            f'<text x="{x + 36}" y="{cy}" font-family="Consolas, monospace" font-size="10" fill="#0f172a">{esc(col)}</text>'
        )
        parts.append(
            f'<text x="{x + w - 6}" y="{cy}" text-anchor="end" font-family="Consolas, monospace" font-size="9.5" fill="#64748b">{esc(typ)}</text>'
        )
    parts.append("</g>")
    anchors = {
        "top": (x + w / 2, y),
        "bottom": (x + w / 2, y + total_h),
        "left": (x, y + total_h / 2),
        "right": (x + w, y + total_h / 2),
        "h": total_h,
    }
    return "\n".join(parts), anchors


def draw_sequence_diagram(
    participants: List[Tuple[str, str]],
    messages: List[Dict[str, Any]],
    out_png: str,
    title: str,
    width: int = 1280,
) -> None:
    """Render a clean UML Sequence Diagram or System Sequence Diagram (SSD).

    participants: [(id, display_label)] — prefix 'actor:' draws a stick figure!
    messages:
      - {'type': 'msg', 'from': id, 'to': id, 'label': '...', 'ret': False, 'async': False}
      - {'type': 'fragment_start', 'kind': 'alt'|'loop'|'opt', 'guard': '[...]', 'from_idx': 0, 'to_idx': 3}
      - {'type': 'fragment_else', 'guard': '[else ...]'}
      - {'type': 'fragment_end'}
    """
    n = len(participants)
    margin_x = 95
    usable_w = width - 2 * margin_x
    xs = [margin_x + int(i * (usable_w / max(1, n - 1))) for i in range(n)]
    pos = {pid: xs[i] for i, (pid, _) in enumerate(participants)}
    idx_map = {pid: i for i, (pid, _) in enumerate(participants)}

    top_y = 75
    step_y = 44
    cur_y = top_y + 34

    # Pre-compute total height
    row_count = 0
    for m in messages:
        if m["type"] in ("msg", "note"):
            row_count += 1
        elif m["type"] in ("fragment_start", "fragment_else", "fragment_end"):
            row_count += 0.65
    lifeline_end = int(cur_y + row_count * step_y + 50)
    height = lifeline_end + 36

    svg = []

    # Draw fragment backgrounds behind lifelines first by precomputing positions
    frag_stack: List[Dict[str, Any]] = []
    frag_boxes: List[str] = []
    scan_y = cur_y
    for m in messages:
        t = m["type"]
        if t == "fragment_start":
            frag_stack.append({"kind": m["kind"], "guard": m.get("guard", ""), "y0": scan_y - 14, "x0": xs[m.get("from_idx", 0)] - 60, "x1": xs[m.get("to_idx", n - 1)] + 60, "elses": []})
            scan_y += 28
        elif t == "fragment_else":
            if frag_stack:
                frag_stack[-1]["elses"].append((scan_y - 8, m.get("guard", "[else]")))
            scan_y += 24
        elif t == "fragment_end":
            if frag_stack:
                f = frag_stack.pop()
                y1 = scan_y - 6
                fx, fw = f["x0"], f["x1"] - f["x0"]
                frag_boxes.append(f'<rect x="{fx}" y="{f["y0"]}" width="{fw}" height="{y1 - f["y0"]}" rx="3" fill="#f8fafc" fill-opacity="0.7" stroke="#0f766e" stroke-width="1.4"/>')
                frag_boxes.append(f'<polygon points="{fx},{f["y0"]} {fx + 52},{f["y0"]} {fx + 52},{f["y0"] + 16} {fx + 44},{f["y0"] + 22} {fx},{f["y0"] + 22}" fill="#0f766e"/>')
                frag_boxes.append(f'<text x="{fx + 6}" y="{f["y0"] + 15}" font-family="Segoe UI, Arial" font-size="11" font-weight="700" fill="#ffffff">{esc(f["kind"])}</text>')
                if f["guard"]:
                    frag_boxes.append(f'<text x="{fx + 62}" y="{f["y0"] + 15}" font-family="Consolas, monospace" font-size="10.5" font-weight="700" fill="#0f172a">{esc(f["guard"])}</text>')
                for ey, eg in f["elses"]:
                    frag_boxes.append(f'<line x1="{fx}" y1="{ey}" x2="{fx + fw}" y2="{ey}" stroke="#0f766e" stroke-width="1.1" stroke-dasharray="6,4"/>')
                    frag_boxes.append(f'<text x="{fx + 10}" y="{ey + 14}" font-family="Consolas, monospace" font-size="10.5" font-weight="700" fill="#475569">{esc(eg)}</text>')
            scan_y += 18
        else:
            scan_y += step_y

    svg.extend(frag_boxes)

    # Lifelines & Headers
    for i, (pid, label) in enumerate(participants):
        cx = xs[i]
        svg.append(f'<line x1="{cx}" y1="{top_y}" x2="{cx}" y2="{lifeline_end}" stroke="#64748b" stroke-width="1.4" stroke-dasharray="6,5"/>')
        if pid.startswith("actor:"):
            # Stick figure
            hy = 22
            svg.append(f'<circle cx="{cx}" cy="{hy}" r="10" fill="#e0f2fe" stroke="#0f172a" stroke-width="1.8"/>')
            svg.append(f'<line x1="{cx}" y1="{hy + 10}" x2="{cx}" y2="{hy + 32}" stroke="#0f172a" stroke-width="1.8"/>')
            svg.append(f'<line x1="{cx - 14}" y1="{hy + 18}" x2="{cx + 14}" y2="{hy + 18}" stroke="#0f172a" stroke-width="1.8"/>')
            svg.append(f'<line x1="{cx}" y1="{hy + 32}" x2="{cx - 11}" y2="{hy + 46}" stroke="#0f172a" stroke-width="1.8"/>')
            svg.append(f'<line x1="{cx}" y1="{hy + 32}" x2="{cx + 11}" y2="{hy + 46}" stroke="#0f172a" stroke-width="1.8"/>')
            svg.append(f'<text x="{cx}" y="{top_y + 10}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12" font-weight="700" fill="#0f172a">{esc(label)}</text>')
        else:
            bw = min(185, max(125, len(label) * 7.5 + 24))
            svg.append(f'<rect x="{cx - bw / 2}" y="22" width="{bw}" height="44" rx="5" fill="#e0f2fe" stroke="#0f172a" stroke-width="1.6" filter="url(#shadow)"/>')
            svg.append(f'<text x="{cx}" y="49" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12" font-weight="700" text-decoration="underline" fill="#0f172a">{esc(label)}</text>')

    # Messages & Activation Bars
    cur_y = top_y + 34
    for m in messages:
        t = m["type"]
        if t == "fragment_start":
            cur_y += 28
            continue
        if t == "fragment_else":
            cur_y += 24
            continue
        if t == "fragment_end":
            cur_y += 18
            continue
        if t == "note":
            cx = pos[m["target"]]
            nw = 210
            svg.append(f'<rect x="{cx - nw / 2}" y="{cur_y - 12}" width="{nw}" height="24" rx="4" fill="#fef3c7" stroke="#d97706" stroke-width="1.2"/>')
            svg.append(f'<text x="{cx}" y="{cur_y + 4}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="10.5" font-weight="600" fill="#78350f">{esc(m["label"])}</text>')
            cur_y += step_y
            continue

        x1 = pos[m["from"]]
        x2 = pos[m["to"]]
        is_ret = bool(m.get("ret"))
        label = m["label"]
        if x1 == x2:
            # Self-call
            svg.append(f'<rect x="{x1 - 5}" y="{cur_y - 4}" width="10" height="28" fill="#ccfbf1" stroke="#0f766e" stroke-width="1.2"/>')
            svg.append(f'<path d="M {x1 + 5} {cur_y} L {x1 + 48} {cur_y} L {x1 + 48} {cur_y + 20} L {x1 + 6} {cur_y + 20}" fill="none" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-filled)"/>')
            svg.append(f'<text x="{x1 + 54}" y="{cur_y + 13}" font-family="Consolas, monospace" font-size="10.5" fill="#0f172a">{esc(label)}</text>')
        else:
            direction = 1 if x2 > x1 else -1
            sx = x1 + 6 * direction
            ex = x2 - 6 * direction
            # Activation indicator on receiver
            if not is_ret:
                svg.append(f'<rect x="{x2 - 5}" y="{cur_y - 4}" width="10" height="26" fill="#ccfbf1" stroke="#0f766e" stroke-width="1.2"/>')
            dash = ' stroke-dasharray="6,4"' if is_ret else ""
            marker = "url(#arrow-open)" if (is_ret or m.get("async")) else "url(#arrow-filled)"
            svg.append(f'<line x1="{sx}" y1="{cur_y}" x2="{ex}" y2="{cur_y}" stroke="#1e293b" stroke-width="1.6"{dash} marker-end="{marker}"/>')
            mid_x = (sx + ex) / 2
            svg.append(f'<rect x="{mid_x - len(label) * 3.1 - 6}" y="{cur_y - 17}" width="{len(label) * 6.2 + 12}" height="15" fill="#ffffff" fill-opacity="0.9"/>')
            svg.append(f'<text x="{mid_x}" y="{cur_y - 6}" text-anchor="middle" font-family="Consolas, monospace" font-size="10.5" font-weight="600" fill="{"#475569" if is_ret else "#0f172a"}">{esc(label)}</text>')
        cur_y += step_y

    render_svg_to_png("\n".join(svg), width, height, out_png, title=title)
