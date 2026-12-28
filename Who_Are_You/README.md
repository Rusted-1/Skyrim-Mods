# Who Are You?

A character-history mod for Skyrim Special Edition. Before your life in Skyrim starts, you write
who your character is, and every choice gives small bonuses, drawbacks or story hooks:

1. **Bloodline:** an ancestor who bred with a curious creature, or made a pact with one of the
   Nine Divines or a Daedric Prince.
2. **Family tree:** the race of each generation's male and female line, from ancestors down to
   parents. Closer generations count for more.
3. **Childhood:** how you were born, where you were raised, and what you did when you were young.
4. **Five defining moments:** Good, Bad, Good, Bad, Good. Good moments start chains that unlock
   capstone perks as you play. Bad moments are Fears you can overcome and later conquer, or
   permanent injuries.
5. **Attraction and prejudice.**

Every step can be picked by hand or randomized, and there's a "Randomize everything" button.

The whole design is in [`docs/design/Who_Are_You.drawio`](docs/design/Who_Are_You.drawio).
Good chains now level up in three stages: starting moment → milestone → a choice of two perks →
a bigger milestone → a Mastery perk. The undead Mastery powers (Summon the Legion, Summon the
Swarm) are designed in [`docs/design/undead-powers.md`](docs/design/undead-powers.md).
Perks stack: percentages add together, and every effect and summon stays active (summons
ignore Skyrim's summon limit). See `docs/patch/v4-new-chains.md`.
Open it with draw.io / diagrams.net.

**Status (2026-12-27): 1.0.2 release candidate** (`docs/patch/v110-wording.md`, `docs/patch/v111-word-wall-speech.md`). Stages 1 to 9 are complete, the first balance pass is done, and
every test box is ticked. Last step before release: the clean-install test, `notes/release-1.0-testing.md`. The mod page
text: `docs/mod-page.md`.
Every choice in the creator now does something. Every percentage and goal is in `tools/balance.json`,
edited with `docs/Balance_Editor.html` (see `docs/patch/v102-balance-editor.md`). Ideas for later: `docs/design/ideas-for-later.md`.

## Progress
- [x] **Stage 1** – the creator, MCM, journal and start-room pedestals (0.1.16)
- [x] **Stage 2** – bonuses for bloodline, family tree, childhood, attraction and prejudice; the SKSE
      plugin; Spider Call, Raise Bones, Talos' ghost, Drain Knowledge (0.6.2)
- [x] **Stage 3 step 1** – the 12 fears: penalties, kill counting, overcoming, soul-trap block, bandit
      loot cut, MCM testing tools as an install option (0.7.3)
- [x] **Stage 3 step 2** – the Conquered perks' "now" parts; MCM Testing page, add any or all fears
      (0.8.1)
- [x] **Stage 3 step 3** – the 13 Injuries and 2 Losses (spec: `docs/design/stage3-injuries-spec.md`)
  - [x] Part 1: always-on and place-based parts of 12 of them; Falmer conquered at 1.5 m; updated
        descriptions (0.9.1)
  - [x] Part 2: the moment parts (the alchemist's shop, the forge, sun damage, raw meat, the Fus
        mishap, the jump cost, slower spell charging and catching fire, the alchemy disaster) (0.9.2)
- [x] **Stage 4** – the 35 Good chains (spec: `docs/design/stage4-good-chains-spec.md`): milestones, perk
      choices, Mastery perks, custom powers and spells such as Breach of Oblivion and Summon the Legion, and the
      research parts (extra arrows, item weights, over-encumbered travel, Born to smith and more) (0.25.0)
- [x] **Stage 5** – the Conquered perks' "later" parts (spec: `docs/design/stage5-conquered-later-spec.md`; 5a, fleeing and burning, 0.26.0; 5b, kills that make allies, 0.27.1; 5c, friendly animals, 0.28.0; 5d, frostbite venom, 0.29.0; 5e, the Falmer, 0.30.0; all passed) (friendly wolves and bears, fleeing enemies,
      the Dremora spawn, Burning sun, the exploding vampires, Call Pack, stomping spiders and the
      venom bottles)
- [x] **Stage 6** – the last 3 Daedric pacts: Namira, Sheogorath, Vaermina (spec with questions:
      `docs/design/stage6-daedric-pacts-spec.md`; 6a, Namira, 0.31.0; 6b and 6c, Vaermina and Sheogorath, 0.32.0; all passed; 0.33.0 adds a feed key for Namira)
- [x] **Stage 7** – the family tree's unique modifiers: Genetic Soup, Pure Blood, 50-50, Favored, Outlier, How?
      (spec with questions: `docs/design/stage7-family-modifiers-spec.md`; built in 0.34.0, adds Intertwined; passed; 0.35.0 adds notifications)
- [x] **Stage 8** – a new fear, The Thalmor interrogation (`docs/design/stage8-thalmor-fear-spec.md`; passed
      with 0.36.0)
- [x] **Stage 9** – recognizing DLC and other mods' content (`docs/design/stage9-compatibility-spec.md`;
      passed with 0.37.0, testing: `notes/stage9-testing.md`)
