# v0.1.0 – Stage 1 design (the frame)

## Build plan (all stages)
0. Turn the diagram into data (done for menu text: `options.json`)
1. **Frame:** creator, journal, pedestal, MCM, test bonuses ← this version
2. Simple bonuses: bloodline, races + family-tree formula, homeland, birth, youth
3. Tracking: kill counters, stat milestones, Fear → overcome → conquered
4. Good chains + capstone choice pop-ups
5. Hard features: custom powers/summons, Sheogorath, SKSE-level effects
6. Balance, FOMOD, release

## Data-driven creator
`SKSE/Plugins/WhoAreYou/options.json` (read with JContainers) holds:
- `steps`: 19 steps (bloodline, 8 family-tree slots, birth, homeland, youth, moments 1–5,
  attraction, prejudice), each naming an option list.
- `lists`: options with `id`, `name`, `desc` (diagram text), optional `group` (sub-menu),
  `requires` (a chain follow-up needs that option picked in an earlier step), `kind`
  (fear / injury / loss) and `effects`.

Effect types so far:
- `spell`: adds an ability; form given as `"__formData|WhoAreYou.esp|0x801"`
- `perk`: adds a perk
- `av`: raises a base actor value

Unknown types are ignored, so later stages can add types without breaking saves.

Assumptions, both easy to change in JSON:
- The bloodline is a single pick.
- The family tree is 8 picks: male and female line × 4 generations.

## Menus (UIExtensions UIListMenu, max 128 entries)
- **Step menu:** header, current choice, options (grouped), "Pick one at random", "Randomize
  everything", "Go to the summary" (once everything is answered), "Back".
- **Picking an option** opens a second menu showing its wrapped description, with "Choose this"
  or "Back to the list".
- **Summary:** every step (select one to change it), Confirm (asks yes/no), Randomize everything,
  Start over, Back.
- Esc closes the creator and keeps the choices. Defining moments can't repeat. Later picks that
  stop being valid are dropped.

## Plugins (generated, fixed FormIDs)
| Plugin | Contents |
|---|---|
| `WhoAreYou.esp` (ESL, master Skyrim.esm) | GLOB `WAY_StoryWritten` 0x800, SPEL `WAY_TestNordFrost` 0x801 (AbResistFrost 3), BOOK `WAY_JournalBook` 0x802 (script WAY_Journal), QUST `WAY_CreatorQuest` 0x803 (WAY_Creator), ACTI `WAY_PedestalActivator` 0x804 (WAY_Pedestal, RuinsBookPedestal.nif), QUST `WAY_MCMQuest` 0x805 (WAY_MCM + player alias with SKI_PlayerLoadGameAlias) |
| `WhoAreYou - Alternate Perspective.esp` (ESL) | APStartCell header copy + pedestal REFR 0x800 |
| `WhoAreYou - Alternate Perspective Reborn.esp` (ESL) | Reborn's APStartCell header copy + override of that REFR with Reborn coordinates |

Both quests are Start Game Enabled + Run Once (same DNAM flags as SkyUI's quests).

## Scripts
- `WAY_Creator` (quest):
  - Watches the start of the game. In AP's start room with the patch installed, it waits for
    the pedestal. Otherwise, once fighting controls are enabled (not during the Helgen cart),
    it gives the journal.
  - Runs the wizard and applies effects.
  - Keeps an undo log for the MCM reset.
- `WAY_Pedestal` (activator): opens the creator.
- `WAY_Journal` (book): `OnRead` closes menus, then opens the creator.
- `WAY_MCM` (SkyUI): story summary page, "Open the creator" (on menu close), "Reset my story".

## Verification done
- All four scripts compile.
- The generated plugins were read back with a separate parser: every record, every script
  property and all FormIDs resolve.
- The copied cell headers are byte-identical to AP's and Reborn's.

In-game test pending.
