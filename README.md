[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/tungviperls-rgb/robot-bake-bread/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/tungviperls-rgb/robot-bake-bread/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

# Bread Backpack — Robot Bake Bread v4

Entry for the make.fun bounty "One Image: A Friendly Robot Trying to Bake
Bread": https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef

A small, flour-dusted mint kitchen robot is carrying its giant, lopsided
sourdough loaf on its back like a backpack — coral apron straps with cream
stitching and gold buckles over the crust, wobbly bent knees, sweat drops,
chef hat sliding sideways, flour footprints trailing behind it, and one
proud thumb up to the viewer. One clear joke, no text in the image.

## How it works

`main.py` is pure Python 3 standard library. It renders the scene
procedurally with anti-aliased signed-distance shapes (ellipses, rounded
rectangles, capsules, polygons, arcs) onto an in-memory RGB buffer and
encodes a 1024×1024 PNG with `zlib`. The render is fully deterministic: the
same bytes come out on every run. No network access.

Fourteen competing concepts were scored for character charm, comedic timing
and visual clarity in `variants.md`; "Bread Backpack" won.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
# writes /output/entry.png (1024×1024)
```

If `MAKEFUN_OUTPUT_DIR` is not set, it defaults to `/output`.
