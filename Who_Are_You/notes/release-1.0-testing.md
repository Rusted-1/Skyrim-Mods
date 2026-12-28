# Who Are You? 1.0.1 – the clean-install test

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
- WhoAreYou.dll says 1.0.1 in `WhoAreYou.log`.

**What 1.0.1 changes from 1.0.0** (`docs/patch/v110-wording.md`): only wording. The creator's descriptions and the
perk choice pop-ups now say what the abilities do, and Pockets and Pouches' light items have an Active Effects line.

## A. Installing
- [ ] In Vortex, make a new profile copied from your main one (Profiles > your profile > Duplicate), and switch to it.
- [ ] Install `Outputs\Who Are You 1.0.1.zip` (drag it into Vortex). If an older Who Are You? is installed in this
      profile, remove it first so the installer runs fresh.
- [ ] The installer's pages: Alternate Perspective (the pedestal is pre-ticked as recommended, Reborn's room too if
      you have Reborn), Active Effects, Breach of Oblivion (Automatic), Testing tools (No testing tools). No
      "Missing requirements" page (you have SkyUI and UIExtensions).
- [ ] Hover each option: the descriptions read well and say nothing about "stages" or "test builds".
- [ ] Deploy. No missing-master warnings for the Who Are You plugins.

## B. A new game
- [ ] Start a new game. `WhoAreYou.log` says "Who Are You? plugin 1.0.1 loading".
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

When it all passes: switch back to your main profile in Vortex. The test profile can be deleted.
