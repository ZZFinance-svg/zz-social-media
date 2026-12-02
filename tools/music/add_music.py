"""Generate a calm royalty-free background track and mux it into an MP4.

Usage:
    python tools/music/add_music.py IN.mp4 OUT.mp4 [--seed N]

Standard library only + ffmpeg/ffprobe on PATH (works on Windows and Linux).
The same seed always gives the same melody; use a different seed per video.
"""
import argparse
import math
import os
import random
import struct
import subprocess
import tempfile
import wave

RATE = 44100

# Semitone offsets from the key root for diatonic chords (major key).
PROGRESSIONS = [
    [0, 7, 9, 5],   # I - V - vi - IV
    [9, 5, 0, 7],   # vi - IV - I - V
    [0, 9, 5, 7],   # I - vi - IV - V
    [0, 5, 9, 7],   # I - IV - vi - V
]
MINOR_ROOTS = {9}  # vi chord is minor


def freq(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def chord_notes(root_midi, degree):
    third = 3 if degree in MINOR_ROOTS else 4
    base = root_midi + degree
    return [base, base + third, base + 7]


def video_duration(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path,
    ])
    return float(out.decode().strip())


def synth(duration, seed):
    rnd = random.Random(seed)
    key = 48 + rnd.choice([0, 2, 5, 7, 9])        # C, D, F, G, A (3rd octave)
    prog = rnd.choice(PROGRESSIONS)
    bpm = rnd.choice([84, 90, 96, 100])
    beat = 60.0 / bpm
    bar = beat * 4
    arp_pattern = rnd.choice([[0, 1, 2, 1], [0, 2, 1, 2], [0, 1, 2, 3]])

    n = int(duration * RATE)
    buf = [0.0] * n

    def add_tone(start, length, f, amp, attack, release, harmonics):
        s0 = int(start * RATE)
        s1 = min(n, int((start + length) * RATE))
        a = max(1, int(attack * RATE))
        r = max(1, int(release * RATE))
        total = s1 - s0
        w = 2 * math.pi * f / RATE
        for i in range(total):
            env = min(1.0, i / a) * min(1.0, (total - i) / r)
            ph = w * i
            v = 0.0
            for h, ha in harmonics:
                v += ha * math.sin(ph * h)
            buf[s0 + i] += amp * env * v

    t = 0.0
    idx = 0
    while t < duration:
        notes = chord_notes(key, prog[idx % len(prog)])
        # Soft pad: whole bar, slow attack.
        for m in notes:
            add_tone(t, bar, freq(m + 12), 0.06, 0.4, 0.6, [(1, 1.0), (2, 0.15)])
        # Bass: root, half notes.
        for k in range(2):
            add_tone(t + k * beat * 2, beat * 2, freq(notes[0] - 12), 0.10, 0.02, 0.3,
                     [(1, 1.0), (2, 0.3)])
        # Arpeggio: eighth notes, plucky decay.
        arp = notes + [notes[0] + 12]
        for k in range(8):
            m = arp[arp_pattern[k % 4]] + 12
            add_tone(t + k * beat / 2, beat / 2, freq(m), 0.03, 0.02, beat / 2 * 0.9,
                     [(1, 1.0)])
        t += bar
        idx += 1

    # Fade in/out and normalize to a quiet background level.
    fade = int(min(1.5, duration / 4) * RATE)
    for i in range(fade):
        g = i / fade
        buf[i] *= g
        buf[n - 1 - i] *= g
    peak = max(1e-9, max(abs(x) for x in buf))
    gain = 0.125 / peak  # about -18 dBFS peak (quiet background)
    return [x * gain for x in buf]


def write_wav(samples, path):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x)) * 32767))
                               for x in samples))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--seed", type=int, default=None,
                   help="melody seed (default: random)")
    args = p.parse_args()

    seed = args.seed if args.seed is not None else random.randrange(1_000_000)
    dur = video_duration(args.input)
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
    print(f"OK seed={seed} duration={dur:.1f}s -> {args.output}")


if __name__ == "__main__":
    main()
