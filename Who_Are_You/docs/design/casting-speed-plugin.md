# Plan: the casting-speed SKSE plugin

Status: **DONE: 0.5.0 passed in game 2026-12-05** (`Stage2_Testing.md`, "Faster
spellcasting"). Rusted-1 installed Visual Studio Community 2026 with C++ instead of the Build Tools in
section 4. The library is CommonLibSSE-NG (GPL-3.0). Rusted-1 approved the hook in section 3a on
2026-12-05. Build: `powershell -ExecutionPolicy Bypass -File Plugin\Build-Plugin.ps1`.

## 1. What it does
Two choices make the player cast faster:

| Choice | Bonus |
|---|---|
| Bloodline: **Hagraven** | spells cast 5% faster |
| Youth: **Inspired by a wizard** | spells cast 2% faster |

They add up like the rest of the mod (both = 7%). Only the **player** is affected.

Proposed scope (change any of it):
- **Counts:** every spell you cast from your hands, including concentration spells' start-up and ritual spells.
- **Doesn't count:** shouts, powers, scrolls and staffs. They're not "spellcasting", and shouts
  already have their own Dragon Priest bonus.
- **"5% faster"** = the hands charge up in 5% less time. A 1-second cast takes 0.95 s.

## 2. Why it needs a plugin
SKSE's script functions can change a spell's cast time, but only on the spell itself. Every NPC who
casts it would speed up too, and it would have to be redone for every spell, including modded ones,
on every load. Skyrim has no "casting speed" stat or perk entry point. A plugin can speed up only
the player's own casting, for every spell, without touching the spell records.

## 3. How it works
- Written in C++ with **CommonLibSSE-NG**, the standard open-source library most SKSE plugins use.
  One DLL works on Skyrim 1.5.97 and on Anniversary Edition (Rusted-1's game: 1.6.1170).
- While the player's hands charge a spell, the plugin makes the charge timer run (1 + bonus) times
  as fast. NPCs' casting isn't touched.
- The creator tells the plugin the bonus through a small script function (`WAY_Native.SetCastSpeed`)
  when the story is written, on every save load, and on Reset my story. Everything else about the
  bonus stays in `Tools/bonuses.py` like the rest.
- **If the DLL is missing or fails to load,** nothing breaks. The creator checks for it, and the MCM
  keeps saying "Partly active" for those two choices.
- Research comes first: I find the exact place in Skyrim's code to hook by reading
  CommonLibSSE-NG and open-source plugins that already change casting, and confirm it against the
  Address Library IDs for both game versions. I'll report what I found before writing the plugin.
  If there's no clean way to do it, I'll tell you rather than ship something fragile.

## 3a. Research result (2026-12-05)
**Hook:** `ActorMagicCaster::SetCastingTimerForCharge`, slot 20 (0x14) of the `ActorMagicCaster`
virtual table. Skyrim calls it once each time a hand starts charging a spell. It sets
`castingTimer`, the seconds left until the spell is ready, and the game counts that down. The plugin
lets Skyrim's own code run first and then, **only when the caster is the player**, divides
`castingTimer` by (1 + bonus). With Hagraven, a 2.0 s charge becomes 2.0 / 1.05 = 1.905 s.

Filters, so the plugin only speeds up hand-cast spells: the caster's actor is the player, the source
is the left or right hand, and the item is a spell (`SpellType::kSpell`). So shouts, powers, scrolls
and staffs are left alone.

Why this one:
- **Player only, by design.** The caster object knows its own actor, so there's no guessing.
  The other option, replacing `SpellItem::GetChargeTime` like Controlled-Casting does, can't see who
  is casting. It guesses "the player, if the player has this spell equipped", so an NPC casting the
  same spell at that moment would speed up too.
- **Proven.** Two released perk overhauls hook exactly this function the same way:
  - Exit-9B's **Constellations** (MIT): same slot 20 vtable hook, divides `castingTimer` for staffs.
  - SeaSparrowOG's **Armillary** (Apache-2.0): same function, entered by a different route, notes
    that it exists in 1.6.1170, and sets `castingTimer` to its own charge time.
- **No byte patching.** A vtable swap replaces one pointer in a table. It doesn't rewrite Skyrim's
  machine code, and needs no byte patterns that can change between versions. The table's address
  comes from Address Library (SE ID 257613, AE ID 205828). SkyrimSE.exe on disk is never touched.

Known limits:
- The **hand animation** isn't sped up. The spell becomes ready sooner, and the charge animation
  finishes or loops as usual, the same as other "faster casting" mods. At 5-7% it's hard to see.
- If another mod also changes `castingTimer` in this function (Armillary does, Constellations does
  for staffs), the two stack in whatever order they load. Both are perk overhauls, so that's fine.

Confidence: **high** that this is the right place and that it's safe; it's the same hook released
mods use. The one thing only the game can confirm is the feel and timing, which is test step 6.

## 4. What gets installed, where, and how to remove it
Nothing goes into the Skyrim folder, Vortex, or `Documents\My Games`.

| What | Why | Where | Size | Remove with |
|---|---|---|---|---|
| **Visual Studio 2022 Build Tools**, "Desktop development with C++" (MSVC compiler, Windows SDK, CMake, Ninja) | the C++ compiler, and the tools that drive it | `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools` (Microsoft's default) | about 7-9 GB | Visual Studio Installer → Uninstall, or Windows Settings → Apps |
| **vcpkg** | downloads and builds CommonLibSSE-NG and its libraries | `C:\My very own mods\Skyrim_Mods\Tools\vcpkg` (personal mods folder) | about 1-2 GB once built | delete the folder |
| Git | already installed | – | – | – |

- **Total:** about 10 GB. C: has about 1,500 GB free.
- **Cost:** the Build Tools are free for individual developers, under the Visual Studio Community license.
- **Who installs:** the Build Tools installer needs administrator rights (a Windows UAC prompt), so
  **you run that one**. I'll give you the exact command, or you can use Microsoft's installer and tick
  one workload. I can set up vcpkg myself inside the personal mods folder; it needs no admin rights.

## 5. Where the plugin goes
- **Source:** `Who_Are_You\Plugin\` (CMake project). **Build output:** `Who_Are_You\Plugin\build\`.
- **Package:** the DLL goes into the FOMOD as `Core\SKSE\Plugins\WhoAreYou.dll`, and you install the
  zip through Vortex as usual. I never copy it into the game.
- **Log file:** like every SKSE plugin, it writes `WhoAreYou.log` into SKSE's log folder
  (`Documents\My Games\Skyrim Special Edition\SKSE\`) **when the game runs it**. That's the game
  writing its own log, not me. I'll only read it if you ask me to check something.
- **New requirement for users:** Address Library for SKSE Plugins. You already have it; the FOMOD
  and README will list it.

## 6. Steps
- [x] 1. **You:** install the C++ tools (you installed Visual Studio Community 2026). **Me:** set up
  vcpkg in `Tools\vcpkg`, and check that a tiny "hello" plugin builds.
- [x] 2. Research the hook (section 3a) and report back. Hook approved 2026-12-05.
- [x] 3. Write the plugin and the `WAY_Native` script function. Add the bonus to `bonuses.py`, the
  creator, and the MCM status.
- [x] 4. Checks without the game: it builds clean (one DLL for SE and AE), the checker knows the new
  bonus, and the package contains the DLL.
- [x] 5. Build 0.5.0, push to GitHub, write a test checklist (`Stage2_Testing.md`, "Faster
  spellcasting").
- [x] 6. **You:** test in game (passed 2026-12-05). Check the log says the plugin loaded, that your spells' charge times
  drop by the bonus (one log line per cast), and that an NPC mage casts at normal speed.

## 7. Risks
- A Skyrim update can break any SKSE plugin until it's rebuilt. Address Library limits that, and
  so does sticking with your current version, 1.6.1170.
- If the hook is wrong, the worst case is no speed-up, or (rarely) a crash when casting. That's
  why section 3's research step and the in-game test with the log come before any release.
