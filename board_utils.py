from grid_func import *

class Orb:

    def __init__(self,l,t,rt,b,color,img):
        self.x = (l+rt)/2
        self.y = (t+b)/2
        self.c = color
        self.img = img
        

class board:

    def __init__(self):
        x_coord, y_coord, width, length = find_window()
        self.x = x_coord
        self.y = y_coord
        self.w = width
        self.l = length
        self.templates = self.load_orbs()

        self.abilitiesTF = ability_availability(x_coord,y_coord,width,length)
        self.grid = [[0 for _ in range(6)] for _ in range(5)]
        self.scan_orbs()


    def update_abs_availability (self):
        available = ability_availability(self.x,self.y,self.w,self.l)
        self.abilitiesTF = available

        return self.abilitiesTF


    def load_orbs(self):
        
        # Get all the possible normal orbs and store them in templates
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Gameplay_data", "orbs")
        templates = {}
        for fname in sorted(os.listdir(folder)):
            if fname.lower().endswith(".png"):
                img = cv.imread(os.path.join(folder, fname))
                p10, median, p90 = img2hsvp(img)
                if median is None:
                    continue
                templates[fname] = median

        return templates

    
    def scan_orbs(self):
        _, cells = generate_grid(self.x, self.y, self.w, self.l)
        # capture_region returns RGB (PIL); templates come from cv.imread, which is BGR.
        # Convert so both sides use the same channel order before comparing hues.
        board_img = cv.cvtColor(np.array(capture_region(self.x, self.y, self.w, self.l)), cv.COLOR_RGB2BGR)
        scale = board_img.shape[1] / self.w

        for k, v in cells.items():
            x1 = round((v[0] - self.x) * scale)
            y1 = round((v[1] - self.y) * scale)
            x2 = round((v[2] - self.x) * scale)
            y2 = round((v[3] - self.y) * scale)
            
            orb_board_img = board_img[y1:y2, x1:x2]

            # Compute once per cell instead of once per template
            p10, median, p90 = img2hsvp(orb_board_img)

            if median is None:
                self.grid[k[1]][k[0]] = Orb(v[0], v[1], v[2], v[3], "None", orb_board_img)
                continue

            # Pick the template whose median hue is closest (hue is circular, so wrap the distance)
            best_name, best_dist = "None", float("inf")
            for fname, tmedian in self.templates.items():
                d = abs(median - tmedian)
                d = min(d, 256 - d)  # hue is 0..255 in FULL scale and wraps
                if d < best_dist:
                    best_name, best_dist = fname, d

            self.grid[k[1]][k[0]] = Orb(v[0], v[1], v[2], v[3], best_name, orb_board_img)


def grid_to_image(grid, cell_size=96, bg=(30, 30, 30)):
    """Draw a [][] grid of Orbs as an image, using the orb pictures in Gameplay_data/orbs.
    args:
        grid: [][] containing Orbs (Orb.c is the orb's image filename) or 0 for empty
        cell_size: width and height of each cell in pixels
        bg: background color for empty cells and unidentified orbs
    """
    orb_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Gameplay_data", "orbs")
    rows, cols = len(grid), len(grid[0])
    img = Image.new("RGB", (cols * cell_size, rows * cell_size), bg)

    tiles = {}  # filename -> resized orb picture, loaded once
    for r in range(rows):
        for c in range(cols):
            o = grid[r][c]
            if not o or o.c == "None":
                continue
            if o.c not in tiles:
                tiles[o.c] = Image.open(os.path.join(orb_dir, o.c)).convert("RGBA").resize((cell_size, cell_size))
            img.paste(tiles[o.c], (c * cell_size, r * cell_size), tiles[o.c])

    img.show()  # opens the picture in the default viewer (Preview on macOS)



        