# v0.24.11 – magic to Magicka, second try

In the 0.24.10 test no Magicka came back: the Novice Fire Mage's Flames hit, but the hook in WhoAreYou.dll
never ran, because the game doesn't go through the step it sat on. It now sits on each spell effect's start
and per-frame update, which the game always goes through, and reads your Health around them. With the
research log on, every hostile spell effect that lands on you is logged, plus the Health lost and Magicka
given back once a second.
