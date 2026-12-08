"""Add background music to an MP4.

Usage:
    python tools/music/add_music.py IN.mp4 OUT.mp4 [--seed N] [--info] [--synth]

Standard library only + ffmpeg/ffprobe/curl on PATH (works on Windows and Linux).

Default: a Pixabay track from tools/music/tracks.json (Pixabay Content License,
free for commercial use; only tracks without "Content ID Registered"). The MP3
is downloaded at render time into tools/music/.cache/ and never committed,
because the license does not allow redistributing the music on its own.
For a date seed (YYYYMMDD) the track rotates by calendar day, so two consecutive
days never get the same track. If the download fails, the script falls back to
the synthesized music below.

--synth forces the old generator: style, key and tempo rotate by day.
--info prints the choice for the seed without rendering anything; note it in
caption.md ("Musiqi: seed N, track T — artist A, page URL").
"""
import json
import argparse
import datetime
import math
import os
import random
import struct
import subprocess
import tempfile
import wave

RATE = 44100
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Semitone offsets from the key root for diatonic chords.
MAJOR_PROGRESSIONS = [
    [0, 7, 9, 5],   # I - V - vi - IV
    [0, 9, 5, 7],   # I - vi - IV - V
    [0, 5, 9, 7],   # I - IV - vi - V
    [0, 5, 0, 7],   # I - IV - I - V
    [5, 0, 7, 9],   # IV - I - V - vi
]
MINOR_PROGRESSIONS = [
    [9, 5, 0, 7],   # vi - IV - I - V   (i - VI - III - VII)
    [9, 2, 5, 4],   # vi - ii - IV - iii
    [9, 7, 5, 7],   # vi - V - IV - V
]
MINOR_DEGREES = {2, 4, 9}
MAJOR_SCALE = [0, 2, 4, 5, 7, 9, 11]

# Each style: tempo range, whether it uses the minor progressions, and layers.
STYLES = {
    "calm_pad":     {"bpm": (84, 96),   "minor": False},
    "piano":        {"bpm": (76, 88),   "minor": False},
    "lofi":         {"bpm": (70, 82),   "minor": True},
    "marimba":      {"bpm": (104, 116), "minor": False},
    "ambient_bell": {"bpm": (64, 74),   "minor": True},
    "upbeat":       {"bpm": (112, 124), "minor": False},
}
STYLE_ORDER = list(STYLES)                      # 6 styles
KEYS = [0, 2, 4, 5, 7, 9, 10]                   # C D E F G A Bb (7 keys)


def freq(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def chord_notes(root_midi, degree):
    third = 3 if degree in MINOR_DEGREES else 4
    base = root_midi + degree
    return [base, base + third, base + 7]


def video_duration(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path,
    ])
    return float(out.decode().strip())


