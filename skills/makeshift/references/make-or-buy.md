# Make-or-buy rubric and output

## Score each factor

For every factor, note which path it favours and how strongly. Do not add up a number. Weigh the factors and say which ones decided it.

| factor | favours **build** when | favours **buy** when |
|---|---|---|
| **Cost** | missing materials + consumables + new tools < cheapest decent buy option | the build costs more, or one new tool eats the saving and they'd never use it again |
| **Time** | build fits before the deadline with margin | deadline is tight, or the build would take more than ~3x the time of shopping |
| **Skill fit** | every needed skill is at the required level, or one step above (a good stretch) | two or more skills are missing, or the stretch is in a high-consequence step |
| **Have-rate** | most requirements are `have` or `substitute` | many items are `missing` |
| **Quality** | handmade quality meets the need, or beats the store version | it needs precision, durability or finish their tools can't reach |
| **Customization** | the exact size, fit, color or function isn't sold | something off the shelf already fits well |
| **Enjoyment** | `prefs.enjoys_building` is high, or they asked to make it | low, or they framed it as "I need a..." |
| **Reuse** | a tool they'd buy unlocks wishlist items or interests | the purchase is a one-off |

**Reuse and Repurpose** are rungs above Build: check them first (see SKILL.md). They score like Build, minus the shopping, and they get extra credit for keeping things out of the bin. **Hybrid** often wins too. Buy the hard part (motor, hardware, base furniture, electronics module, blank) and do the custom part yourself. Always look for one.

## Safety categories: lean buy, or use certified parts

Unless the user has shown matching skill (level 3) and the right setup, recommend buying the item, or building only around a certified component (UL-listed, rated hardware, food-safe certified):
- Mains-voltage (120/240 V) wiring, chargers, heaters, anything that stays plugged in unattended
- Load-bearing or overhead: shelving for heavy loads, lofts, swings, ladders, anything a person sits, climbs or sleeps on, ceiling mounts
- Products for babies or small children (choking, lead paint, cribs, car seats: always buy certified)
- Food or drink contact (finishes, resins, 3D-printed plastics), and pressure vessels, gas or fuel
- Helmets, PPE, climbing or vehicle safety parts
- Lithium battery packs built from cells

State the hazard in one line and give the safe route. This overrides cost and enjoyment.

## Output format (pantry order)

```
**Verdict: Repurpose** (or Reuse / Build / Hybrid / Buy). One sentence on why.
Build ≈ $X + Y hrs · Buy from $A (link) · You have N of M things needed.

**What you'd do**: 3 to 6 numbered steps at a glance.

**Reuse first**: 1 or 2 ideas that use what they own or would throw away, including one unexpected idea, and the skill each idea grows. Leave this out only when the verdict is Reuse or Repurpose and these ideas are already the plan.

**Shopping list** (only what's missing)
- item, qty, est./live price, where to get it. Mark tool purchases with what else they unlock.

**From your inventory**: what you'll use. Name substitutes and the tradeoff each one brings.

<details> Buy options: 2 to 3 products across tiers, with price, link and one-line fit note.
<details> Skill notes: any stretch step, and a tip or tutorial to look up first.
<details> Assumptions: dimensions, quality bar, prices marked est.
```

In plain chat, replace `<details>` with short headed sections after the main block. Keep the top block to about 8 lines.

## Requirements file for `check`

```json
{ "needs": [
  { "type": "capability", "can": "cut-wood-curve" },
  { "type": "material", "name": "3/4 plywood", "qty": 1, "unit": "sheet" },
  { "type": "consumable", "name": "wood glue" },
  { "type": "skill", "can": "sew-machine", "level": 2 }
] }
```