- [x] **Balance** – every percentage and goal in `tools/balance.json`, the balance editor, Rusted-1's first pass (0.38.0 to
      0.38.5)
- [ ] **1.0.2** – release candidate built; the clean-install test (`notes/release-1.0-testing.md`) is left

Testing checklists: `notes/leftover-testing.md` (latest), `notes/stage9-testing.md`, `notes/stage8-testing.md`, `notes/stage7-testing.md`, `notes/stage6-testing.md`, `notes/stage5-testing.md`, `notes/stage4-testing.md`, `notes/stage1-testing.md`, `notes/stage2-testing.md`, `notes/stage3-testing.md`.

## How it starts
- **With Alternate Perspective:** a pedestal in AP's start room opens the creator. Separate
  patches place it for the vanilla AP room and for Alternate Perspective Reborn's room.
- **Without AP, or if you leave AP's room unfinished:** a "Who Are You?" journal appears in your
  pack. Reading it opens the creator, which picks up where you left off.
- **MCM > Who Are You?** shows your story. Its testing buttons open the creator and reset your
  story.

## Mods it needs
| Mod | Why |
|---|---|
| SKSE64 | scripts, and the mod's own SKSE plugin |
| Address Library for SKSE Plugins | the SKSE plugin (`WhoAreYou.dll`) finds Skyrim's code with it |
| SkyUI | MCM page |
| UIExtensions | the creator's list menus |
| JContainers SE | reads `options.json` |
| Alternate Perspective (optional) | pedestal start, with `WhoAreYou - Alternate Perspective.esp` |
| Alternate Perspective Reborn (optional) | also install `WhoAreYou - Alternate Perspective Reborn.esp` |

This repo holds only my own work. The two AP patches each contain one placed pedestal, plus the
copy of AP's start-room cell header that any patch placing something in that room must carry.

## Load order
`WhoAreYou.esp` only needs Skyrim.esm. The AP patch goes after `AlternatePerspective.esp`. The
Reborn patch goes after `Alternate Perspective Reborn.esp` and the AP patch. Their master lists
enforce this. All three are ESL-flagged. `WhoAreYou.esp` and the AP patch use file version 1.70, so they
also work on SE 1.5.97. The Reborn patch is 1.71, like Reborn itself. It has to be 1.71, because
it refers to Reborn's low FormIDs (see `docs/patch/v2-reborn-file-version.md`).

## Files
| Path | What |
|---|---|
| `WhoAreYou*.esp` | the plugins, **generated** by `tools/build_plugins.py` (no Creation Kit) |
| `Source/Scripts/WAY_*.psc`, `Scripts/WAY_*.pex` | Papyrus sources and compiled scripts |
| `SKSE/Plugins/WhoAreYou/options.json` | every step and option, **generated** from the draw.io design by `tools/build_options.py` |
| `Plugin/` | the SKSE plugin `WhoAreYou.dll` (C++, faster spellcasting). **GPL-3.0-or-later** (`Plugin/LICENSE.txt`), because it's built with CommonLibSSE-NG; the license covers only this folder |
| `tools/` | the build tools (below); `tools/bonuses.py` is the bonus table, `tools/formids.json` the permanent FormIDs |
| `docs/` | design file, analysis, per-version design notes |
| `notes/stage1-testing.md`, `notes/stage2-testing.md`, `notes/stage3-testing.md` | what to test in game for each stage |
| `FOMOD/Who Are You FOMOD/` | the Vortex installer, unzipped |

## Install
Zip the contents of `FOMOD/Who Are You FOMOD/` (so `fomod/`, `Core/`, `AlternatePerspective/`, `HiddenBonuses/` and
`Reborn/` sit at the top of the zip), then drag the zip into Vortex. The main mod always installs.
The installer then offers two options:
- **Alternate Perspective pedestal**: recommended when `AlternatePerspective.esp` is active.
- **Alternate Perspective Reborn room**: recommended when `Alternate Perspective Reborn.esp` is
  active. It also needs the pedestal option.
- **Active Effects** (pick one): show bonuses under Magic > Active Effects (default), or hide them
  (installs `WhoAreYou - Hidden Bonuses.esp`). Either way they're listed in the MCM's Active bonuses.

For quick tests during development, `tools/Deploy-ToGame.ps1` copies the files straight into
`Data` instead.

## Rebuilding
Run everything from this folder. Paths default to my PC, and each tool takes a parameter to
change them.

1. **Options** (after editing the design):
   `py -I tools/build_options.py "docs/design/Who_Are_You.drawio"`
   Short menu titles and chain requirements are set inside the script, keyed by draw.io cell id.
2. **Plugins:** `py -I tools/build_plugins.py --data "<Skyrim SE>\Data"`. This needs
   AlternatePerspective.esp and Alternate Perspective Reborn.esp in that Data folder. Pedestal
   positions and all FormIDs are constants at the top of the script.
