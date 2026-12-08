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
- Instagram version ~32 s (TikTok ~22 s, YouTube ~48 s when needed)
- Brand colors: dark blue `#113057`, gold `#EEAD2C`
- Contact block: +994 55 260 06 88, @muhasib_zahir_bagirov

## Rules

- This repository is **public**: never commit client data (VÖEN, invoices, salaries, bank statements). Use sample figures only.
- No secrets or `.env` files.
