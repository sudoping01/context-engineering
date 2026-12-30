"""The shots. Copy, change, add. Times are seconds inside the shot, places are metres.

path    where the product drives: Path(points, [(second, metres driven)])
camera  [(second, (x, y, z))], look the same: the point the camera looks at
focus   "hero" or a fixed point
"""

from engine import Path, shot
from places import sunny_hall

shot(
    "wake",
    place=lambda: sunny_hall(0.55),
    path=Path([(-3.0, 0)]),
    hero=dict(wake=1.1, blink=[2.2]),
    camera=[(0, (-1.2, -0.75, 0.62)), (3, (-1.5, -0.65, 0.58))],
    look=[(0, (-2.8, 0, 0.40))],
    lens=42,
    fstop=2.0,
    exposure=0.6,
)
shot(
    "drive",
    place=sunny_hall,
    path=Path([(-3.4, 0), (4.0, 0)], [(0, 0.0), (6, 6.0)], linear=True),
    hero=dict(blink=[1.6]),
    camera=[(0, (-2.6, -5.6, 1.1)), (3.6, (1.0, -5.6, 1.1))],
    look=[(0, (-2.9, 0, 0.9)), (3.6, (0.7, 0, 0.9))],
    lens=30,
    linear=True,
)
shot(
    "arrive",
    place=sunny_hall,
    path=Path([(-1.5, -0.3), (0.4, 0.1), (1.2, 0.6)], [(0, 0.0), (2.0, 2.6)]),
    hero=dict(blink=[2.4]),
    camera=[(0, (3.5, 0.5, 0.80)), (3, (3.2, 0.7, 0.74))],
    look=[(0, (0.9, 0.45, 0.42))],
    lens=32,
    fstop=2.8,
)
