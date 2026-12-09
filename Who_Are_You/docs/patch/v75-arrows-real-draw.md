# v0.24.6 – extra arrows use your real draw strength

In the 0.24.5 test the extra arrow came out but flew weakly. An arrow's speed grows with how far the bow was
drawn, and 0.24.5 guessed that from your animations, which could guess "barely drawn". The extras now come
from the game's own "the player shot a bow" event (the one behind Papyrus OnPlayerBowShot). It arrives once
per real shot and carries the real draw strength, bow and arrow. Every shot logs one line with the draw and
the extra arrow's speed, research log or not.
