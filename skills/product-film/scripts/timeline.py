"""The order of the film: shot name and length in beats. Music and cuts both read this file."""

FPS = 24
BEAT = 0.6  # seconds, 100 beats per minute
SHOTS = [("wake", 5), ("drive", 6), ("arrive", 5)]
END_CARD = 5  # beats
TITLE = "Product name"
SUBTITLE = ""  # for example a web address
LOGO = ""  # path of a PNG with a transparent background, or empty


def table():
    """[(shot, start, end)] in seconds, end of the last shot, end of the film"""
    rows, beat = [], 0
    for name, beats in SHOTS:
        rows.append((name, beat * BEAT, (beat + beats) * BEAT))
        beat += beats
    return rows, beat * BEAT, (beat + END_CARD) * BEAT


def frames(seconds):
    return round(seconds * FPS)


def frame_count(name):
    """Cuts are rounded on the whole film, so sound and picture never drift apart."""
    start, end = next((a, b) for n, a, b in table()[0] if n == name)
    return frames(end) - frames(start)
