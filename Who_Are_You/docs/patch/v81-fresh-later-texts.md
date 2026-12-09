# v0.24.12 – magic to Magicka PASSED; "still to come" texts always current

Rusted-1 tested the whole magic to Magicka list and it all works, except one text: on a save made before
0.24.9, the Your story page still said reflecting spells were "still to come in a later version". A save keeps
the "still to come" lists from when it was made. They now come from a new file,
SKSE/Plugins/WhoAreYou/chain_later.json, read fresh each time, so every save shows the current ones, for every
moment, now and after later builds. The old lists in the save are only a fallback if the file can't be read.
