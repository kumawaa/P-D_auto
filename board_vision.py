"""Read the orb board from a screenshot.

Each cell is classified by its median HSV color against reference samples.
Only PIL and numpy are needed (both are already project dependencies).
"""

import numpy as np

ROWS, COLS = 5, 6

# Reference samples in PIL's HSV scale (H, S, V each 0-255).
# Hues were measured on the iPhone Mirroring recording; hearts have two
# looks (plain tile and tile with a "+"), so each label may have several samples.
REFERENCES = {
    "fire":  [(8, 185, 245)],
    "water": [(146, 175, 250)],
    "wood":  [(99, 160, 185)],
    "light": [(38, 165, 243)],
    "dark":  [(208, 137, 170)],
    "heart": [(224, 129, 254)],
    #, (231, 176, 230)
}


def _hue_distance(a, b):
    """Circular distance between two hues on the 0-255 scale."""
    d = abs(a - b) % 256
    return min(d, 256 - d)


def _distance(hsv, ref):
    h, s, v = hsv
    rh, rs, rv = ref
    return _hue_distance(h, rh) / 32 + abs(s - rs) / 64 + abs(v - rv) / 64


def classify_hsv(hsv):
    """Return (label, margin) for one median HSV color.

    margin is the gap between the best and second-best label distance; a
    small margin means the cell is ambiguous (e.g. mid-animation).
    """
    # best distance per label, then sort: best label first, runner-up second
    per_label = {
        label: min(_distance(hsv, ref) for ref in samples)
        for label, samples in REFERENCES.items()
    }
    ranked = sorted(per_label.items(), key=lambda kv: kv[1])
    (best_label, best), (_, second) = ranked[0], ranked[1]
    return best_label, second - best


def cell_boxes(width, height):
    """Pixel boxes (left, top, right, bottom) for each (col, row) of a board image."""
    cw, ch = width / COLS, height / ROWS
    boxes = {}
    for r in range(ROWS):
        for c in range(COLS):
            boxes[(c, r)] = (round(c * cw), round(r * ch),
                             round((c + 1) * cw), round((r + 1) * ch))
    return boxes


def read_board(board_img):
    """Classify every orb in a PIL image that contains only the board.

    Returns:
        grid: ROWS x COLS list of label strings, grid[row][col]
        min_margin: smallest classification margin; low values mean
                    the read is unreliable and the caller should re-capture
    """
    hsv_img = board_img.convert("HSV")
    grid = [[None] * COLS for _ in range(ROWS)]
    min_margin = float("inf")
    for (c, r), (l, t, rt, b) in cell_boxes(*hsv_img.size).items():
        # sample the middle 40% of the cell to avoid borders and shadows
        w, h = rt - l, b - t
        patch = np.asarray(hsv_img.crop((l + int(0.3 * w), t + int(0.3 * h),
                                         l + int(0.7 * w), t + int(0.7 * h))))
        median = tuple(int(v) for v in np.median(patch.reshape(-1, 3), axis=0))
        label, margin = classify_hsv(median)
        grid[r][c] = label
        min_margin = min(min_margin, margin)
    return grid, min_margin


def frames_stable(prev, cur, threshold=2.0):
    """True when two board screenshots are nearly identical (animation finished)."""
    a = np.asarray(prev.convert("L"), dtype=np.float32)
    b = np.asarray(cur.convert("L"), dtype=np.float32)
    return np.abs(a - b).mean() < threshold
