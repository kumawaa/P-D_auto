import Quartz
from PIL import Image, ImageDraw
import pyautogui
import time
import os
import numpy as np
import matplotlib.pyplot as plt
import cv2 as cv


COLS, ROWS = 6, 5
LEFT_MARGIN   = 8
RIGHT_MARGIN  = 8
BOTTOM_MARGIN = 8

def ability_availability(x, y, w, l, up_threshold=5.5):
    """Return [available_1, ..., available_6] for ability slots 1-6 (left to right).

    A portrait sits higher when its skill is available and lower when it is not.
    The top edge of each portrait is found from the strongest horizontal edge near
    the top of its grid box. Its offset below the box top is measured in points:
    up  (available)     ~3.5 pt
    down (not available) ~7.5 to 10.5 pt
    A slot is available when its offset is below `up_threshold`.
    """
    _, cells = generate_grid(x, y, w, l)
    boxes = get_grid_monsters(cells)
    img = capture_region(x, y, w, l)
    s = img.width / w                              # 2.0 on Retina
    gray = np.asarray(img.convert("L")).astype(float)

    available = []
    for c in range(COLS):
        left, top, right, _ = boxes[(c, 0)]
        l0, r0 = int((left - x) * s), int((right - x) * s)
        a = int(l0 + 0.2 * (r0 - l0))              # middle 60% of the column
        b = int(l0 + 0.8 * (r0 - l0))
        t0 = int((top - y - 25) * s)               # search band around the box top
        t1 = int((top - y + 25) * s)
        band = gray[t0:t1, a:b]
        edge = np.abs(np.diff(band, axis=0)).mean(axis=1)
        edge_row = t0 + int(edge.argmax())         # pixel row of the top edge
        offset_pt = edge_row / s - (top - y)       # points below the box top
        available.append(bool(offset_pt < up_threshold))

    return available



def find_window(name="iPhone Mirroring"):
    """Find the first on-screen window whose owner name contains `name`.

    Args:
        name: Substring to match against the window's owner name.

    Returns:
        A tuple (x, y, width, height) with the window's screen bounds,
        or None if no matching window is on screen.
    """

    for w in Quartz.CGWindowListCopyWindowInfo(Quartz.kCGWindowListOptionOnScreenOnly, Quartz.kCGNullWindowID):
        if name in (w.get("kCGWindowOwnerName") or ""):
            b = w["kCGWindowBounds"]
            return b["X"], b["Y"], b["Width"], b["Height"]


def generate_grid(x, y, width, length):
    """Compute the screen-space coordinates of each cell in the game board.

    The board spans the window's width minus the left/right margins and sits
    above the bottom margin. Cells are square, sized by the board width.

    Args:
        x: Left edge of the window in screen coordinates.
        y: Top edge of the window in screen coordinates.
        width: Window width in points.
        length: Window height in points.

    Returns:
        A tuple (board_top, cells) where board_top is the y-coordinate of the
        top of the board and cells maps each (col, row) index to a
        (left, top, right, bottom) rectangle in screen coordinates.
    """
    board_left = x + LEFT_MARGIN
    board_w = width - LEFT_MARGIN - RIGHT_MARGIN
    cell = board_w / COLS
    board_top = y + length - BOTTOM_MARGIN - ROWS * cell
    cells = {}
    for r in range(ROWS):
        for c in range(COLS):
            left = board_left + c * cell
            top = board_top + r * cell
            cells[(c, r)] = (round(left), round(top), round(left + cell), round(top + cell))
    return board_top, cells


def capture_region(x, y, width, length):
    """Take a screenshot of an on-screen rectangle.

    Args:
        x: Left edge of the region in screen coordinates.
        y: Top edge of the region in screen coordinates.
        width: Region width in points.
        length: Region height in points.

    Returns:
        A PIL Image in RGB mode. On Retina displays its pixel size is larger
        than `width` x `length` by the backing scale factor.
    """
    rect = Quartz.CGRectMake(x, y, width, length)
    cg = Quartz.CGWindowListCreateImage(
        rect,
        Quartz.kCGWindowListOptionOnScreenOnly,
        Quartz.kCGNullWindowID,
        Quartz.kCGWindowImageDefault,
    )
    w = Quartz.CGImageGetWidth(cg)
    h = Quartz.CGImageGetHeight(cg)
    bpr = Quartz.CGImageGetBytesPerRow(cg)
    data = Quartz.CGDataProviderCopyData(Quartz.CGImageGetDataProvider(cg))
    return Image.frombuffer("RGBA", (w, h), data, "raw", "BGRA", bpr, 1).convert("RGB")


def show_grid(x, y, width, length, out="grid_check.png"):
    """Capture a window, overlay the board grid with cell labels, and open it.

    Draws a red rectangle and a "col,row" label over each cell, saves the
    annotated image to `out`, opens it in Preview, and prints its size and
    the scale factor between screen points and image pixels.

    Args:
        x: Left edge of the window in screen coordinates.
        y: Top edge of the window in screen coordinates.
        width: Window width in points.
        length: Window height in points.
        out: Path to save the annotated PNG to.
    """
    img = capture_region(x, y, width, length)
    scale = img.width / width          # 2.0 on Retina
    _, cells = generate_grid(x, y, width, length)
    
    draw = ImageDraw.Draw(img)
    for (c, r), (l, t, rt, b) in cells.items():
        box = [(l - x) * scale, (t - y) * scale, (rt - x) * scale, (b - y) * scale]
        draw.rectangle(box, outline=(255, 0, 0), width=2)
        draw.text((box[0] + 4, box[1] + 4), f"{c},{r}", fill=(255, 255, 255))

    grid_monsters = get_grid_monsters(cells)
    for (c, r), (l, t, rt, b) in grid_monsters.items():
        box = [(l - x) * scale, (t - y) * scale, (rt - x) * scale, (b - y) * scale]
        draw.rectangle(box, outline=(255, 0, 0), width=2)
        draw.text((box[0] + 4, box[1] + 4), f"{c},{r}", fill=(255, 255, 255))

    img.save(out)
    img.show()                         # opens in Preview
    print("image size:", img.size, "scale:", scale)


