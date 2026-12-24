"""Architecture diagrams for the worked system designs, drawn as inline SVG.

A diagram is a grid of boxes and arrows:

    {"cols": 5, "rows": 3,
     "nodes": [("lb", "Load balancer", "L7, TLS", "edge", 1, 1), ...],   # id, label, sub, kind, col, row
     "edges": [("client", "lb", "1", {}), ...]}                          # from, to, step label, options

Kinds pick the shape and colour (client, edge, service, db, cache, queue, blob, ext). Columns
and rows may be fractional. Edge options: "dash" (async), "both" (two-way arrow), "via"
(a list of (col, row) bend points), "at" (where the step badge sits, 0..1 along the line).
Colours come from CSS classes, so the diagrams follow the light and dark themes.
"""
from html import escape

CELL_W, CELL_H = 172, 100
BOX_W, BOX_H = 146, 56
PAD = 14
KINDS = ("client", "edge", "service", "db", "cache", "queue", "blob", "ext")
LEGEND = {"client": "Client", "edge": "Edge / gateway", "service": "Service", "db": "Database",
          "cache": "Cache", "queue": "Queue / stream", "blob": "Object storage / CDN", "ext": "External"}


def _center(col, row):
    return PAD + (col + 0.5) * CELL_W, PAD + (row + 0.5) * CELL_H


def _clip(cx, cy, tx, ty, gap=5):
    """Point where the segment from the box centred at (cx, cy) towards (tx, ty) leaves the box."""
    dx, dy = tx - cx, ty - cy
    if dx == dy == 0:
        return cx, cy
    hw, hh = BOX_W / 2 + gap, BOX_H / 2 + gap
    scale = min(hw / abs(dx) if dx else float("inf"), hh / abs(dy) if dy else float("inf"))
    return cx + dx * scale, cy + dy * scale


def _shape(kind, x, y):
    w, h = BOX_W, BOX_H
    if kind in ("db", "blob"):
        ry = 7
        body = (f'<path class="shape" d="M{x},{y + ry} v{h - 2 * ry} a{w / 2},{ry} 0 0 0 {w},0 v{-(h - 2 * ry)}'
                f' a{w / 2},{ry} 0 0 0 {-w},0 Z"/>')
        top = f'<ellipse class="lid" cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}"/>'
        return body + top
    if kind == "queue":
        lines = "".join(f'<line class="slot" x1="{x + w - 10 - 7 * i}" y1="{y + 8}" x2="{x + w - 10 - 7 * i}" '
                        f'y2="{y + h - 8}"/>' for i in range(3))
        return f'<rect class="shape" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>' + lines
    radius = 26 if kind == "client" else 9
    return f'<rect class="shape" x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}"/>'


def render(spec, title="", uid="d"):
    cols, rows = spec["cols"], spec["rows"]
    width, height = PAD * 2 + cols * CELL_W, PAD * 2 + rows * CELL_H
    nodes = {}
    out = [f'<svg class="sd-diagram" viewBox="0 0 {width:.0f} {height:.0f}" role="img" '
           f'aria-label="{escape(title or "Architecture diagram")}" xmlns="http://www.w3.org/2000/svg">',
           f'<defs><marker id="sd-arrow-{uid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
           'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="head"/></marker></defs>']
    for node_id, label, sub, kind, col, row in spec["nodes"]:
        assert kind in KINDS, kind
        nodes[node_id] = _center(col, row)
    # Edges first, so boxes sit on top of line ends.
    badges = []
    for edge in spec["edges"]:
        a, b, step, opts = (edge + ({},))[:4] if len(edge) == 3 else edge
        (ax, ay), (bx, by) = nodes[a], nodes[b]
        points = [(ax, ay)] + [_center(c, r) for c, r in opts.get("via", [])] + [(bx, by)]
        start = _clip(ax, ay, *points[1])
        end = _clip(bx, by, *points[-2])
        path = [start] + points[1:-1] + [end]
        d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in path)
        cls = "edge dash" if opts.get("dash") else "edge"
        marker_start = f' marker-start="url(#sd-arrow-{uid})"' if opts.get("both") else ""
        out.append(f'<path class="{cls}" d="{d}" marker-end="url(#sd-arrow-{uid})"{marker_start}/>')
        if step:
            # Badge position: a fraction of the way along the whole polyline.
            lengths = [((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 for (x1, y1), (x2, y2) in zip(path, path[1:])]
            target, t = sum(lengths) * opts.get("at", 0.5), 0
            for (x1, y1), (x2, y2), seg in zip(path, path[1:], lengths):
                if t + seg >= target and seg:
                    f = (target - t) / seg
                    badges.append((x1 + (x2 - x1) * f, y1 + (y2 - y1) * f, step))
                    break
                t += seg
    for node_id, label, sub, kind, col, row in spec["nodes"]:
        cx, cy = nodes[node_id]
        x, y = cx - BOX_W / 2, cy - BOX_H / 2
        out.append(f'<g class="node k-{kind}">{_shape(kind, x, y)}')
        ty = cy + (4 if not sub else -3) + (3 if kind in ("db", "blob") else 0)
        out.append(f'<text class="label" x="{cx}" y="{ty}">{escape(label)}</text>')
        if sub:
            out.append(f'<text class="sub" x="{cx}" y="{ty + 15}">{escape(sub)}</text>')
        out.append("</g>")
    for bx, by, step in badges:
        r = 10 if len(step) <= 2 else 13
        out.append(f'<g class="badge"><circle cx="{bx:.1f}" cy="{by:.1f}" r="{r}"/>'
                   f'<text x="{bx:.1f}" y="{by + 4:.1f}">{escape(step)}</text></g>')
    out.append("</svg>")
    return "".join(out)


def legend(spec):
    used = []
    for node in spec["nodes"]:
        if node[3] not in used:
            used.append(node[3])
    return [(k, LEGEND[k]) for k in KINDS if k in used]
