#!/usr/bin/env python3
"""Makeshift inventory: one JSON file of tools, materials, consumables, skills and spaces.

Commands:
  init                      create an empty inventory
  add --json FILE|-         add one entry or a list (each needs "kind": tool|material|consumable|skill|space)
  add --kind K --name N [--can a,b] [--qty Q --unit U] [--level L] [--category C] [--location L]
  update --id ID --set key=value [--set ...]   (values parsed as JSON when possible)
  remove --id ID
  list [--kind K] [--json]
  find QUERY                fuzzy search by name, tag, category, notes
  check --needs FILE|-      have / substitute / missing for a requirements list
  render --out FILE.html    searchable pantry-style page
  wish --add NAME [--why W] [--price P] | wish --done NAME   manage the wishlist
  prefs [--set key=value ...]                                  show or set preferences
  log --name N --verdict build|buy|hybrid [--used id,id]       record a finished project

The file is found from --file, else ./makeshift-inventory.json, else ~/.makeshift/inventory.json.
Standard library only.
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import sys
from pathlib import Path

KINDS = {"tool": "tools", "material": "materials", "consumable": "consumables",
         "skill": "skills", "space": "spaces"}

# Capabilities that can stand in for another, with the tradeoff. Used only when no exact match exists.
RELATED = {
    "cut-wood-curve": [("cut-laser", "laser bed size limits the piece"), ("cut-wood-straight", "hand saw plus drilled relief holes, slow")],
    "cut-wood-straight": [("cut-sheet-goods", "fine for straight cuts"), ("cut-wood-curve", "jigsaw with a clamped straightedge, rougher edge")],
    "cut-sheet-goods": [("cut-wood-straight", "clamp a straightedge as a fence; or have the store cut it")],
    "cut-wood-rip": [("cut-wood-straight", "slower, less accurate on long rips")],
    "cut-metal": [("grind", "angle grinder cut-off wheel"), ("file-shape", "very slow")],
    "drill-metal": [("drill-wood", "works with HSS bits, go slow with oil")],
    "rout-edge": [("plane", "block plane then sand, less uniform"), ("sand", "sanding only, soft edge")],
    "sew-machine": [("sew-hand", "backstitch by hand, slow but strong")],
    "serge": [("sew-machine", "zigzag stitch to finish edges")],
    "solder": [("crimp", "crimp or lever connectors, bulkier")],
    "pocket-hole": [("dowel", "dowel joints, needs accuracy"), ("drive-screws", "face screws, visible")],
    "paint-spray": [("paint-brush", "brush marks, slower")],
    "print-3d": [("cast-resin", "needs a mold"), ("cut-laser", "only flat parts")],
    "clamp": [("glue-general", "tape or weights as makeshift clamping")],
    "check-level": [("measure-angle", "digital angle gauge")],
    "heat-gun": [("heat-shrink", "fine for tubing only")],
}


def today():
    return dt.date.today().isoformat()


def find_file(explicit):
    if explicit:
        return Path(explicit).expanduser()
    local = Path.cwd() / "makeshift-inventory.json"
    if local.exists():
        return local
    return Path.home() / ".makeshift" / "inventory.json"


def empty():
    inv = {"version": 1, "prefs": {"enjoys_building": None, "interests": [], "units": "imperial"},
           "wishlist": [], "projects": []}
    for plural in KINDS.values():
        inv[plural] = []
    return inv


def load(path):
    if not path.exists():
        sys.exit(f"No inventory at {path}. Run: inventory.py init")
    inv = json.loads(path.read_text())
    for plural in KINDS.values():
        inv.setdefault(plural, [])
    inv.setdefault("wishlist", [])
    inv.setdefault("projects", [])
    inv.setdefault("prefs", {})
    return inv


def save(path, inv):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(inv, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "item"


def all_entries(inv):
    for kind, plural in KINDS.items():
        for e in inv[plural]:
            yield kind, e


def tokens(text):
    return {t for t in re.split(r"[^a-z0-9/.]+", (text or "").lower()) if t and len(t) > 1}


def name_score(query, entry):
    q = tokens(query)
    if not q:
        return 0.0
    hay = tokens(" ".join([entry.get("name", ""), entry.get("size") or "", entry.get("notes") or "",
                           entry.get("category") or "", " ".join(entry.get("can", []))]))
    # plural tolerance
    hay |= {t.rstrip("s") for t in hay}
    q2 = {t.rstrip("s") for t in q}
    return len(q2 & hay) / len(q2)


def parse_json_arg(src):
    text = sys.stdin.read() if src == "-" else Path(src).read_text()
    return json.loads(text)


def cmd_init(args, path):
    if path.exists() and not args.force:
        sys.exit(f"Inventory already exists at {path} (use --force to overwrite)")
    save(path, empty())
    print(f"Created {path}")


def add_entry(inv, raw):
    raw = dict(raw)
    kind = raw.pop("kind", None)
    if kind not in KINDS:
        raise ValueError(f"entry needs kind in {sorted(KINDS)}: {raw}")
    if not raw.get("name"):
        raise ValueError(f"entry needs a name: {raw}")
    plural = KINDS[kind]
    existing = {e["id"] for _, e in all_entries(inv)}
    prefix = {"tool": "t", "material": "m", "consumable": "c", "skill": "k", "space": "s"}[kind]
    base = raw.get("id") or f"{prefix}-{slug(raw['name'])}"
    eid, n = base, 2
    while eid in existing:
        # same name and kind: merge quantities instead of duplicating
        dup = next((e for e in inv[plural] if e["id"] == eid), None)
        if dup and dup["name"].lower() == raw["name"].lower() and "qty" in raw and "qty" in dup:
            dup["qty"] = (dup.get("qty") or 0) + raw["qty"]
            dup["updated"] = today()
            return dup, "merged"
        eid, n = f"{base}-{n}", n + 1
    raw["id"] = eid
    raw.setdefault("can", [])
    raw.setdefault("access", "own")
    raw["added"] = raw.get("added") or today()
    inv[plural].append(raw)
    return raw, "added"


def cmd_add(args, path):
    inv = load(path)
    if args.json:
        data = parse_json_arg(args.json)
        items = data if isinstance(data, list) else data.get("items", [data])
    else:
        if not (args.kind and args.name):
            sys.exit("add needs --json or both --kind and --name")
        item = {"kind": args.kind, "name": args.name}
        for k in ("category", "location", "unit", "size", "notes"):
            if getattr(args, k):
                item[k] = getattr(args, k)
        if args.can:
            item["can"] = [c.strip() for c in args.can.split(",") if c.strip()]
        if args.qty is not None:
            item["qty"] = int(args.qty) if args.qty.is_integer() else args.qty
        if args.level is not None:
            item["level"] = args.level
        items = [item]
    for raw in items:
        try:
            entry, how = add_entry(inv, raw)
            print(f"{how}: {entry['id']}  {entry['name']}")
        except ValueError as e:
            print(f"skipped: {e}", file=sys.stderr)
    save(path, inv)


def locate(inv, eid):
    for plural in KINDS.values():
        for i, e in enumerate(inv[plural]):
            if e["id"] == eid:
                return plural, i, e
    sys.exit(f"No entry with id {eid}. Try: inventory.py find <name>")


def cmd_update(args, path):
    inv = load(path)
    _, _, e = locate(inv, args.id)
    for pair in args.set:
        key, _, val = pair.partition("=")
        try:
            e[key] = json.loads(val)
        except json.JSONDecodeError:
            e[key] = val
    e["updated"] = today()
    save(path, inv)
    print(json.dumps(e, indent=2))


def cmd_remove(args, path):
    inv = load(path)
    plural, i, e = locate(inv, args.id)
    inv[plural].pop(i)
    save(path, inv)
    print(f"removed: {e['id']}  {e['name']}")


def describe(kind, e):
    bits = [e["name"]]
    if kind == "skill":
        bits.append(f"level {e.get('level', '?')}")
    if e.get("qty") is not None:
        bits.append(f"{e['qty']}{(' ' + e['unit']) if e.get('unit') else ''}")
    if e.get("size"):
        bits.append(e["size"])
    if e.get("low"):
        bits.append("LOW")
    if e.get("access", "own") != "own":
        bits.append(f"({e['access']})")
    if e.get("condition") and e["condition"] != "good":
        bits.append(f"[{e['condition']}]")
    return " · ".join(str(b) for b in bits)


def cmd_list(args, path):
    inv = load(path)
    if args.json:
        out = inv if not args.kind else {KINDS[args.kind]: inv[KINDS[args.kind]]}
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return
    for kind, plural in KINDS.items():
        if args.kind and kind != args.kind:
            continue
        print(f"\n## {plural} ({len(inv[plural])})")
        for e in sorted(inv[plural], key=lambda x: x["name"].lower()):
            can = f"  [{', '.join(e.get('can', []))}]" if e.get("can") else ""
            print(f"  {e['id']:<28} {describe(kind, e)}{can}")


def cmd_find(args, path):
    inv = load(path)
    hits = []
    for kind, e in all_entries(inv):
        s = name_score(args.query, e)
        if s > 0:
            hits.append((s, kind, e))
    for s, kind, e in sorted(hits, key=lambda h: -h[0])[:20]:
        print(f"{s:.2f}  {kind:<10} {e['id']:<28} {describe(kind, e)}")
    if not hits:
        print("no matches")


def usable(e):
    return e.get("condition") != "needs-repair"


def check_capability(inv, need):
    cap = need["can"]
    pools = inv["tools"] + inv["spaces"]
    exact = [e for e in pools if cap in e.get("can", [])]
    good = [e for e in exact if usable(e)]
    if good:
        own = [e for e in good if e.get("access", "own") == "own"]
        pick = own or good
        note = "" if own else f"via {pick[0]['access']}"
        return "have", [e["id"] for e in pick], note
    if exact:
        return "substitute", [e["id"] for e in exact], "needs repair first"
    for alt, tradeoff in RELATED.get(cap, []):
        alts = [e for e in pools if alt in e.get("can", []) and usable(e)]
        if alts:
            return "substitute", [e["id"] for e in alts], f"{alt}: {tradeoff}"
    return "missing", [], ""


def check_item(inv, need):
    plurals = ["materials", "consumables"] if need["type"] in ("material", "consumable") else [KINDS[need["type"]]]
    best, best_s = None, 0.0
    for p in plurals:
        for e in inv[p]:
            s = name_score(need["name"], e)
            if s > best_s:
                best, best_s = e, s
    if not best or best_s < 0.5:
        return "missing", [], ""
    notes = []
    status = "have" if best_s >= 0.99 else "substitute"
    if best_s < 0.99:
        notes.append(f"closest match: {best['name']}")
    want, have = need.get("qty"), best.get("qty")
    if want is not None and have is not None:
        if need.get("unit") and best.get("unit") and need["unit"] != best["unit"]:
            status = "substitute"
            notes.append(f"units differ ({have} {best['unit']} vs {want} {need['unit']}), check by hand")
        elif have < want:
            status = "substitute"
            notes.append(f"short: have {have}, need {want}")
    if best.get("low"):
        status = "substitute" if status == "have" else status
        notes.append("running low")
    return status, [best["id"]], "; ".join(notes)


def check_skill(inv, need):
    cap, level = need.get("can"), need.get("level", 1)
    matches = [e for e in inv["skills"] if cap and cap in e.get("can", [])]
    if not matches and need.get("name"):
        matches = [e for e in inv["skills"] if name_score(need["name"], e) >= 0.5]
    if not matches:
        return "missing", [], f"needs level {level}"
    top = max(matches, key=lambda e: e.get("level", 0))
    have = top.get("level", 0)
    if have >= level:
        return "have", [top["id"]], f"level {have} ≥ {level}"
    if have == level - 1:
        return "substitute", [top["id"]], f"stretch: level {have}, needs {level}"
    return "missing", [top["id"]], f"level {have}, needs {level}"


def cmd_check(args, path):
    inv = load(path)
    data = parse_json_arg(args.needs)
    needs = data["needs"] if isinstance(data, dict) else data
    results, counts = [], {"have": 0, "substitute": 0, "missing": 0}
    for need in needs:
        t = need.get("type")
        if t == "capability":
            status, ids, note = check_capability(inv, need)
        elif t == "skill":
            status, ids, note = check_skill(inv, need)
        elif t in ("material", "consumable", "tool"):
            status, ids, note = check_item(inv, need)
        else:
            status, ids, note = "missing", [], f"unknown need type {t!r}"
        counts[status] += 1
        results.append({"need": need, "status": status, "matches": ids, "note": note})
    print(json.dumps({"summary": {**counts, "total": len(needs)}, "results": results},
                     indent=2, ensure_ascii=False))


def cmd_render(args, path):
    inv = load(path)
    uses = {}
    for p in inv.get("projects", []):
        for i in p.get("used", []):
            uses[i] = uses.get(i, 0) + 1
    esc = html.escape

    def rows(kind, items, sort_key):
        out = []
        for e in sorted(items, key=sort_key):
            tags = " ".join(f'<span class="tag">{esc(c)}</span>' for c in e.get("can", []))
            loc = f'<span class="loc">{esc(e["location"])}</span>' if e.get("location") else ""
            search = esc(" ".join([e["name"], e.get("category") or "", e.get("location") or "",
                                   " ".join(e.get("can", [])), e.get("notes") or ""]).lower())
            low = " low" if e.get("low") else ""
            out.append(f'<li class="item{low}" data-s="{search}"><strong>{esc(describe(kind, e))}</strong> {loc}<div>{tags}</div></li>')
        return "\n".join(out) or '<li class="empty">Nothing yet</li>'

    by_use = lambda e: (-uses.get(e["id"], 0), e["name"].lower())
    by_name = lambda e: e["name"].lower()
    low = [e for e in inv["consumables"] if e.get("low")]
    sections_front = [
        ("Running low", rows("consumable", low, by_name)) if low else None,
        ("Skills", rows("skill", inv["skills"], lambda e: (-(e.get("level") or 0), e["name"].lower()))),
        ("Tools", rows("tool", inv["tools"], by_use)),
    ]
    sections_back = [
        ("Materials", rows("material", inv["materials"], by_name)),
        ("Consumables", rows("consumable", inv["consumables"], by_name)),
        ("Spaces & access", rows("space", inv["spaces"], by_name)),
        ("Wishlist", "\n".join(f'<li class="item" data-s="{esc(w.get("name","").lower())}"><strong>{esc(w.get("name",""))}</strong> {esc(w.get("why",""))}</li>' for w in inv["wishlist"]) or '<li class="empty">Nothing yet</li>'),
    ]
    front = "\n".join(f'<section><h2>{t}</h2><ul>{b}</ul></section>' for s in sections_front if s for t, b in [s])
    back = "\n".join(f'<details open><summary>{t}</summary><ul>{b}</ul></details>' for t, b in sections_back)
    counts = " · ".join(f"{len(inv[p])} {p}" for p in KINDS.values())
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Makeshift inventory</title>
<style>
:root{{--bg:#faf8f5;--fg:#1f1d1a;--muted:#6b665e;--line:#e4dfd7;--accent:#b4532a;--low:#fff1e6}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1a1917;--fg:#eeeae4;--muted:#a39d93;--line:#3a3733;--accent:#e08a5c;--low:#3a2a1f}}}}
*{{box-sizing:border-box}}
body{{font:16px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg);max-width:960px;margin:0 auto;padding:1.5rem}}
h1{{margin:0 0 .25rem}} .meta{{color:var(--muted);margin:0 0 1rem}}
.search{{position:sticky;top:0;z-index:10;background:var(--bg);padding:.5rem 0 .75rem;margin:0 -.25rem;padding-inline:.25rem;box-shadow:0 6px 8px -6px rgba(0,0,0,.25)}}
input{{width:100%;font:inherit;padding:.7rem 1rem;border:2px solid var(--line);border-radius:10px;background:var(--bg);color:inherit}}
input:focus{{outline:3px solid var(--accent);outline-offset:1px}}
h2,summary{{font-size:1.1rem;font-weight:650;margin:1.5rem 0 .5rem;cursor:default}} summary{{cursor:pointer}}
ul{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(260px,100%),1fr));gap:.5rem}}
.item{{border:1px solid var(--line);border-radius:8px;padding:.5rem .75rem}} .item.low{{background:var(--low)}}
.loc{{color:var(--muted);font-size:.85rem}} .tag{{display:inline-block;font-size:.75rem;color:var(--muted);border:1px solid var(--line);border-radius:99px;padding:0 .45rem;margin:.2rem .2rem 0 0}}
.empty{{color:var(--muted)}} [hidden]{{display:none}}
</style></head><body>
<h1>Makeshift inventory</h1><p class="meta">{counts} · rendered {today()}</p>
<label for="q" class="meta">Search by name, capability, location or notes</label>
<div class="search"><input id="q" type="search" placeholder="e.g. clamp, cut-wood-curve, garage" autofocus></div>
{front}
{back}
<script>
const q=document.getElementById('q');
q.addEventListener('input',()=>{{const v=q.value.toLowerCase().trim();
document.querySelectorAll('.item').forEach(li=>li.hidden=v&&!li.dataset.s.includes(v));}});
</script></body></html>"""
    Path(args.out).write_text(page)
    print(f"Wrote {args.out}")


