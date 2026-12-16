from grid_func import *
import os
import copy
import time
import Quartz

MAIN_COLORS = {"fire.png", "water.png", "wood.png", "light.png", "dark.png"}
HEART = "heart.png"


def in_board(curr_board, location, move):
    """ Check if given move starting at that location is valid
    args:
        curr_board obj
        location: starting location to swap
        move: direction of swapping
    return;
        True if valid, False otherwise"""

    r_size = len(curr_board)
    c_size = len(curr_board[0])

    new_location = (location[0] + move[0], location[1] + move[1])
    if (-1 < new_location[0] < r_size):
        if (-1 < new_location[1] < c_size):
            return True

    return False


def swap_orb(curr_board, location, move):
    """ Perfom 1 move: swap the two orbs' positions
        args:
            curr_board obj
            location: starting location to swap
            move: direction of swapping"""

    grid = curr_board

    r1, c1 = location[0], location[1]
    r2, c2 = location[0]+move[0], location[1]+move[1]

    grid[r1][c1], grid[r2][c2] = grid[r2][c2], grid[r1][c1]


def flood_fill(curr_board):
    """ move each orb downwards if there are spaces (gravity)
        args:
            curr_board obj"""

    grid = curr_board
    r_size = len(curr_board)
    c_size = len(curr_board[0])

    for j in range(c_size):
        for i in reversed(range(r_size)):
            if (i==0):
                break

            elif (grid[i][j] == 0):
                next_r = i - 1

                while (next_r != -1 and grid[next_r][j] == 0): next_r -= 1
                if (next_r == -1): break

                grid[i][j] = grid[next_r][j]
                grid[next_r][j] = 0


def to_colors(grid):
    """ Convert an Orb grid into a grid of color strings.
        Empty cells and unidentified orbs ("None") become None, so they never match.
        args:
            grid: [][] containing Orbs or 0
        return:
            [][] containing color strings or None"""
    return [[o.c if (o and o.c != "None") else None for o in row] for row in grid]


def find_clears(cg):
    """ Find every cell that belongs to a line of 3+ same-color orbs (horizontal or vertical).
        args:
            cg: [][] of color strings / None (from to_colors)
        return:
            set of (r, c) cells to clear"""
    r_size, c_size = len(cg), len(cg[0])
    cleared = set()

    # row direction
    for r in range(r_size):
        for c in range(c_size - 2):
            col = cg[r][c]
            if col and col == cg[r][c+1] == cg[r][c+2]:
                cleared |= {(r, c), (r, c+1), (r, c+2)}

    # column direction
    for c in range(c_size):
        for r in range(r_size - 2):
            col = cg[r][c]
            if col and col == cg[r+1][c] == cg[r+2][c]:
                cleared |= {(r, c), (r+1, c), (r+2, c)}

    return cleared


def apply_gravity(cg):
    """ Drop orbs down each column to fill empty (None) cells, in place. """
    r_size, c_size = len(cg), len(cg[0])
    for c in range(c_size):
        write = r_size - 1
        for r in range(r_size - 1, -1, -1):
            if cg[r][c] is not None:
                cg[write][c] = cg[r][c]
                write -= 1
        for r in range(write, -1, -1):
            cg[r][c] = None


def clear_match(curr_board):
    """ Remove every 3+ same-color line from an Orb grid, in place.
        args:
            curr_board: [][] containing Orbs or 0
        return:
            number of orbs cleared"""
    cells = find_clears(to_colors(curr_board))
    for r, c in cells:
        curr_board[r][c] = 0
    return len(cells)


def color_pair_distances(cg, target):
    """ Manhattan distance between every pair of target-color orbs on a color grid.
        args:
            cg: [][] of color strings / None (from to_colors)
            target: a color name or a set of color names
        return:
            list of ints, one per pair of target orbs"""
    targets = {target} if isinstance(target, str) else set(target)
    positions = [(r, c) for r in range(len(cg)) for c in range(len(cg[0])) if cg[r][c] in targets]
    return [abs(r1 - r2) + abs(c1 - c2)
            for i, (r1, c1) in enumerate(positions)
            for r2, c2 in positions[i + 1:]]


def fewest_colors(cg):
    """ Return the set of needed colors (5 main + heart) that have the lowest orb count on the board.
        Colors not on the board are ignored. Ties return every tied color.
        args:
            cg: [][] of color strings / None (from to_colors)
        return:
            set of color names (empty if no needed color is on the board)"""
    needed = MAIN_COLORS | {HEART}
    counts = {}
    for row in cg:
        for col in row:
            if col in needed:
                counts[col] = counts.get(col, 0) + 1
    if not counts:
        return {}
    fewest = min(counts.values())
    return {col for col, n in counts.items() if n == fewest}


