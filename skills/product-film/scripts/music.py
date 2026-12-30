"""python music.py  ->  music.wav. A small original piece on the beat grid of timeline.py. Only needs numpy.

Plucked strings, a soft pad and a bass. Change CHORDS, TUNE and `energy` to follow your story."""

import wave

import numpy as np

from timeline import BEAT, table

RATE = 48000
_, LAST_CUT, END = table()
N = int(END * RATE)
rng = np.random.default_rng(3)
CHORDS = [(50, 57, 62, 66), (45, 57, 61, 64), (47, 59, 62, 66), (43, 55, 59, 62)]  # D A Bm G, one per 4 beats
TUNE = [(0, 78), (1, 81), (1.5, 78), (3, 76), (3.5, 74), (4, 76), (5.5, 73), (6, 69)]


def pitch(note):
    return 440 * 2 ** ((note - 69) / 12)


def pluck(note, seconds=1.8):
    """Plucked string (Karplus-Strong): a short noise that is smoothed at every round."""
    period = int(RATE / pitch(note))
    rounds = int(seconds * RATE / period) + 1
    string, out = rng.uniform(-1, 1, period), []
    string = (string + np.roll(string, 1)) / 2
    for _ in range(rounds):
        out.append(string)
        string = 0.996 * (string + np.roll(string, 1)) / 2
    sound = np.concatenate(out)[: int(seconds * RATE)]
    return sound * np.linspace(1, 0, len(sound))


def tone(note, seconds, soft=0.25):
    t = np.arange(int(seconds * RATE)) / RATE
    edge = np.minimum(1, np.minimum(t, seconds - t) / soft)
    wave_ = sum(np.sin(2 * np.pi * pitch(note) * k * t + k) / k**2.2 for k in (1, 2, 3))
    return wave_ * edge


def main():
    dry = np.zeros((N, 2))

    def put(sound, second, volume, side=0.0):
        a = int(second * RATE)
        sound = sound[: max(0, N - a)] * volume
        dry[a : a + len(sound), 0] += sound * (1 - side) / 2
        dry[a : a + len(sound), 1] += sound * (1 + side) / 2

    beats = round(LAST_CUT / BEAT)

    def energy(b):
        return np.interp(b, [0, 4, beats * 0.6, beats], [0.35, 0.7, 1.0, 0.8])

    for b in range(0, beats, 4):
        chord = CHORDS[b // 4 % 4]
        length = min(4, beats - b) * BEAT
        put(tone(chord[0] - 12, length, 0.05), b * BEAT, 0.30 * energy(b))
        for i, note in enumerate(chord[1:]):
            put(tone(note, length + 0.3), b * BEAT, 0.09 * energy(b), (i - 1) * 0.5)
        for k in range(int(length / BEAT * 2)):
            note = (chord[1:] + (chord[1] + 12,))[[0, 2, 1, 3, 2, 1, 3, 2][k]] + 12
            put(pluck(note), (b + k / 2) * BEAT, 0.34 * energy(b + k / 2), -0.35)
    for b0 in range(4, beats, 8):
        for b, note in TUNE:
            if b0 + b < beats:
                put(pluck(note, 2.4), (b0 + b) * BEAT, 0.5, 0.3)
    for i, note in enumerate((38, 50, 57, 62, 66, 74)):  # last chord, under the end card
        put(pluck(note, END - LAST_CUT), LAST_CUT + i * 0.07, 0.5)
    # room: noise that fades away
    t = np.arange(int(2.2 * RATE)) / RATE
    size = 2 ** int(np.ceil(np.log2(N + len(t))))
    out = np.zeros_like(dry)
    for side in (0, 1):
        room = rng.normal(size=len(t)) * np.exp(-3.2 * t)
        room = np.convolve(room, np.ones(12) / 12, "same")
        room /= np.sqrt((room**2).sum())
        echo = np.fft.irfft(np.fft.rfft(dry[:, side], size) * np.fft.rfft(room, size), size)[:N]
        out[:, side] = dry[:, side] + 0.35 * echo
    out[-RATE:] *= np.linspace(1, 0, RATE)[:, None]
    out *= 0.8 / np.abs(out).max()
    with wave.open("music.wav", "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((out * 32767).astype("<i2").tobytes())
    print("music.wav", round(END, 2), "s")


if __name__ == "__main__":
    main()
