# 02 · Formats and their generators

All paths are relative to `generators/`. Run scripts from inside their folder (e.g. `cd generators/p3`). Output lands in an
`out*/` folder next to the script (git-ignored); finished videos are copied to `/videos` with `tools/finish_video.sh`.

Shared building blocks:
- `p2/common.py`, `p3/common.py`: fonts, `Encoder` (streams frames to ffmpeg, then muxes audio), `Mix` audio mixer,
  synthesized SFX (`sfx_pop`, `sfx_kick`, `sfx_whoosh`, ...), easing helpers.
- `p3/pause_kit.py`: the 0 ms meter, status labels (TOO EARLY / EARLY / SO CLOSE / PERFECT), `HQEncoder` (crf 15),
  lofi music bed, soft shadows, `fr()` (snaps event times to whole frames so the meter can read exactly 0 ms).
- `p3/hook_kit.py`: hook-first layout (header, sub-line, hints, countdown, end card, tense audio, emoji images).

---

## 1. Knock-off pause challenge (`knock-off`) — our main format
A character on a table pushes an object off; viewers pause at the exact frame it hits the floor. 4–5 drops, a live meter
shows how early/late a pause would be. HARD MODE = 2x gravity, IMPOSSIBLE = 3x + 5 drops.

| Generator | What it varies |
|---|---|
| `p3/p_cat_egg.py` | The original **Cat 3 egg HARD MODE** (best pause reel). Base template for everything below. |
| `p3/make_cat.py <milk/plant/vase/cake/laptop/egg>` | First cat series (older stiff arm). |
| `p3/make_egg2.py <big/gold/giant/dino/rainbow/grey>` | Egg size, colour/pattern (spots, rainbow), grey cat. Writes `p_cat_<name>egg.py`. |
| `p3/make_critter.py <key>` | **Current system.** Character × object × background × style × speed. Writes `p_critter_<key>.py`. |

`make_critter.py` patches `p_cat_egg.py` with:
- `char`: `draw_cat2`, `draw_cat_plush`, `draw_hamster`, `draw_puppy`, `draw_panda`, `draw_bunny` (in `p3/critters.py`)
- `obj`: `make_egg`, `make_cupcake`, `make_watermelon`, `make_boba`, `make_donut`, `make_tomato`, `make_pumpkin`,
  `make_coconut`, `make_mango` (in `p3/critters.py`); `wh` = object width/height in px
- `bg`: `sky`, `kitchen`, `garden`, `neon`, `bedroom` (in `p3/backgrounds.py`); omit for the original dark room
- `plush=True`: soft-toy fur look (`p3/plush.py`: fibre texture, rounded shading, rim light, hundreds of fur strands)
- `fast=True` + `sub`: IMPOSSIBLE MODE
- splat colours (`puddle`, `center`, `drop`, `rad`, `shard`), `voice` (meow / squeak / woof / none), `impact` sound
- The arm (`paw_state` + `_arm_ik` in `critters.py`): wind-up, arc strike with motion trail, push with body lean,
  follow-through, settle; curved limb with toe beans.

**To make a new one:** add a dict to `V` in `make_critter.py` (copy the closest entry, give a new `out`, `dir`, `seed`),
then `python3 make_critter.py <key> && python3 p_critter_<key>.py`. New characters/objects go in `critters.py` with the
same signatures; new scenes go in `backgrounds.py` (keep the table top at `TABLE_Y`, edge at `TABLE_X1`, floor at `FLOOR_Y`).

## 2. Other pause challenges (`pause-object`)
One-off scenes, all with the 0 ms meter: `p3/p_pause_v2.py` (cat + mug), `p_balloon.py`, `p_pour.py`, `p_pause_phone.py`,
`p_cricket.py` (one chance), `p_bomb.py` (one chance, screen goes dark), `p_car.py` (fake brake). Rule: 4–5 s, one chance,
instruction visible from frame 0.

## 3. Odd emoji (`odd-emoji`) — best single video (15K)
`p2/p_emoji.py` is the 15K original; `p2/p_emoji4.py`–`p_emoji7.py` are exact clones with a different pair.
- Knobs: `BASE, ODD` emoji pair, `default_rng(seed)` (moves the odd cell), palette `c0/c1`. Keep everything else.
- Layout: 8×9 grid, 104 px cells, 86 px emoji, letters/numbers on the edges, breathing wave, pop-in intro, 10 s timer, "comment the cell".
- **Difficulty tuning:** pick a pair whose pixel difference at 86 px is about 3–5.5 % (the 15K pair 😀/😃 = 3.2 %).
  Colour changes (blue tears, sweat drops, blush) pop too much; eye/mouth/eyebrow shape changes are right.
  Measured pairs: 😃/😄 5.2, 🙁/😕 3.5, 😦/😧 3.4, 😺/😼 4.5, 😙/😚 4.4, 😐/😑 3.2.
- `p2/p_emoji_face_hard.py`, `p_emoji_clock_hard.py`: the over-hard 10×11 versions (only ~2K). Don't copy their difficulty.

## 4. Never-moves sketches (`never-moves`)
`gen/render.py gen/cfg/<n>.json`: animated sketch grid (birds/fish/butterflies/bees/ladybugs); one never moves.
The config sets kind, seed, text lines and output; the script prints the answer cell.

## 5. Eye tests, memory, logic
- `p2/p_tangle.py` (which line leads to the gift), `p2/p_cups.py` (cup shuffle), `p2/p_memory.py` (4-second memory grid),
  `p2/p_triangles.py` (+ `tri_count.py` to verify the count).
- `p3/p_code.py` (crack the 3-digit code), `p3/p_glass.py` (+ `glass_sim.py`, which glass fills first).
- `p3/p_hook_chat.py` (who ate the momos: hostel group chat, one truth-teller).
- `p3/p_hook_diff.py` (spot 3 differences).

## 6. IQ matrix (`iq-matrix`) — the owner's favourite style
`p3/matrix_engine.py` + `p3/p_matrix.py` (No. 13) and `p3/p_matrix_more.py [14 15 16]` (rotation, overlay, add the dots),
`p3/p_hook_iq.py` (IQ Test No. 2, which shape is missing). A/B/C/D options, never reveal.

## 7. Word search and matchsticks
- `p3/p_hook.py` (SMART), `p3/p_hook_genius.py` (GENIUS).
- `p3/p_hook_match.py` (8+5=2), `p3/p_hook_match2.py` (5+3=7). **Always** check new equations with `p3/match_solver.py`
  so there is exactly one single-stick solution.

## 8. Fruit math
`p3/p_hook_math.py`. Considered kid-level by the owner; don't make more unless the data says otherwise.

## 9. Satisfying: slime Tetris (`satisfying`)
`tetris/plan.py` (packs tetrominoes into a 6×6 well) → `tetris/build.py` (writes the sim input and runs the C soft-body
sim `jelly.c`, built by `setup.sh`) → `tetris/render.py` (slime look, faces, drips, sound). 15.6 s; slow and satisfying.

## Not in this repo yet
A separate Claude chat made more pause reels with its own kit (`pz/kit.py`): pixel dog, neon fox blackout, paper-cut monkey,
**chalkboard hen (did very well)**, POV cat screen crack, cat + flower pot fake-out, owl with 5 eggs, dog with water balloons.
Bring that code in here when possible; the chalkboard style is a proven direction.
