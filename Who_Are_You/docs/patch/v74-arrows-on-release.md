# v0.24.5 – extra arrows fired on your release

The 0.24.4 test gave no extras at all: the release was seen on every shot, but in this load order the arrow
that flies isn't the one the game launches first, so matching arrows failed. WhoAreYou.dll no longer hooks
the arrows. When your character lets the arrow go, it fires the extras itself, one frame later, from your bow's
firing point, aimed the way the game aims your shot, fanned out a little. Draw strength: full if the bow was
fully drawn, otherwise weak; crossbows always full. The listener re-attaches when your character's model loads
again. With the research log on, each extra arrow logs where it started, its aim and its speed setting.
