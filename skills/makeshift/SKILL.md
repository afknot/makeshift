---
name: makeshift
description: Keeps a personal inventory of the user's tools, materials, consumables, skills and workspace access for DIY, crafts, woodworking, sewing, electronics, 3D printing, repair and art, and uses it to decide build vs buy. Use when the user has an idea for something to make or own ("I want a...", "could I make...", "should I build or buy", "MacGyver it"), asks what they can make from what they have, or wants to add, update or review their tools, supplies and skills.
---

# Makeshift

The user has an idea for a thing. Your job is to say, fast and honestly, whether they should **buy it, build it, or do a hybrid** (buy something close, then modify it), based on what they *actually own and can do*. The inventory makes that answer personal. Without one, the advice is just generic DIY advice.

Three branches. Work out which one the request is, then follow it:

- **Make-or-buy**: an idea for an object, fix or gift. This is the everyday branch.
- **Inventory**: add, remove, update or review tools, supplies, skills or spaces.
- **Scrounge**: "what can I make with what I have", or "build it with nothing new" (*MacGyver mode*).

## The inventory file

One JSON file is the single source of truth. Look for it in this order and use the first one you find:
1. A path the user gives.
2. `makeshift-inventory.json` in the working directory.
3. `~/.makeshift/inventory.json`.

If none exists, create it at `~/.makeshift/inventory.json` with `python scripts/inventory.py init`. Where there is no filesystem (claude.ai chat), keep the inventory as a JSON block the user saves, and ask them to paste it back next time. The schema, the capability vocabulary and the intake methods are in `references/inventory-schema.md`. Read it before you write to the file.

All reads and writes go through `scripts/inventory.py` (run it with `--help`). It keeps the file valid, sets the `added` and `updated` dates, and matches by **capability**: a project needs "cut curves in plywood", and a jigsaw, coping saw, scroll saw or laser cutter all satisfy that.

## Make-or-buy

1. **Frame the idea.** Get what it is, what it is for, rough size, how good it needs to be, and the deadline. Ask at most one question, and only if the answer would change the verdict. Otherwise state your assumption and go.
2. **Break it down.** List the requirements: materials (with quantities), capabilities (`cut-wood-straight`, `solder`, `sew-machine`...), skills with a minimum level, and any space (spray booth, outdoor, a makerspace's laser).
3. **Check them against the inventory**: `python scripts/inventory.py check --needs needs.json`. It returns `have`, `substitute` (something that covers the capability less well) and `missing` for each requirement. Then add judgement the script cannot make: makeshift substitutions (`references/substitutions.md`), offcuts and scrap the user has listed, and the skill stretch.
4. **Price both paths.** Search the web for current buy options when you can (two or three real products across price tiers, with links). Cost the build: missing materials + consumables used + any tool you would have to buy. Count a new tool at full price, but say what else it unlocks. With no web access, estimate, and label prices `est.`
5. **Decide** with the rubric in `references/make-or-buy.md`: cost, time, skill fit, quality and safety, customization, and the user's `prefs.enjoys_building` weighting. Some categories always lean buy, or need a certified part (mains wiring, load-bearing, child or food contact, pressure, fire). That rubric lists them.
6. **Answer pantry-style**: put the verdict first and the detail behind it. Use the output format in `references/make-or-buy.md`. The first three lines must tell the user what to do without scrolling.
7. **Offer the follow-ups.** Add bought items to the inventory once they arrive. Put any missing tool on the wishlist (`wish --add`). After the build, log the project (`log`) and raise or add any skill it taught.

Done when the user has a verdict, both paths are costed, and every requirement is marked have / substitute / missing.

## Inventory

Capture fast first, tidy later. The user can paste a brain dump, a photo of a pegboard, shelf or drawer, an order history or receipt, or ask you to walk them room by room. Turn whatever they give into entries, confirm only what you are unsure of (a brand, a size, a skill level), then `add`. Keep unknown details as `null` rather than guessing. When something new arrives that was on the wishlist, clear it with `wish --done`.

For a review, run `python scripts/inventory.py render --out inventory.html`. It writes a searchable page with skills and the most-used tools up top, and consumables running low flagged. Call out gaps worth closing, ranked by how many of their past or wishlisted projects each gap blocks.

## Scrounge

Run `python scripts/inventory.py list --json`. Then propose 3 to 5 projects the user can start today with zero purchases, matched to their skills and `prefs.interests`. In *MacGyver mode* for a specific idea, you must use only what is on hand. Lean on `references/substitutions.md`, and say plainly what the makeshift version gives up compared with the real thing.

## Honesty rules
- Recommend buying when buying is the better answer. A bad build costs more than the store price.
- Mark every price as `live` (searched today) or `est.`, and every inventory claim as `listed` or `assumed`.
- A safety category in the rubric overrides cost and enjoyment.