def color_rank(grid):
    """ Score a board by simulating the chain it produces: clear matches, drop orbs,
        repeat until nothing clears.
        args:
            grid: [][] containing Orbs or 0
        return:
            score: int
            bool: True if the chain clears all 5 main colors and the heart"""
    cg = to_colors(grid)
    score = 0
    cleared_colors = set()

    target = fewest_colors(cg)

    while True:
        cells = find_clears(cg)
        if not cells:
            break

        # distances between target-color orbs before this step
        dists_before = color_pair_distances(cg, target)

        # bonus the first time each needed color is cleared
        for color in {cg[r][c] for r, c in cells}:
            if color in cleared_colors:
                continue
            if color in MAIN_COLORS and not color in cleared_colors:
                score += 120
                cleared_colors.add(color)
            elif color == HEART and not color in cleared_colors:
                score += 40
                cleared_colors.add(color)

        for r, c in cells:
            cg[r][c] = None
        apply_gravity(cg)

        # +150 if the total distance between target-color orbs went down
        dists_after = color_pair_distances(cg, target)
        if dists_before and dists_after and (sum(dists_after) == 4):
            score += 150

    done = MAIN_COLORS <= cleared_colors and HEART in cleared_colors
    if MAIN_COLORS <= cleared_colors:
        score += 200

    return score, done


def beam_search(curr_board, max_depth=25, beam_w=170):
    """Beam search for the drag path (one orb dragged step by step) with the highest chain score.
    args:
        curr_board obj
    return:
        (start_loc, moves, final_grid, score), or None if no move is possible
        start_loc: (r, c) where the drag starts
        moves: [(dr, dc), ...] the direction of each step
        final_grid: [][] containing Orbs after the last move"""

    directions = [(-1,0), (1,0), (0,-1), (0,1)]
    grid0 = [row[:] for row in curr_board.grid]

    r_count = len(grid0)
    c_count = len(grid0[0])

    # colors with the fewest orbs; a drag holding one of these is ranked first
    target = fewest_colors(to_colors(grid0))

    # route = (score, grid, root, cursor, prev_cursor, path)
    #   root: where the drag started, cursor: where the dragged orb is now,
    #   prev_cursor: where it was before the last move (used to block undoing it)
    routes = []
    for r in range(r_count):
        for c in range(c_count):
            routes.append((0, grid0, (r, c), (r, c), None, []))

    best = None  # (score, root, path, grid)

    for _ in range(max_depth):
        candidates = {}

        for _, g, root, cur, prev, path in routes:
            for m in directions:
                nxt = (cur[0] + m[0], cur[1] + m[1])

                # don't undo the last move
                if nxt == prev:
                    continue
                if not in_board(g, cur, m):
                    continue

                ng = [row[:] for row in g]  # Orbs are not mutated, so a row copy is enough
                swap_orb(ng, cur, m)
                new_score, done = color_rank(ng)
                new_path = path + [m]

                if best is None or new_score > best[0]:
                    best = (new_score, root, new_path, ng)

                if done:
                    return root, new_path, ng, new_score

                # rank: holding a target-color orb first, then score
                cg_ng = to_colors(ng)
                holding = cg_ng[nxt[0]][nxt[1]] in target
                rank = (holding, new_score)

                # keep the best-ranked board for each (board colors, cursor) state
                key = (tuple(map(tuple, cg_ng)), nxt)
                if key not in candidates or rank > candidates[key][0]:
                    candidates[key] = (rank, ng, root, nxt, cur, new_path)

        if not candidates:
            break

        # keep only the top beam_w boards
        routes = sorted(candidates.values(), key=lambda x: x[0], reverse=True)[:beam_w]

    if best is None:
        return None
    score, root, path, grid = best
    return root, path, grid, score


def drag_path(root, path, scanned_grid, duration=0.03):
    """Same actions as drag_path, done with pyautogui: click root, hold, drag through path, release.
    args:
        root: (r, c) start cell from beam_search
        path: [(dr, dc), ...] from beam_search
        scanned_grid: the board grid right after scan_orbs()
        duration: seconds for each drag segment"""
    r, c = root
    pyautogui.moveTo(scanned_grid[r][c].x, scanned_grid[r][c].y)
    pyautogui.click()
    time.sleep(0.2)
    pyautogui.mouseDown(button='left')
    try:
        for dr, dc in path:
            r, c = r + dr, c + dc
            # mouseDownUp=False keeps the button held between steps
            pyautogui.dragTo(scanned_grid[r][c].x, scanned_grid[r][c].y,
                             duration=duration, button='left', mouseDownUp=False)
    finally:
        # always release, even if a step fails, so the button isn't left held
        pyautogui.mouseUp(button='left')


