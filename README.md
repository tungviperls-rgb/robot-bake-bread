[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/tungviperls-rgb/robot-bake-bread/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/tungviperls-rgb/robot-bake-bread/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

# A Friendly Robot Trying to Bake Bread (v2)

A small flour-dusted mint kitchen robot triumphantly hoists a giant
lopsided sourdough loaf overhead on a comically too-small silver tray,
one foot kicked back in a waiter's flourish, eyes wide and looking up
at its creation. The joke: the loaf — not the robot — wears the chef
hat, as if the bread is the real chef. Golden sparkles, flour puffs,
and a warm detail-rich kitchen (arched window, jar shelves, glowing
oven, egg bowl, flour sack) frame the trophy moment. No text anywhere
in the image.

Bounty: https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef

## How to run

Pure Python 3 standard library, no dependencies, deterministic
(two runs are byte-identical):

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
# writes /output/entry.png (1024x1024 PNG, well under 1 MiB)
```

`MAKEFUN_OUTPUT_DIR` defaults to `/output` and is created if missing.
The scene is drawn procedurally on a 2x supersampled buffer and
box-downscaled for clean anti-aliased edges.
