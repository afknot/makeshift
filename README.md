# Makeshift

**Reuse it, build it, or buy it, based on what you actually own.**

Makeshift is an agent skill for people who make things: woodworking, sewing, electronics, 3D printing, repair, crafts, art. It keeps an inventory of your tools, supplies, skills and workspace access. When you get an idea, it shows you what you can already make, repurpose or reuse first, and then tells you straight away whether to build it, buy it, or buy something close and modify it.

## Install

```bash
npx skills add afknot/makeshift
```

Or as a Claude Code plugin:

```
/plugin marketplace add afknot/makeshift
/plugin install makeshift@makeshift
```

Then ask:

> I want a raised planter box for my balcony. Buy or make?

## What you can ask for

| Ask | You get |
| --- | --- |
| "I want a ... should I build or buy?" | A verdict up front, the cost and time for both paths, a shopping list of only what you're missing, and buy options |
| "Add these to my inventory: ..." | Your brain dump, photo or receipt turned into inventory entries |
| "What can I make with what I've got?" | 3 to 5 projects you can start today with no shopping |
| "MacGyver it" | The idea built only from what's on hand, with what the makeshift version gives up |
| "Show me my inventory" | A searchable page, with skills and most-used tools first |

## How it works

1. **Inventory** your tools, materials, consumables, skills (rated 0 to 3) and spaces you can use, including a library or makerspace. Tools are tagged by what they can do, so a coping saw counts when a project needs curved cuts.
2. **Reuse first.** Check whether something you own, or would throw away, can do the job as it is or repurposed, before planning a build or a purchase.
3. **Break the idea down** into what it needs, and check each item: have, substitute or missing.
4. **Price both paths.** Buy prices are searched live when possible. Estimated prices are labelled as estimates.
5. **Decide** on cost, time, skill fit, quality, how custom it needs to be, and how much you enjoy building.
6. **Update** the inventory as you buy, build and learn.

Your inventory is one JSON file at `~/.makeshift/inventory.json`, or `makeshift-inventory.json` in your project folder. Only you have it.

## What it won't do

- **Skip safety.** Mains wiring, load-bearing builds, children's products, anything touching food, and battery packs lean toward buying, or building around a certified part. This beats cost and enjoyment every time.
- **Guess at your stuff.** Anything not in your inventory is marked as an assumption.
- **Push building for its own sake.** If buying is cheaper and better, it says so.

## Who made this

Alex Robinson. Also see [Twinzies](https://github.com/afknot/twinzies).

MIT License.
