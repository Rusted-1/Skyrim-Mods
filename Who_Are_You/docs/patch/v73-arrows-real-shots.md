# v0.24.4 – extra arrows only on your real shots

The 0.24.3 test: extras sometimes didn't come, and sometimes five came. The log showed another mod launching
test arrows for the player several times a second (no bow name, low damage), and each got extras; and real
shots were sometimes skipped, because the list of arrows already handled went by form ID, which the game
reuses. Now the player's own "let the arrow go" animation event arms one shot for half a second, and only an
arrow from the bow and arrows in the player's hands can use it. The mod's own extras are marked the moment
they're launched, so they never set off more.
