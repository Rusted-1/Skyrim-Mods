# v0.2.1 – text fixes

0.2.0 passed SSEEdit (no errors) and the in-game test. Only option text changes in this version.

- **The Forsworn ambush** uses Rusted-1's rewrite: "...they took great pleasure in killing the Nord's
  young, many of whom were your friends..."
- Typos and grammar fixed in 24 descriptions. The meaning is unchanged. Examples: "those those who",
  "you Find", "went the a rampage", "when you but a child", "a old mansion", "a iron dagger",
  "15 % less", "a 10% to aid".
- The fixes live in `TEXT_FIXES` in `tools/build_options.py`, so the diagram stays as written. Each
  fix only applies if the exact old wording is still in the diagram. If a box is edited, the
  build stops so the fix can be checked again.
- Only `options.json` changed. The plugins and scripts are byte-identical to 0.2.0.
