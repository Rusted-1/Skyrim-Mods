# v0.1.14 – bonuses visible under Active Effects

## In-game test (0.1.13)
- **Passed:** option descriptions and the "Take this into your past?" pop-up, Yes/No pop-ups,
  everything else.
- **Still wrong:** "Kynareth's Gift (test)" and "Arkay's Gift (test)" didn't appear under
  Magic > Active Effects, although the bonuses applied.

## Cause
The abilities used vanilla's `AbFortifyStamina` (`0x091F77`) and `AbFortifyHealth` (`0x0A1A3F`).
Both have the MGEF **Hide in UI** flag (`0x8000`), because Bethesda uses them for invisible
boosts. "Nord Blood (test)" uses `AbResistFrost`, which isn't hidden, so it did show.

## Fix
`WhoAreYou.esp` now has **its own magic effects**. They're copied from vanilla's visible
enchantment effects, with Hide in UI cleared, their own names and descriptions, and enchanting
keywords dropped:
- `WAY_FxFortifyStamina` (`0x80C`) "Fortify Stamina": "Your stamina is increased by <mag> points."
  (template `EnchFortifyStaminaConstantSelf`)
- `WAY_FxFortifyHealth` (`0x80D`) "Fortify Health": "Your health is increased by <mag> points."
  (template `EnchFortifyHealthConstantSelf`)

Both are Peak Value Modifiers on Stamina / Health, like the vanilla ones. The Kynareth and Arkay
test abilities use them.

**Rule from now on:** every bonus uses an effect **without** Hide in UI, ideally the mod's own,
so all of them show under Active Effects with a clear description.

## Verification
- Plugin read back: the effects aren't hidden, have the right archetype and actor value, and the
  abilities point at them.
- Copied FormID fields all point at Skyrim.esm.
- Scripts, options and the AP patches are unchanged.
- The zip was compared file by file against its folder.