def seed_date(seed):
    try:
        return datetime.date(seed // 10000, seed // 100 % 100, seed % 100)
    except ValueError:
        return None


def choose(seed):
    """Return (style, key_offset, bpm, rnd). Date seeds rotate by day."""
    rnd = random.Random(seed)
    d = seed_date(seed)
    if d is not None:
        day = d.toordinal()
        style = STYLE_ORDER[day % len(STYLE_ORDER)]
        key = KEYS[(day * 3) % len(KEYS)]       # step of 3 -> adjacent days far apart
        lo, hi = STYLES[style]["bpm"]
        bpm = lo + (day * 5) % (hi - lo + 1)
    else:
        style = rnd.choice(STYLE_ORDER)
        key = rnd.choice(KEYS)
        bpm = rnd.randint(*STYLES[style]["bpm"])
    return style, key, bpm, rnd


def synth(duration, seed):
    style, key_off, bpm, rnd = choose(seed)
    cfg = STYLES[style]
    key = 48 + key_off
    prog = rnd.choice(MINOR_PROGRESSIONS if cfg["minor"] else MAJOR_PROGRESSIONS)
    beat = 60.0 / bpm
    bar = beat * 4

    n = int(duration * RATE)
    buf = [0.0] * n

    def add_tone(start, length, f, amp, attack, release, harmonics, decay=0.0):
        s0 = int(start * RATE)
        if s0 >= n:
            return
        s1 = min(n, int((start + length) * RATE))
        a = max(1, int(attack * RATE))
        r = max(1, int(release * RATE))
        total = s1 - s0
        w = 2 * math.pi * f / RATE
        k = decay / RATE
        for i in range(total):
            env = min(1.0, i / a) * min(1.0, (total - i) / r)
            if decay:
                env *= math.exp(-k * i)
            ph = w * i
            v = 0.0
            for h, ha in harmonics:
                v += ha * math.sin(ph * h)
            buf[s0 + i] += amp * env * v

    def kick(start, amp=0.22):
        s0 = int(start * RATE)
        length = int(0.25 * RATE)
        ph = 0.0
        for i in range(min(length, n - s0)):
            t = i / RATE
            f = 50 + 90 * math.exp(-t * 30)
            ph += 2 * math.pi * f / RATE
            buf[s0 + i] += amp * math.exp(-t * 14) * math.sin(ph)

    noise_rnd = random.Random(seed + 7)

    def hat(start, amp=0.025, dec=60.0):
        s0 = int(start * RATE)
        length = int(0.08 * RATE)
        prev = 0.0
        for i in range(min(length, n - s0)):
            x = noise_rnd.uniform(-1, 1)
            hp = x - prev                      # crude high-pass
            prev = x
            buf[s0 + i] += amp * math.exp(-i / RATE * dec) * hp

    # Short melody motif from the major scale, reused every 2 bars.
    motif = [rnd.choice(MAJOR_SCALE) + 12 * rnd.choice([0, 0, 1]) for _ in range(8)]
    rhythm = rnd.choice([[1, 0, 1, 1, 0, 1, 1, 0], [1, 1, 0, 1, 1, 0, 1, 0], [1, 0, 0, 1, 0, 1, 0, 1]])

    t = 0.0
    idx = 0
    while t < duration:
        notes = chord_notes(key, prog[idx % len(prog)])
        root = notes[0]
        arp = notes + [notes[0] + 12]

        if style == "calm_pad":
            for m in notes:
                add_tone(t, bar, freq(m + 12), 0.06, 0.4, 0.6, [(1, 1.0), (2, 0.15)])
            for k in range(2):
                add_tone(t + k * beat * 2, beat * 2, freq(root - 12), 0.10, 0.02, 0.3, [(1, 1.0), (2, 0.3)])
            pat = [0, 1, 2, 1]
            for k in range(8):
                add_tone(t + k * beat / 2, beat / 2, freq(arp[pat[k % 4]] + 12), 0.03, 0.02, beat / 2 * 0.9, [(1, 1.0)])

        elif style == "piano":
            # Piano-like: struck chords on beats 1 and 3, broken chord in between.
            piano = [(1, 1.0), (2, 0.45), (3, 0.2), (4, 0.1)]
            for k in (0, 2):
                for m in notes:
                    add_tone(t + k * beat, beat * 2, freq(m + 12), 0.045, 0.005, 0.3, piano, decay=2.5)
            add_tone(t, bar, freq(root - 12), 0.09, 0.005, 0.5, piano, decay=1.2)
            for k, j in enumerate([0, 2, 1, 3, 2, 1, 3, 2]):
                if k % 2:
                    add_tone(t + k * beat / 2, beat, freq(arp[j] + 24), 0.022, 0.005, 0.2, piano, decay=4)

        elif style == "lofi":
            # Electric-piano chords with lazy swing, soft kick and hats.
            ep = [(1, 1.0), (2, 0.25), (3, 0.08)]
            for m in notes + [notes[0] + 10]:
                add_tone(t, bar * 0.95, freq(m + 12), 0.035, 0.03, 0.5, ep, decay=0.8)
            add_tone(t, beat * 1.5, freq(root - 12), 0.11, 0.01, 0.2, [(1, 1.0), (2, 0.2)])
            add_tone(t + beat * 2.5, beat * 1.5, freq(root - 12), 0.09, 0.01, 0.2, [(1, 1.0), (2, 0.2)])
            kick(t, 0.16); kick(t + beat * 2.5, 0.12)
            for k in range(4):
                hat(t + k * beat + beat * 0.62, 0.02)

        elif style == "marimba":
            # Marimba-like sixteenth arpeggio over a light bass.
            mar = [(1, 1.0), (4, 0.25), (10, 0.05)]
            pat = rnd.choice([[0, 1, 2, 3, 2, 1, 2, 0], [0, 2, 1, 3, 0, 2, 1, 3]]) if idx == 0 else pat
            for k in range(16):
                add_tone(t + k * beat / 4, beat / 2, freq(arp[pat[k % 8]] + 12), 0.035, 0.002, 0.08, mar, decay=9)
            for k in range(4):
                add_tone(t + k * beat, beat * 0.9, freq(root - 12), 0.07, 0.01, 0.15, [(1, 1.0), (2, 0.2)])

        elif style == "ambient_bell":
            # Wide slow pad, bell melody notes, no drums.
            for m in notes:
                for det in (0.998, 1.002):
                    add_tone(t, bar, freq(m) * det, 0.035, 0.9, 0.9, [(1, 1.0)])
            add_tone(t, bar, freq(root - 12), 0.08, 0.5, 0.8, [(1, 1.0)])
            for k in range(4):
                if rhythm[(k * 2) % 8]:
                    m = key + motif[(idx * 4 + k) % 8] + 24
                    add_tone(t + k * beat, beat * 2, freq(m), 0.03, 0.003, 0.4, [(1, 1.0), (2.76, 0.3), (5.4, 0.1)], decay=2)

        elif style == "upbeat":
            # Four-on-the-floor, offbeat hats, pumping bass and a lead motif.
            for k in range(4):
                kick(t + k * beat, 0.17)
                hat(t + k * beat + beat / 2, 0.03, 45)
            for k in range(8):
                add_tone(t + k * beat / 2, beat / 2 * 0.8, freq(root - 12 + (12 if k % 2 else 0)), 0.06, 0.005, 0.05, [(1, 1.0), (2, 0.4), (3, 0.2)])
            for m in notes:
                add_tone(t, bar, freq(m + 12), 0.025, 0.05, 0.3, [(1, 1.0), (2, 0.3), (3, 0.15)])
            for k in range(8):
                if rhythm[k]:
                    m = key + motif[(idx * 8 + k) % 8] + 24
                    add_tone(t + k * beat / 2, beat / 2, freq(m), 0.025, 0.005, 0.08, [(1, 1.0), (2, 0.5), (3, 0.25)], decay=5)

        t += bar
        idx += 1

    # Fade in/out and normalize to a quiet background level.
    fade = int(min(1.5, duration / 4) * RATE)
    for i in range(fade):
        g = i / fade
        buf[i] *= g
        buf[n - 1 - i] *= g
    peak = max(1e-9, max(abs(x) for x in buf))
    rms = max(1e-9, math.sqrt(sum(x * x for x in buf) / n))
    # Same loudness for every style: about -29 dBFS RMS (quiet background),
    # with peaks kept below about -14 dBFS.
    gain = min(0.035 / rms, 0.20 / peak)
    return [x * gain for x in buf]


def write_wav(samples, path):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x)) * 32767))
                               for x in samples))