3. **Scripts:** `powershell -ExecutionPolicy Bypass -File tools\Build-Scripts.ps1 -Toolchain "<folder>"`.
   The build uses only a self-contained toolchain folder, never the game:
   - `Papyrus Compiler\`: copied from the Skyrim SE Creation Kit (Steam app 1946180). Only
     install the Creation Kit to copy this out; don't run it.
   - `vanilla-source\Source\Scripts\`: unpacked from the Creation Kit's `Data\Scripts.zip`
     (includes `TESV_Papyrus_Flags.flg`).
   - `skse-source\`: SKSE64 2.2.6's `Data\Scripts\Source`.
   - `jcontainers-source\`: JContainers' `J*.psc`.

   It also needs UIExtensions' script sources, which are only shipped inside `UIExtensions.bsa`.
   Extract them with `py -I tools/bsa_extract.py "<Data>\UIExtensions.bsa" tools\deps .psc`, then
   move `uiextensions.psc`, `uilistmenu.psc` and `uimenubase.psc` into `tools\deps\UIExtensions\`.
   None of these are in this repo because they're other authors' files.
   `tools/stubs/SKI_ConfigBase.psc` is a compile-only stub of SkyUI's MCM base script
   (signatures only, never shipped).
   Before packaging, run `py -I tools/simulate_creator.py`, an offline test of the creator's
   logic against `options.json`, and `py -I tools/check_balance.py`, which finds any percentage or goal
   typed into a text instead of taken from `tools/balance.json`.
   **Balance:** to change numbers, edit `tools/balance.json` (or use `docs/Balance_Editor.html` and paste the
   changes), then build steps 1 to 3 again; `py -I tools/build_balance_page.py` remakes the editor page.
   `tools/build_plugins.py` also writes `Source/Scripts/WAY_Balance.psc`, so build the scripts after the plugins.
4. **SKSE plugin:** `powershell -ExecutionPolicy Bypass -File Plugin\Build-Plugin.ps1`. Needs Visual
   Studio 2026 with C++ and vcpkg in `..\..\Tools\vcpkg` (relative to `Plugin\`). The first run
   clones CommonLibSSE-NG (alandtse/CommonLibVR, branch `ng`, pinned commit) into `Plugin\extern\`.
   Output: `Plugin\build\Release\WhoAreYou.dll`. How it works: `docs/design/casting-speed-plugin.md`.
5. **Testing:** build the FOMOD zip (`tools/package.py <version>` in my project layout) and install it through Vortex. `tools\Deploy-ToGame.ps1`
   (copying straight into Data) is retired: don't write into the game folder.

## Untested / known gaps
- First in-game test (0.1.3): creator works; details text ran off screen and had random capitals. Fixed in 0.1.4 (`docs/patch/v5-text-display.md`); recheck pending.
- MCM story page: questions and answers overlapped, and a "None" answer showed blank. Fixed in 0.1.5 (`docs/patch/v6-mcm-layout.md`); recheck pending.
- Option details: every description line was selectable. Now a Skyrim pop-up with only "Choose this" / "Back" buttons (0.1.6, `docs/patch/v7-details-popup.md`); needs a new game, SSEEdit check and in-game test.
- Attraction/prejudice options showed the design note instead of player text. Each option now says what it does; a single race gets doubled numbers (0.1.7 had it reversed, fixed in 0.1.8) (0.1.7, `docs/patch/v8-attraction-prejudice-text.md`).
- MCM: highlight a choice to see if its bonuses are active; select it for the full description; new "Active bonuses" list. Only 3 test bonuses exist in Stage 1 (0.1.9, `docs/patch/v9-mcm-effects.md`).
- SSEEdit Check for Errors: all three plugins clean (Reborn patch rechecked after the 0.1.1 fix).
- Not yet run in game: creator flow, pedestal, journal hand-off, MCM, test bonuses.
- Second in-game test: option names in capitals, selectable headers/questions, text off screen. Full menu audit + automated display check in 0.1.11 (`docs/patch/v10-menu-audit.md`); recheck PASSED in game (2026-12-05), pedestal facing confirmed.
- Third in-game test: most of Stage 1 passed. 0.1.12 adds step title entries, shows every bonus as an ability (Active Effects), and says "past" instead of "story" (`docs/patch/v11-step-titles-abilities.md`). The creator's text-slot pop-ups showed "[...]"; 0.1.13 replaces them with fixed-text pop-ups plus a plain description box (`docs/patch/v12-fixed-popups.md`).
- 0.1.13 pop-ups passed in game. Kynareth/Arkay test abilities were invisible under Active Effects (vanilla effects flagged Hide in UI); 0.1.14 uses the mod's own visible effects (`docs/patch/v13-visible-effects.md`).
- Reborn room pedestal: Rusted-1's in-game spot (0.1.10), turned 180° in 0.1.11. The vanilla AP room pedestal is still
  a calculated estimate beside the player spawn.
- Stage 2 step 1 (0.2.0): abilities only. Perk, script, casting-speed and power parts of a choice
  show as "Partly active" / "Not active yet" in the MCM until later steps.
- If Gate to Sovngarde Edition is used **without** Reborn, the AP patch's copy of the start-room
  cell header would undo Gate to Sovngarde's changes to that header.
