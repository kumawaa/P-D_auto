from grid_func import *

class board:

    def __init__(self):
        x_coord, y_coord, width, length = find_window()
        self.x = x_coord
        self.y = y_coord
        self.w = width
        self.l = length
        self.abilitiesTF = ability_availability(x_coord,y_coord,width,length)

        self.templates = self.load_orb_templates()
        # orb state: {(c, r): orb_name or None} for every cell
        self.orbs = {}
        self.update_orbs()


    def update_abs_availability (self):
        available = ability_availability(self.x,self.y,self.w,self.l)
        self.abilitiesTF = available

        return self.abilitiesTF


    def load_orb_templates(self, folder=None):
        """Load every orb image in `folder` as a BGRA array, keyed by orb name (file name without .png).

        The alpha channel is kept so matching can ignore the transparent background.
        """
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Gameplay_data", "orbs")
        templates = {}
        for fname in sorted(os.listdir(folder)):
            if fname.lower().endswith(".png"):
                img = cv.imread(os.path.join(folder, fname), cv.IMREAD_UNCHANGED)
                if img is not None and img.ndim == 3 and img.shape[2] == 4:
                    templates[os.path.splitext(fname)[0]] = img
                elif img is not None and img.ndim == 3:
                    templates[os.path.splitext(fname)[0]] = cv.cvtColor(img, cv.COLOR_BGR2BGRA)
        return templates


    def match_orbs_in_image(self, board_bgr, cell_px, threshold=0.7, pad=4):
        """Find which orb (if any) sits in each cell of a board image.

        Each orb template is resized to the cell's pixel size and slid over the cell
        (plus `pad` pixels of slack on every side). Only the orb's opaque pixels
        (alpha > 0) are compared, so the transparent background is ignored. The
        best masked squared-difference match across all templates decides the orb.
        The score is 1 - normalized squared difference, so 1.0 is a perfect match.

        Args:
            board_bgr: board screenshot as a BGR numpy array.
            cell_px: {(c, r): (left, top, right, bottom)} cell rectangles in pixels of board_bgr.
            threshold: minimum match score (0-1) to accept a cell as holding an orb.
            pad: extra pixels searched around each cell.

        Returns:
            {(c, r): (orb_name, score)} for cells whose best score >= threshold.
            Empty cells are left out.
        """
        H, W = board_bgr.shape[:2]
        resized = {}                                   # (w, h) -> {name: template}
        orbs = {}

        for (c, r), (l, t, rt, b) in cell_px.items():
            cw, ch = int(rt - l), int(b - t)
            if (cw, ch) not in resized:
                sized = {}
                for name, tmpl in self.templates.items():
                    t4 = cv.resize(tmpl, (cw, ch), interpolation=cv.INTER_AREA)
                    mask = np.where(t4[:, :, 3] > 127, 255, 0).astype(np.uint8)
                    sized[name] = (t4[:, :, :3], mask)
                resized[(cw, ch)] = sized

            y0, y1 = max(0, int(t) - pad), min(H, int(b) + pad)
            x0, x1 = max(0, int(l) - pad), min(W, int(rt) + pad)
            region = board_bgr[y0:y1, x0:x1]
            if region.shape[0] < ch or region.shape[1] < cw:
                continue
    
            best_name, best_score = None, -1.0
            for name, (tmpl, mask) in resized[(cw, ch)].items():
                res = cv.matchTemplate(region, tmpl, cv.TM_SQDIFF_NORMED, mask=mask)
                score = 1.0 - cv.minMaxLoc(res)[0]    # best (lowest) squared diff
                if score > best_score:
                    best_name, best_score = name, score

            if best_name is not None and best_score >= threshold:
                orbs[(c, r)] = (best_name, float(best_score))

        return orbs


    def scan_orbs(self, threshold=0.7):
        """Capture the board on screen and return which orb is in each cell.

        Returns:
            {(c, r): (orb_name, score)} for cells holding an orb.
        """
        img = capture_region(self.x, self.y, self.w, self.l)
        scale = img.width / self.w                     # 2.0 on Retina
        board_bgr = cv.cvtColor(np.array(img), cv.COLOR_RGB2BGR)

        _, cells = generate_grid(self.x, self.y, self.w, self.l)
        cell_px = {
            key: ((l - self.x) * scale, (t - self.y) * scale, (rt - self.x) * scale, (b - self.y) * scale)
            for key, (l, t, rt, b) in cells.items()
        }
        return self.match_orbs_in_image(board_bgr, cell_px, threshold)


    def update_orbs(self, threshold=0.7):
        """Rescan the board and store the orb in every cell.

        Call this whenever the board may have changed. Afterwards self.orbs maps
        every (c, r) to its orb name, or None for an empty cell.

        Returns:
            self.orbs
        """
        found = self.scan_orbs(threshold)
        self.orbs = {(c, r): (found[(c, r)][0] if (c, r) in found else None)
                     for r in range(ROWS) for c in range(COLS)}
        return self.orbs