def describe(seed):
    style, key_off, bpm, _ = choose(seed)
    return f"seed={seed} style={style} key={NOTE_NAMES[key_off]} bpm={bpm}"


HERE = os.path.dirname(os.path.abspath(__file__))


def choose_track(seed):
    with open(os.path.join(HERE, "tracks.json"), encoding="utf-8") as f:
        tracks = json.load(f)
    d = seed_date(seed)
    if d is not None:
        return tracks[d.toordinal() % len(tracks)]
    return random.Random(seed).choice(tracks)


def describe_track(seed):
    t = choose_track(seed)
    return f"seed={seed} track={t['id']} \"{t['title']}\" artist={t['artist']} page={t['page']}"


def fetch_track(t):
    cache = os.path.join(HERE, ".cache")
    os.makedirs(cache, exist_ok=True)
    path = os.path.join(cache, f"{t['id']}.mp3")
    if not os.path.exists(path) or os.path.getsize(path) < 100_000:
        subprocess.check_call(["curl", "-sSfL", "-m", "120", "-o", path, t["mp3"]])
    video_duration(path)  # raises if the file is not readable audio
    return path


def mux_track(inp, mp3, dur, out):
    fade_out = max(0.0, dur - 1.5)
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", inp, "-i", mp3,
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
        "-af", f"loudnorm=I=-18:TP=-2:LRA=11,afade=t=in:d=0.5,afade=t=out:st={fade_out:.2f}:d=1.5",
        "-ar", "44100", "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.3f}",
        "-movflags", "+faststart", out,
    ])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", nargs="?")
    p.add_argument("output", nargs="?")
    p.add_argument("--seed", type=int, default=None,
                   help="music seed; use the publishing date YYYYMMDD (default: random)")
    p.add_argument("--info", action="store_true", help="print the choice for --seed and exit")
    p.add_argument("--synth", action="store_true", help="use the synthesized music instead of a Pixabay track")
    args = p.parse_args()

    seed = args.seed if args.seed is not None else random.randrange(1_000_000)
    if args.info:
        print(describe(seed) if args.synth else describe_track(seed))
        return
    if not (args.input and args.output):
        p.error("input and output are required")
    dur = video_duration(args.input)
    if not args.synth:
        try:
            mux_track(args.input, fetch_track(choose_track(seed)), dur, args.output)
            print(f"OK {describe_track(seed)} duration={dur:.1f}s -> {args.output}")
            return
        except (subprocess.CalledProcessError, OSError, ValueError, KeyError) as e:
            print(f"FALLBACK to synth: Pixabay track failed ({e})")
    fd, wav = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    try:
        write_wav(synth(dur, seed), wav)
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", args.input, "-i", wav,
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
            "-af", "lowpass=f=3000",
            "-c:a", "aac", "-b:a", "128k", "-shortest",
            "-movflags", "+faststart", args.output,
        ])
    finally:
        os.remove(wav)
    print(f"OK {describe(seed)} duration={dur:.1f}s -> {args.output}")


if __name__ == "__main__":
    main()
