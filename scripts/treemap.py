#!/usr/bin/env python3
"""Draw a passive tree change as an SVG: what to refund (red), what to take (green), what stays (gold for the
main tree, blue and purple for weapon set 1 and 2 passives).

  python3 -I scripts/treemap.py <PoB code | build.xml> [--refund id,id,...] [--add id,id,...]
                                [--to <new PoB code | build.xml>] [--title "..."] [--full] [--png out.png] > tree.svg

With --to, the refunds and new nodes are the difference between the two builds (e.g. pob.py respec's output).
--order id,id,... numbers the new nodes in that order (a levelling order) instead of top to bottom. Attribute
nodes show the attribute picked in the build (AttributeOverride), e.g. "Attribute: Dexterity".

The view is cropped to the allocated nodes plus the changes (--full shows the whole main tree). Notables and
keystones that change are labelled with their names; small nodes that change are labelled when there is room.
Ascendancy nodes are not drawn. Node positions and links come from data/tree/ (the tree the data was built
from), so a node PoB knows but our data lacks is skipped with a warning on stderr.

Open the SVG in a browser. --png also writes a PNG with Chromium through Playwright (preinstalled in cloud
sessions; elsewhere `npm i playwright`), which is what to attach in a chat.
"""
import argparse, json, re, subprocess, sys, tempfile
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import read_jsonl  # noqa: E402
from pob import to_xml  # noqa: E402

NODES = {n["id"]: n for n in read_jsonl(ROOT / "data/tree/nodes.jsonl")}
COL = {"bg": "#14161a", "edge": "#2a2e35", "node": "#3a3f48", "alloc": "#c9a64a", "alloc_edge": "#8a7434",
       "refund": "#e0524c", "add": "#4cc274", "ws1": "#5aa9e6", "ws2": "#b07be0", "text": "#e8e6e1", "muted": "#9a978f"}
RADIUS = {"keystone": 95, "notable": 70, "jewel": 60, "small": 38, "attribute": 34, "start": 90}


def active_spec(xml_text):
    """The active tree (Tree activeSpec) of a build with several trees, else the first one."""
    specs = re.findall(r"<Spec [^>]*>.*?</Spec>|<Spec [^>]*/>", xml_text, re.S)
    if not specs:
        return xml_text
    m = re.search(r'<Tree [^>]*activeSpec="(\d+)"', xml_text)
    k = int(m.group(1)) if m else 1
    return specs[k - 1] if 1 <= k <= len(specs) else specs[0]


def weapon_sets(xml_text):
    xml_text = active_spec(xml_text)
    out = {}
    for k in (1, 2):
        m = re.search(rf'<WeaponSet{k} nodes="([^"]*)"', xml_text)
        for i in (m.group(1).split(",") if m and m.group(1) else []):
            out[i] = f"ws{k}"
    return out


def allocated(xml_text):
    xml_text = active_spec(xml_text)
    m = re.search(r'<Spec [^>]*nodes="([^"]*)"', xml_text)
    return set(m.group(1).split(",")) if m and m.group(1) else set()


