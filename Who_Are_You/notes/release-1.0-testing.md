# Who Are You? 1.0.2 – the clean-install test

Install it the way someone downloading it would: a fresh Vortex profile, the zip, the installer, a new game. About
20 minutes. Your main profile and saves stay as they are.

**What 1.0.0 changes from 0.38.5** (`docs/patch/v108-release-1.0.md`):
- Watching the fighters no longer promises faster drawing (Rusted-1: "Remove the phrase"); One with the snow says its
  frost spells drain **20%** more stamina (Rusted-1: "Text says 20%").
- No option says "Partly active ... the rest arrive in a later version" any more: the 33 Good moments that still said
  so have all been whole since Stage 4.
- The Your Story page's last section is called **The creator** (it was "Testing", but every player can reset).
- The installer: the Alternate Perspective patches can only be ticked when Alternate Perspective (and Reborn) are
  installed, and a warning page appears if SkyUI or UIExtensions is missing. Its descriptions are up to date.
- WhoAreYou.dll says 1.0.2 in `WhoAreYou.log`.

**What 1.0.2 adds** (`docs/patch/v111-word-wall-speech.md`): Reading the dragon tongue's starting bonus gives 5% of a
Speech level for every Word of Power you learn from a wall; its first perk gives 25% instead. Test it with section E.

**What 1.0.1 changes from 1.0.0** (`docs/patch/v110-wording.md`): only wording. The creator's descriptions and the
perk choice pop-ups now say what the abilities do, and Pockets and Pouches' light items have an Active Effects line.

## A. Installing
- [ ] In Vortex, make a new profile copied from your main one (Profiles > your profile > Duplicate), and switch to it.
- [ ] Install `Outputs\Who Are You 1.0.2.zip` (drag it into Vortex). If an older Who Are You? is installed in this
      profile, remove it first so the installer runs fresh.
- [ ] The installer's pages: Alternate Perspective (the pedestal is pre-ticked as recommended, Reborn's room too if
      you have Reborn), Active Effects, Breach of Oblivion (Automatic), Testing tools (No testing tools). No
      "Missing requirements" page (you have SkyUI and UIExtensions).
- [ ] Hover each option: the descriptions read well and say nothing about "stages" or "test builds".
- [ ] Deploy. No missing-master warnings for the Who Are You plugins.

## B. A new game
- [ ] Start a new game. `WhoAreYou.log` says "Who Are You? plugin 1.0.2 loading".
- [ ] The pedestal in Alternate Perspective's start room opens the creator.
- [ ] Watching the fighters' description: "...often won. Melee weapons swing 10% faster. You also move 5% faster in
      combat."
- [ ] One with the snow's: "...deal 20% more damage and drain 20% more stamina...".
- [ ] Talos' says "...a 10% chance to call a friendly Nord ghost warrior in Ancient Nord armor...", and Breton in the
      family tree says "+2% magic resistance."
- [ ] Write a story (any choices, or Randomize everything) and confirm it.

## C. The MCM, as a downloader sees it
- [ ] Pages: only **Your Story** and **Good moments** (no Testing pages).
- [ ] Your Story: hovering any of your choices never says "Partly active" or "later version".
- [ ] The last section is **The creator**, with "Reset my story". Its help text explains what it does.
- [ ] With Namira's pact in your story: the **Namira's pact** section shows (Feed with / Feed key).
- [ ] Good moments: your three moments, their goals, and Settings (Choice pop-up, the two Breach of Oblivion rows).

## D. Save and load
- [ ] Save, quit to the desktop, start the game again, load: your bonuses, counts and goals are still there.

## E. Reading the dragon tongue (new in 1.0.2)
On your main profile, or any with the installer's **Testing tools** on. An existing character with this moment works too.
- [ ] A character with Reading the dragon tongue and no perk from it yet. MCM > "Testing: Good chains" > "Dragon Tongue: learn a
      Word of Power", then close the menu: the Speech bar moves by about a twentieth.
      `WhoAreYou.log`: "Word of Power learned: Speech experience, 5% of a level".
- [ ] The real thing: learn a word from a wall (Bleak Falls Barrow has the first). The same log line appears, once.
- [ ] With its first perk (Tongue: Quick Voice): the same row gives 25% (not 30%).
- [ ] Without this moment: the row does nothing.

When it all passes: switch back to your main profile in Vortex. The test profile can be deleted.
