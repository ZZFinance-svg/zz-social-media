# zz-social-media

Daily Instagram reels for Z And Z Finance (accounting and tax tips for micro and small businesses).

## Structure

```
reels/
  _template/            copy this folder for each new reel
    caption.md          Instagram caption + hashtags
  YYYY-MM-DD-topic/     one folder per reel
    caption.md
    src/                Remotion project (if built with code)
    out/                rendered MP4 files (not committed)
media/
  YYYY-MM-DD-topic/     final files published via Buffer (committed, linked as raw URL)
tools/music/
  add_music.py          generates background music and muxes it into an MP4
```

## Video format

- Animated MP4 with embedded background music, 1080x1920, 30 fps
- Music: `python tools/music/add_music.py in.mp4 out.mp4 --seed YYYYMMDD` (needs ffmpeg and curl). Use the publishing date as the seed:
  a royalty-free Pixabay track from `tools/music/tracks.json` (only tracks without Content ID) rotates by day, so consecutive
  days never share a track. The MP3 is downloaded at render time into `tools/music/.cache/` and is never committed
  (the Pixabay license forbids redistributing music on its own). If the download fails it falls back to synthesized music
  (`--synth` forces it). `--info --seed N` prints the choice; note it in caption.md.
- Instagram version 15–20 s, TikTok 10–15 s (template: `reels/_template/src`, 18 s / 12 s)
- Facebook version 45–60 s (`render.js --fb`, 50 s), with extra scenes; `facebook_video_path` in the publish manifest
- Brand colors: dark blue `#113057`, gold `#EEAD2C`
- Contact block: +994 55 260 06 88, @z_z_finance

## Retention rules

Stats of the first reels (Dec 2026): viewers left after 2–7 s, so videos stopped at ~150–170 views.
Posts with a concrete fine, deadline or amount did best; a pure service ad did worst.

- Frame 0 already shows the hook: a big number, fine or date plus 4–6 words. No fade-in from an empty screen.
- One idea per scene, max ~8 words on screen. Hook 0–3 s, fact, takeaway, question + contact.
- Topics: fines, deadlines, common mistakes, law changes, myths. The service offer is one line at the end, not the topic.
- End with a question for the comments ("Şərhdə yazın 👇"); the last frames fade back to the hook (loop).
- Put the question in the caption too. Buffer first comment needs a paid plan, so it is not used.
- The `₼` sign renders badly with the system fonts; write `AZN` or `manat` on screen.

## Rules

- This repository is **public**: never commit client data (VÖEN, invoices, salaries, bank statements). Use sample figures only.
- No secrets or `.env` files.