def attribute_picks(xml_text):
    xml_text = active_spec(xml_text)
    out = {}
    m = re.search(r'<AttributeOverride ([^>]*)/>', xml_text)
    if m:
        for key, name in (("dexNodes", "Dexterity"), ("intNodes", "Intelligence"), ("strNodes", "Strength")):
            v = re.search(key + r'="([^"]*)"', m.group(1))
            for i in (v.group(1).split(",") if v and v.group(1) else []):
                out[i] = name
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--refund", default="")
    ap.add_argument("--add", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--png", default="")
    ap.add_argument("--to", default="")
    ap.add_argument("--order", default="", help="levelling order of the new nodes (ids, comma separated)")
    a = ap.parse_args()
    xml = to_xml(a.build).read_text(encoding="utf-8")
    alloc = allocated(xml)
    wsets = weapon_sets(xml)
    refund = {x for x in a.refund.split(",") if x}
    add = {x for x in a.add.split(",") if x}
    picks = attribute_picks(xml)
    if a.to:
        new_xml = to_xml(a.to).read_text(encoding="utf-8")
        new = allocated(new_xml)
        picks.update(attribute_picks(new_xml))
        refund |= alloc - new
        add |= new - alloc
    main_tree = {i: n for i, n in NODES.items() if n.get("xy") and not n.get("ascendancy")}
    for i in sorted((alloc | refund | add) - set(main_tree)):
        if i in NODES and NODES[i].get("ascendancy"):
            continue
        print(f"treemap: node {i} not in data/tree (skipped)", file=sys.stderr)
    state = {}
    for i in main_tree:
        if i in refund:
            state[i] = "refund"
        elif i in add:
            state[i] = "add"
        elif i in alloc:
            state[i] = wsets.get(i, "alloc")
    focus = [main_tree[i]["xy"] for i in state] or [n["xy"] for n in main_tree.values()]
    if a.full:
        focus = [n["xy"] for n in main_tree.values()]
    pad = 900
    x0 = min(p[0] for p in focus) - pad; x1 = max(p[0] for p in focus) + pad
    y0 = min(p[1] for p in focus) - pad; y1 = max(p[1] for p in focus) + pad
    w, h = x1 - x0, y1 - y0
    font = max(w, h) / 95

    # room for the numbered list of changes, in as many columns as it needs
    n_changes = len([i for i in refund | add if i in main_tree]) + 4
    per_col = max(int((h - font * 2) / (font * 2.2)), 1)
    cols = max(1, -(-n_changes // per_col))
    side = font * 24 * cols
    W = w + side
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0 - font * 4} {W} {h + font * 4}" '
           f'width="1800" height="{int(1800 * (h + font * 4) / W)}" font-family="Segoe UI, Arial, sans-serif">',
           f'<rect x="{x0}" y="{y0 - font * 4}" width="{W}" height="{h + font * 4}" fill="{COL["bg"]}"/>']

    def visible(p):
        return x0 <= p[0] <= x1 and y0 <= p[1] <= y1

    # edges (straight lines; the game draws some as arcs, which is fine for orientation)
    drawn = set()
    for i, n in main_tree.items():
        for j in n.get("links", []):
            if j not in main_tree or (j, i) in drawn:
                continue
            drawn.add((i, j))
            p, q = n["xy"], main_tree[j]["xy"]
            if not (visible(p) or visible(q)):
                continue
            si, sj = state.get(i), state.get(j)
            kept = lambda s: s in ("alloc", "add", "ws1", "ws2")
            if si == "refund" or sj == "refund":
                c, sw, dash = COL["refund"], 22, ' stroke-dasharray="60 40"'
            elif (si == "add" and kept(sj)) or (sj == "add" and kept(si)):
                c, sw, dash = COL["add"], 26, ""
            elif kept(si) and kept(sj):
                ws = si if si in ("ws1", "ws2") else sj if sj in ("ws1", "ws2") else None
                c, sw, dash = (COL[ws] if ws else COL["alloc_edge"]), 22, ""
            else:
                c, sw, dash = COL["edge"], 10, ""
            out.append(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{c}" stroke-width="{sw}"{dash}/>')

    labels, changed = [], []
    for i, n in main_tree.items():
        p = n["xy"]
        if not visible(p):
            continue
        kind = "start" if n.get("class_start_for") else n.get("kind", "small")
        r = RADIUS.get(kind, 38)
        s = state.get(i)
        fill = COL.get(s, COL["node"]) if s else COL["node"]
        if s in ("refund", "add"):
            r = max(r * 1.25, font * 0.75)
            changed.append((s, p, i, n, kind, r))
        out.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="{r:.0f}" fill="{fill}"'
                   + (' stroke="#ffffff" stroke-width="12"' if s in ("refund", "add") else "") + "/>")
        if s in ("alloc", "ws1", "ws2") and kind in ("keystone", "notable"):
            labels.append((p, r, n["name"]))

    for p, r, name in labels:  # kept notables: small muted names for orientation
        size = font * 0.7
        out.append(f'<text x="{p[0]}" y="{p[1] - r - size * 0.4:.0f}" font-size="{size:.0f}" fill="{COL["muted"]}" '
                   f'text-anchor="middle" paint-order="stroke" stroke="{COL["bg"]}" stroke-width="{size / 4:.0f}">{escape(name)}</text>')

    # changed nodes: a number in the circle, the names in the side list (labels on the map would overlap)
    rank = {i: k for k, i in enumerate(x for x in a.order.split(",") if x)}
    changed.sort(key=lambda c: (c[0] != "refund", rank.get(c[2], len(rank)), c[1][1], c[1][0]))
    for k, (s, p, i, n, kind, r) in enumerate(changed, 1):
        out.append(f'<text x="{p[0]}" y="{p[1] + font * 0.32:.0f}" font-size="{font * 0.85:.0f}" fill="#101214" '
                   f'font-weight="700" text-anchor="middle">{k}</text>')
    px, py = x1 + font, y0 + font
    for head, st in (("Refund", "refund"), ("Take", "add")):
        rows = [(k, c) for k, c in enumerate(changed, 1) if c[0] == st]
        if not rows:
            continue
        out.append(f'<text x="{px}" y="{py}" font-size="{font * 1.1:.0f}" fill="{COL[st]}" font-weight="600">{head} ({len(rows)})</text>')
        py += font * 1.6
        for k, (s, p, i, n, kind, r) in rows:
            if py > y1 - font:  # next column
                px, py = px + font * 24, y0 + font
            nm = n["name"] + (" (notable)" if kind == "notable" else " (keystone)" if kind == "keystone" else "")
            if kind == "attribute" and i in picks:
                nm = f"Attribute: {picks[i]}"
            out.append(f'<circle cx="{px + font * 0.6}" cy="{py - font * 0.35}" r="{font * 0.6:.0f}" fill="{COL[st]}"/>')
            out.append(f'<text x="{px + font * 0.6}" y="{py - font * 0.05:.0f}" font-size="{font * 0.7:.0f}" fill="#101214" '
                       f'font-weight="700" text-anchor="middle">{k}</text>')
            out.append(f'<text x="{px + font * 1.6}" y="{py}" font-size="{font * 0.85:.0f}" fill="{COL["text"]}">{escape(nm)} '
                       f'<tspan fill="{COL["muted"]}">{i}</tspan></text>')
            stat = " | ".join(n.get("stats", []))
            if stat:
                out.append(f'<text x="{px + font * 1.6}" y="{py + font * 1.0:.0f}" font-size="{font * 0.6:.0f}" fill="{COL["muted"]}">'
                           f'{escape(stat[:70] + ("..." if len(stat) > 70 else ""))}</text>')
            py += font * 2.2
        py += font * 1.0

    # title and legend
    ty = y0 - font * 2.2
    title = a.title or "Passive tree change"
    out.append(f'<text x="{x0 + font}" y="{ty}" font-size="{font * 1.4:.0f}" fill="{COL["text"]}" font-weight="600">{escape(title)}</text>')
    counts = {"refund": 0, "add": 0, "alloc": 0, "ws1": 0, "ws2": 0}
    for v in state.values():
        counts[v] += 1
    items = [("Refund", "refund"), ("Take", "add"), ("Main tree", "alloc"), ("Weapon set 1", "ws1"), ("Weapon set 2", "ws2")]
    lx = max(x0 + w * 0.36, x0 + font * (2 + 0.8 * len(title)))
    for k, (lab, st) in enumerate([it for it in items if counts[it[1]] or it[1] == "alloc"]):
        cx = lx + k * font * 10.5
        out.append(f'<circle cx="{cx}" cy="{ty - font * 0.45}" r="{font * 0.5:.0f}" fill="{COL[st]}"/>')
        out.append(f'<text x="{cx + font * 0.9}" y="{ty}" font-size="{font:.0f}" fill="{COL["text"]}">{lab} ({counts[st]})</text>')
    out.append("</svg>")
    svg = "\n".join(out) + "\n"
    sys.stdout.write(svg)
    if a.png:
        to_png(svg, Path(a.png).resolve())


PNG_JS = """const { chromium } = require('playwright');
(async () => { const [svg, png] = process.argv.slice(-2); const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 1 }); await p.goto('file://' + svg);
  await (await p.$('svg')).screenshot({ path: png }); await b.close(); })();"""


def to_png(svg, png):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "tree.svg"; f.write_text(svg, encoding="utf-8")
        r = subprocess.run(["node", "-e", PNG_JS, str(f), str(png)], capture_output=True, text=True, cwd=d)
        if r.returncode:
            print(f"treemap: PNG failed (needs node + playwright): {r.stderr.strip()[:300]}", file=sys.stderr)
        else:
            print(f"treemap: wrote {png}", file=sys.stderr)


if __name__ == "__main__":
    main()