def cmd_wish(args, path):
    inv = load(path)
    if args.add:
        inv["wishlist"].append({k: v for k, v in {"name": args.add, "why": args.why, "est_price": args.price}.items() if v is not None})
        print(f"wished: {args.add}")
    elif args.done:
        before = len(inv["wishlist"])
        inv["wishlist"] = [w for w in inv["wishlist"] if name_score(args.done, w) < 0.99]
        print(f"removed {before - len(inv['wishlist'])} wishlist item(s) matching {args.done!r}")
    else:
        for w in inv["wishlist"]:
            print(f"- {w.get('name')}  {w.get('why', '')}  {('$' + str(w['est_price'])) if w.get('est_price') else ''}")
        return
    save(path, inv)


def cmd_prefs(args, path):
    inv = load(path)
    for pair in args.set or []:
        key, _, val = pair.partition("=")
        try:
            inv["prefs"][key] = json.loads(val)
        except json.JSONDecodeError:
            inv["prefs"][key] = val
    if args.set:
        save(path, inv)
    print(json.dumps(inv["prefs"], indent=2, ensure_ascii=False))


def cmd_log(args, path):
    inv = load(path)
    used = [u.strip() for u in (args.used or "").split(",") if u.strip()]
    inv["projects"].append({"name": args.name, "date": today(), "verdict": args.verdict, "used": used})
    save(path, inv)
    print(f"logged: {args.name}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", help="inventory path (default: ./makeshift-inventory.json or ~/.makeshift/inventory.json)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("add")
    p.add_argument("--json"); p.add_argument("--kind", choices=sorted(KINDS)); p.add_argument("--name")
    p.add_argument("--can"); p.add_argument("--qty", type=float); p.add_argument("--unit")
    p.add_argument("--level", type=int, choices=[0, 1, 2, 3]); p.add_argument("--category")
    p.add_argument("--location"); p.add_argument("--size"); p.add_argument("--notes")
    p = sub.add_parser("update"); p.add_argument("--id", required=True); p.add_argument("--set", action="append", required=True)
    p = sub.add_parser("remove"); p.add_argument("--id", required=True)
    p = sub.add_parser("list"); p.add_argument("--kind", choices=sorted(KINDS)); p.add_argument("--json", action="store_true")
    p = sub.add_parser("find"); p.add_argument("query")
    p = sub.add_parser("check"); p.add_argument("--needs", required=True)
    p = sub.add_parser("render"); p.add_argument("--out", default="inventory.html")
    p = sub.add_parser("wish"); p.add_argument("--add"); p.add_argument("--done"); p.add_argument("--why"); p.add_argument("--price", type=float)
    p = sub.add_parser("prefs"); p.add_argument("--set", action="append")
    p = sub.add_parser("log"); p.add_argument("--name", required=True); p.add_argument("--verdict", choices=["build", "buy", "hybrid"], required=True); p.add_argument("--used")
    args = ap.parse_args()
    path = find_file(args.file)
    {"init": cmd_init, "add": cmd_add, "update": cmd_update, "remove": cmd_remove, "list": cmd_list,
     "find": cmd_find, "check": cmd_check, "render": cmd_render, "wish": cmd_wish, "log": cmd_log, "prefs": cmd_prefs}[args.cmd](args, path)


if __name__ == "__main__":
    main()
