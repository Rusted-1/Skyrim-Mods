# v0.2.2 – Werebear back to "any damage", descriptions match the decisions

## Werebear
Rusted-1 changed decision 12 back: Werebear resists **5% of all incoming damage from any source**,
not "5% less weapon damage + 5% magic resistance". That is a perk (incoming weapon damage + incoming
spell magnitude), built in step 2. The ability `Bloodline: Werebear` (same FormID, 0x817) now holds
only the 5% move speed. The 5% magic resistance from 0.2.0/0.2.1 is gone. The MCM still says
"Partly active". The description keeps the diagram's wording ("You resist 5% of all damage...").

## Descriptions rewritten to match what was decided (approved by Rusted-1)
Kynareth, Boethiah, Jyggalag, Molag Bal, Azura, Elsweyr, Born mid-battle, Born in a library, You
fell right out, Argonian.

## Safer text fixes
A full rewrite in `TEXT_FIXES` now stores the diagram text it replaces. If that box is edited in
the diagram, the build stops instead of overwriting the new wording. This covers the Forsworn
rewrite too.

## Verification
- `simulate_creator.py` passes.
- The AP, Reborn and Hidden Bonuses plugins and all scripts are unchanged.
- The zip was compared file by file against its folder.
