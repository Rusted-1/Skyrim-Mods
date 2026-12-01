# 01 – Review of the draw.io design (2026-11-30)

The first review of `docs/design/Who_Are_You.drawio`: about 360 boxes and 150 connections.

## Flow found in the diagram
Bloodline (creature / Divine pact / Daedric pact) → family tree (Ancestors → Great-grandparents
→ Grandparents → Parents, male and female lines, +1 to +4 "power percentage") → race-mix unique
modifiers (Pure Blood, 50-50, Favored, Genetic Soup, Outlier, How?) → how born → where raised →
what you did when young → defining moments 1–5 (Good / Bad / Good / Bad / Good) → attraction →
prejudice.

- **Good moments** start chains: a starting bonus, then a milestone (kill X, brew X…), then a
  choice of two capstones.
- **Bad moments** are either Fears (overcome by killing N, conquered by killing more) or
  permanent injuries.
- Some chains cross between Good and Bad:
  - Foxy → Foxy passes away → Foxy's spirit
  - Lost in a Dwemer factory → The Dwemer trap → Mechanical defenders

## Issues raised, and what was decided
| Issue | Outcome |
|---|---|
| Capstones far stronger than the 3–5% early bonuses | Rusted-1 rebalanced most to 25–30% (+500 carry weight → +50, etc.). Instant-kill 7% → 2% |
| "+N to power percentage" undefined | Decided: plain addition. A 3% bonus with +1 becomes 4% |
| Pure Blood vs Favored both +6 | Pure Blood raised to +8 |
| Race boxes disagreed (Orsimer 3/5%, Bosmer −/+3%) | Fixed |
| Mechanical Defenders level tiers had gaps/overlaps | Fixed. Last tier is "66+" |
| Unfinished Dwemer box | Finished |
| Permanent injuries have no upside | Kept permanent for now. Rusted-1 will add recovery later after careful balancing |
| Chosen or rolled? | The player chooses every step. There's also a Randomize Everything button |
| Spelling | 144 boxes corrected (daedra, Thu'um, atronach, smithing, their/than…) |

## Skyrim persuasion, for "X% easier to persuade" bonuses
Speech checks are pass/fail against a Speech threshold set per dialogue line. They come in
difficulty tiers, roughly 10/25/50/75/100. The vanilla Persuasion perk scales the requirement
down by 30%. Intimidation depends mostly on level and strength compared with the NPC. Bribery
costs gold. So the mod's bonuses use the same perk entry points as the vanilla Persuasion and
Intimidation perks, limited by conditions where needed (opposite sex, vampires…).

## How hard each effect type is
- **Easy (perk entry points):** most % bonuses.
- **Moderate (Papyrus):** stat-based milestones (potions brewed, word walls, dungeons cleared,
  ingredients) and kill counters by type.
- **Hard (SKSE or heavy scripting):** Sheogorath teleport, vomit-poison explosions, 2-for-1
  arrows, chain-raising undead, fall-damage resist.
