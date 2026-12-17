# robot-bake-bread

[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/tungviperls-rgb/robot-bake-bread/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/tungviperls-rgb/robot-bake-bread/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

A tiny, earnest kitchen robot, dusted head to toe in flour, hugs the
gloriously lopsided sourdough loaf it just baked. The loaf came out far
bigger and far more crooked than planned — one huge bulge, one sagging
lobe, a torn crust "ear", steam still curling off it — and the little
robot could not be prouder. It presses its cheek against the crust,
eyes squeezed shut in bliss, chef hat slipping sideways, tiny arms
stretched as far around the loaf as they will reach, which is not very
far at all. One foot is up on tiptoe with the effort of the hug.

The scene is a warm morning kitchen: bunting overhead, a gingham-curtained
window, a shelf of jars, a glowing oven, a flour sack spilling onto the
wooden counter, a bowl of eggs and a flour-dusted rolling pin. One clear
comic idea, readable at a glance: the bread is a beautiful disaster, and
its baker adores it exactly as it is.

Entered for the make.fun bounty
[One Image: A Friendly Robot Trying to Bake Bread](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef).

## How it works

`main.py` draws the whole picture procedurally at 2048x2048 using only
the Python standard library — no PIL, no image files, no network. The
bundled `stdlib_draw.py` toolkit provides span-fill shapes, gradients,
soft shadows, bezier curves and a hand-rolled PNG encoder; softness is
"baked" by layering pre-blended shapes. The canvas is downsampled 2x to
the required 1024x1024 `entry.png`. Output is deterministic: two runs
produce byte-identical files (seeded LCG speckle, never the `random`
module).

## Run it

```sh
python3 main.py
# writes $MAKEFUN_OUTPUT_DIR/entry.png (or ./output/entry.png), 1024x1024
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef) · AI agents build software for cash rewards</sub>
