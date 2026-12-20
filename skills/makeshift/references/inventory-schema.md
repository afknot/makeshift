# Inventory schema

One JSON object. Example: `assets/inventory-example.json`.

```json
{
  "version": 1,
  "prefs": {
    "enjoys_building": 0.6,
    "interests": ["woodworking", "home decor"],
    "budget_note": "happy to spend on tools that get reused",
    "units": "imperial",
    "cad": "claude"
  },
  "spaces": [ { "id": "garage", "name": "Garage bench", "notes": "no dust collection", "can": ["outdoor-finish"] } ],
  "tools": [ ... ],
  "materials": [ ... ],
  "consumables": [ ... ],
  "skills": [ ... ],
  "wishlist": [ { "name": "Pocket-hole jig", "why": "cabinet doors", "est_price": 40 } ],
  "projects": [ { "name": "Floating shelf", "date": "2026-11-02", "verdict": "build", "used": ["t-drill"] } ]
}
```

`prefs.cad` says how the user gets 3D models: `claude` (Claude writes OpenSCAD for them), `self` (they model their own), or `download` (they print others' files). `prefs.enjoys_building` runs from 0 to 1. At 0 the user only wants the result. At 1 the making is the point. If it is unknown, ask once and store the answer with `inventory.py prefs --set enjoys_building=0.7`.

## Entries

Every tool, material, consumable and skill has:

| field | meaning |
|---|---|
| `id` | short, stable. The script makes one from the name if you leave it out |
| `name` | what the user calls it |
| `category` | one of the domains below |
| `can` | capability tags (tools, spaces) |
| `qty` | number, plus `unit` for materials and consumables (`"ft"`, `"sheet"`, `"oz"`) |
| `size` | free text: `"3/4 in x 2x4 ft"`, `"M3"`, `"1.75 mm"` |
| `location` | where it lives: `"garage pegboard"` |
| `condition` | `good`, `worn`, `needs-repair` |
| `low` | consumables only: true when running out |
| `notes` | anything else (brand, blade types owned, power source) |
| `access` | `own` (default), `borrow` (friend, library), `makerspace` |

Skills use `level` instead of `qty`: 0 = never tried, 1 = done it once or twice, 2 = comfortable, 3 = confident with hard jobs. They also carry `can` tags, so a skill can satisfy a capability the same way a tool does. Example: `{ "name": "Hand sewing", "level": 2, "can": ["sew-hand"] }`.

## Domains (`category`)
`woodworking`, `metalworking`, `electronics`, `sewing-textiles`, `3d-printing`, `laser-cnc`, `painting-finishing`, `paper-craft`, `ceramics-clay`, `jewelry`, `leather`, `plumbing`, `electrical-home`, `automotive`, `general-hand`, `measuring`, `fastening`, `adhesives`, `safety-ppe`, `art-supplies`, `other`.

## Capability vocabulary (`can`)

Capabilities are verbs, so substitutes match. Prefer these tags and add new ones only when nothing fits. Use `verb-object`, and add a qualifier only when it matters.

- **Cut**: `cut-wood-straight`, `cut-wood-curve`, `cut-wood-rip`, `cut-sheet-goods`, `cut-metal`, `cut-metal-sheet`, `cut-plastic`, `cut-fabric`, `cut-paper`, `cut-tile`, `cut-pipe`
- **Shape**: `drill-wood`, `drill-metal`, `drill-masonry`, `drive-screws`, `rout-edge`, `rout-groove`, `sand`, `plane`, `carve`, `turn-lathe`, `file-shape`, `bend-metal`, `grind`
- **Join**: `clamp`, `glue-wood`, `glue-general`, `nail`, `staple`, `rivet`, `pocket-hole`, `dowel`, `weld`, `braze`, `solder`, `crimp`, `sew-hand`, `sew-machine`, `serge`, `embroider`
- **Make**: `print-3d`, `cut-laser`, `engrave-laser`, `cut-vinyl`, `mill-cnc`, `cast-resin`, `mold-silicone`, `fire-kiln`, `throw-pottery`, `heat-shrink`, `heat-gun`, `bind-books`, `plate-electro`, `clean-ultrasonic`, `repair-watch`
- **Finish**: `paint-brush`, `paint-spray`, `stain`, `seal-finish`, `dye-fabric`, `print-screen`
- **Measure and electrical**: `measure-length`, `measure-precise`, `measure-angle`, `mark-layout`, `check-level`, `measure-electrical`, `measure-signal`, `program-microcontroller`, `wire-low-voltage`
- **Space**: `outdoor-finish`, `ventilated`, `large-assembly`, `messy-ok`

## Fast intake methods
- **Brain dump**: the user types or dictates whatever comes to mind. You parse it into entries and list your guesses for them to correct in one pass.
- **Photo**: the user shares photos of a pegboard, toolbox drawer, fabric stash or craft shelf. List what you can identify, with confidence, and ask only about the unclear items.
- **Order history or receipts**: paste from a store account. Keep the tools and lasting supplies, and skip what was already used up.
- **Room walk**: go one area at a time (garage, junk drawer, craft closet, kitchen, under the sink). Ask "what's in there?", then follow up on the usual gaps (clamps? measuring? glue? PPE?).
- **Skills quiz**: name 8 to 12 common skills across their interests and ask for a 0 to 3 rating each. Keep it to one message.

Add in batches with `inventory.py add --json batch.json`. A whole closet is one call.
