# 04 · Render pipeline

## Setup
```bash
./setup.sh      # pip: numpy scipy pillow pycairo opencv-python-headless; builds generators/tetris/jelly
```
Needs Python 3.10+, ffmpeg and gcc. Fonts are bundled in `generators/fonts/` (OFL fonts + Noto Color Emoji), so renders
look identical on any machine. All paths are relative to the repo (`psroot.py` in each generator folder), so the repo can
be cloned anywhere.

## Technical spec (every video)
- 1080×1920, 30 fps, H.264 (`HQEncoder`: crf 15, veryfast), AAC 256k, yuv420p, `+faststart`.
- Frames are drawn with cairo (shapes) and Pillow (text, emoji), piped raw into ffmpeg; the video is encoded first, then
  the synthesized WAV is muxed in (`Encoder.finish(wav)`).
- Sound is synthesized in code (`Mix` + `sfx_*`): pops, kicks, whooshes, splats, meows/squeaks/woofs, lofi bed, ticks.
- Event times are snapped to whole frames with `fr()` so a pause meter can read exactly 0 ms on the impact frame.
- Loudness: every finished video is normalised to **-14 LUFS, -1.5 dBTP** (`tools/finish_video.sh`).
- Hard CPU budget: the cloud sandbox has 2 cores. Heavy per-pixel or simulation loops go in C (see `tetris/jelly.c`);
  full frames stay uint8; big blurs are done at reduced size. A typical 5 s knock-off reel renders in ~15–25 s, plush ~25 s.

## Make → check → finish → catalog
1. **Render** with the format's generator (`docs/02-formats.md`).
2. **Check frames** before calling it done:
   ```bash
   tools/contact_sheet.sh "generators/p3/out17/<file>.mp4" /tmp/check.png "0 14 22 30"
   ```
   Look at frame 0 (hook visible? title readable?), the key moment (contact, impact, splat), and the end.
   For odd emoji, look at a full-size crop to judge difficulty.
3. **Finish:** `tools/finish_video.sh "<render>.mp4" <slug>` → normalised copy in `videos/<slug>.mp4`.
   Slug = lowercase name with dashes, e.g. `pause-27-fox-cupcake-garden`.
4. **Catalog:** add an entry to `catalog/videos.json` (copy a sibling). Required: `id`, `n` (next number), `name`,
   `series`, `format`, `generator` (command that recreates it), `file`, `youtube.title/description/tags/pinned_comment`,
   `instagram.caption`, `answer`, `notes` (which single variable this video tests), `status`.
   Then run `python3 tools/catalog_csv.py` to refresh the CSV view.
5. **Commit:** `video: <slug> (<what it tests>)`.

## Naming in generator outputs
Render files keep human names ("Pause 22 - plush cat egg SKY.mp4"); only `/videos` uses slugs. Generated scripts
(`p_critter_<key>.py`, `p_cat_<name>egg.py`) are committed too, so a video can be re-rendered without re-running the maker.
