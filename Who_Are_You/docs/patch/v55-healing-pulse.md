# v0.19.1 – the healing pulse starts when you heal

Rusted-1 (2026-12-07): "The healing effect does not seem to work." (Heart and soul healing's pulse, build 4c.)

## Why
- The pulse only looked for healing once a second, through the casting animation. A quick healing
  spell (Fast Healing, Heal Other, Close Wounds) is usually over between two looks, so it never started.
- Even when it did start, it waited for the timer's next 5-second mark, and 5 Health with no glow and
  no log line was hard to see.

## Fixed
- Casting a healing spell starts the pulse at once (`WAY_ChainAuras.OnSpellCast`). Holding Healing or
  Healing Hands still keeps it going through the casting animation.
- The first pulse goes out right away, then every 5 s while you heal, and once more within 5 s after.
- Each ally healed glows with vanilla's healing light (`HealFXS`), and the log says
  "Healing pulse: allies healed: N (5 Health each)".
- After loading a save the pulse's timers start fresh.

## Unchanged
- 5 Health every 5 seconds, for followers and summons within 15 m (the design's numbers).

## Checker
- The pulse starts on the cast itself, doesn't wait for the timer's mark, glows, logs, and HealShader
  is HealFXS.

DLL 0.19.1 (version only). Testing: `Docs/Stage4_Testing.md`.
