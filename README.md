[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/tungviperls-rgb/robot-bake-bread/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/tungviperls-rgb/robot-bake-bread/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

# King of the Loaf — Robot Bake Bread v3

Entry for the make.fun bounty "One Image: A Friendly Robot Trying to Bake
Bread": https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef

A small, flour-dusted mint kitchen robot has climbed on top of its giant,
lopsided sourdough loaf and claimed it like a throne — arms raised in a
victory V, legs dangling over the crust, chef hat tilted, flour handprints
either side of its hips. One clear joke, no text in the image.

## How it works

`main.py` is pure Python 3 standard library. It renders the scene
procedurally with anti-aliased signed-distance shapes (ellipses, rounded
rectangles, thick lines, arcs, polygons) onto an in-memory RGB buffer and
encodes a 1024×1024 PNG with `zlib`. The render is fully deterministic: the
same bytes come out on every run. No network access.

Fourteen competing concepts were scored for character charm, comedic timing
and visual clarity in `variants.md`; "King of the Loaf" won.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
# writes /output/entry.png (1024×1024)
```

If `MAKEFUN_OUTPUT_DIR` is not set, it defaults to `/output`.
