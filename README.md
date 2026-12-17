# Belly Trampoline

[![make.fun competition](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/Hasanrdp/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/Hasanrdp/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

Entry for the make.fun bounty "World's Worst Alarm Clock: Wake the Cat":
one caption-free funny image of a hopeless alarm clock failing to wake an
impossibly sleepy orange cat.

## The gag

The clock has already tried everything — the empty water bucket and the
useless tickle feather lie abandoned on the rug. Now it has climbed onto
the cat and is bouncing on its belly like a trampoline, banging its own
bell with a spoon, shouting through a megaphone straight at the cat's
flopped-shut ear, bells ringing, sweat flying. The cat, sprawled on its
back with its paws in the air, drools happily into its pillow and does
not stir. The belly ripples; the cat does not.

## How it works

`main.py` is pure Python standard library — no Pillow, no dependencies.
A tiny scanline rasteriser (polygon, ellipse, capsule and ring primitives)
draws the scene at 2048x2048, box-downsamples to 1024x1024, and encodes a
deterministic PNG with `zlib`. The program pins the expected output size
(50,923 bytes) and SHA-256 and asserts both before writing, so the graded
image is byte-for-byte the one that was reviewed.

Output: `/output/entry.png`, 1024x1024, well under the 1 MiB gate.
No text appears anywhere in the picture.

## Run

```sh
python3 main.py
```