def mouse_position():
    """Return where my mouse is on screen
    Stop returning mouse position once ESCAPE is pressed"""

    print('Press Ctrl-C to quit.')
    try:
        while True:
            x, y = pyautogui.position()
            positionStr = 'X: ' + str(x).rjust(4) + ' Y: ' + str(y).rjust(4)
            print(positionStr, end='')
            print('\b' * len(positionStr), end='', flush=True)
    except KeyboardInterrupt:
        print('\n')


def print_cells(x, y, width, length,print=False):
    """print and return the cells"""
    _,cells = generate_grid(x, y, width, length,)

    if (print): {print(cells)}

    return cells


def get_grid_monsters(cells):
    """Return a monster box above each column of the top row.

    Each box spans the column's width and extends upward from the top row.
    The -25 / -27 offsets are hand-tuned pixel adjustments.
    """
    grid_monsters = {}

    for c in range(COLS):
        cell = cells.get((c,0))
        cell_h = cell[3] - cell[1]
        grid_monsters[(c,0)] = (cell[0], cell[1]-25-cell_h, cell[2], cell[3]-27-cell_h)

    return grid_monsters


def get_grid_monsters_center(cells):
    """return center of each monster box
    Args:
        cells: initial grid of the board
        out: dictionary, key = i (left2right accordingly), values = x,y of i"""
    grid_monsters = get_grid_monsters(cells)
    center = {}

    for c in range(COLS):
        l, t, rt, b = grid_monsters.get((c,0))
        center[c] = ((l+rt)/2, (t+b)/2)

    return center


def get_orbs_center(cells):
    """return center of each orb box
        Args:
            cells: initial grid of the board
            out: dictionary, key = (c,r), values = x,y of i"""
    center = {}

    for r in range(ROWS):
            for c in range(COLS):
                l, t, rt, b = cells.get((c,r))
                center[(c,r)] = ((l+rt)/2, (t+b)/2)

    return center


def drag_orb(start, end, duration=0.15):
    """Press on the start cell, move to the end cell while held, then release.

    Args:
        start: (x, y) screen coordinates to press on.
        end: (x, y) screen coordinates to release on.
        hold: Seconds to wait after pressing before moving, so the game registers the grab.
        duration: Seconds the move from start to end takes.
    """

    pyautogui.moveTo(start[0], start[1])
    pyautogui.dragTo(end[0], end[1], duration=duration,button='left')
    pyautogui.mouseUp(button='left')


def end_movement(x, y, w, l):
    """Determine whether the orb-moving phase or game is done
    args: 
        x, y, w, l: board sizes
        return: True (orb-moving available), False (game done)"""

    cell = (w - LEFT_MARGIN - RIGHT_MARGIN) / COLS
    board_top = y + l - BOTTOM_MARGIN - ROWS * cell
    board_h = ROWS * cell
    
    while True:
            
            done = 130
            img_PIL = np.array(capture_region(x,board_top,w,board_h))

            hsv1 = cv.cvtColor(img_PIL,cv.COLOR_RGB2HSV)
            cropped1 = hsv1[:,:,2].mean()
            print(cropped1)
            time.sleep(1)

            if cropped1 > done :
                print("done")
                return True
            else:
                continue
            

def check_awak_lock(x,y,w,l):
    """Check if awakening abilites are locked
    args: 
            x, y, w, l: board sizes
            return: True (awakening locked), False (not locked)"""
    path = os.getcwd()+"/Gameplay_data/"
    test_board = np.array(capture_region(x,y,w,l))
    test_board = cv.cvtColor(test_board,cv.COLOR_BGR2RGB)
    needle_img = cv.imread(path+"awakenX.png")

    result = cv.matchTemplate(test_board,needle_img,cv.TM_CCOEFF_NORMED)
    _, max_val, _, _ = cv.minMaxLoc(result)

    threshold = 0.8
    if max_val>=threshold:
        print('found')
        return True
    
    else:
        print('not found')
        return False
    

def img2hsvp(img):
    """ convert given img from BGR to HSV, and also removing white glares (borders) and turn them into black
    arg: 
        img"""
    
    hsv = cv.cvtColor(img, cv.COLOR_BGR2HSV_FULL)
    # Shift hue by +10 so red wraps cleanly around 0 (FULL hue scale is 0..255)
    hsv[:, :, 0] = (hsv[:, :, 0].astype(np.int16) + 10) % 256
    h, s, v = cv.split(hsv)

    # Mask to ignore white glare and dark borders
    mask = (s > 100) & (v > 100)
    valid_h = h[mask]

    if valid_h.size == 0:
        return None, None, None

    p10, median, p90 = np.percentile(valid_h, [10, 50, 90])
    return p10, median, p90
