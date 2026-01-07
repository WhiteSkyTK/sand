import pygame
import random
import colorsys

# --- CONFIGURATION ---
WIDTH = 1000
HEIGHT = 700
FPS = 60
UI_HEIGHT = 120 
WORLD_HEIGHT = HEIGHT - UI_HEIGHT

# COLORS
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (100, 100, 100)
DARK_GREY = (30, 30, 30)
BLUE = (50, 150, 255)
YELLOW = (255, 204, 0)
RED = (200, 50, 50)
GREEN = (50, 255, 50)

# ELEMENT TYPES
EMPTY = 0
SAND = 1
WATER = 2
STONE = 3

# STATE
STATE = {
    "sand_size": 3,      # Defaulted to smaller size for "High Res" look
    "brush_size": 5,     # Slightly larger brush to compensate
    "paused": False,
    "current_material": SAND,
    "hue_value": 0.0,
    "fullscreen": False
}

class ElementalSim:
    def __init__(self, width, height, cell_size):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.cols = width // cell_size
        self.rows = height // cell_size
        self.grid = [[None for _ in range(self.cols)] for _ in range(self.rows)]
        self.hue_value = 0.0

    def resize(self, new_size):
        self.cell_size = new_size
        self.cols = self.width // new_size
        self.rows = self.height // new_size
        self.grid = [[None for _ in range(self.cols)] for _ in range(self.rows)]

    def add_particle(self, mx, my, material_type):
        c = mx // self.cell_size
        r = my // self.cell_size
        brush = STATE["brush_size"]
        
        for y in range(-brush, brush + 1):
            for x in range(-brush, brush + 1):
                if x*x + y*y <= brush*brush:
                    nc, nr = c + x, r + y
                    if 0 <= nc < self.cols and 0 <= nr < self.rows:
                        # Only place if empty
                        if self.grid[nr][nc] is None:
                            # Scatter check (Stone is solid cluster, others scatter slightly)
                            if material_type == STONE or random.random() < 0.7:
                                color = self.get_color(material_type)
                                self.grid[nr][nc] = (material_type, color)

    def remove_particle(self, mx, my):
        c = mx // self.cell_size
        r = my // self.cell_size
        brush = STATE["brush_size"]
        for y in range(-brush, brush + 1):
            for x in range(-brush, brush + 1):
                 if x*x + y*y <= brush*brush:
                    nc, nr = c + x, r + y
                    if 0 <= nc < self.cols and 0 <= nr < self.rows:
                        self.grid[nr][nc] = None

    def get_color(self, m_type):
        if m_type == SAND:
            rgb = colorsys.hsv_to_rgb(self.hue_value, 1, 1)
            return (int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255))
        elif m_type == WATER:
            b_val = random.randint(180, 255)
            return (40, 90, b_val)
        elif m_type == STONE:
            g_val = random.randint(60, 100)
            return (g_val, g_val, g_val)
        return WHITE

    def update(self):
        if STATE["paused"]: return
        self.hue_value = (self.hue_value + 0.005) % 1.0

        # PHYSICS LOOP (Bottom-Up)
        # We iterate through every pixel
        for r in range(self.rows - 1, -1, -1):
            for c in range(self.cols):
                cell = self.grid[r][c]
                if cell is None: continue
                
                m_type = cell[0]
                
                # --- GRAVITY LOGIC ---
                # Check directly below
                if r + 1 < self.rows:
                    below = self.grid[r+1][c]
                    
                    # 1. EMPTY? FALL DOWN
                    if below is None:
                        self.grid[r+1][c] = cell
                        self.grid[r][c] = None
                        continue

                    # 2. DENSITY CHECK (Sinking)
                    below_type = below[0]
                    # Stone sinks in Sand & Water
                    # Sand sinks in Water
                    if (m_type == STONE and below_type in (SAND, WATER)) or \
                       (m_type == SAND and below_type == WATER):
                        # SWAP POSITIONS (Sinking)
                        self.grid[r+1][c] = cell
                        self.grid[r][c] = below
                        continue

                    # 3. SLIDING (Diagonals)
                    # If blocked below, try falling side-ways
                    # Stone slides (Gravel), Sand slides (Pile), Water flows (Liquid)
                    dir = random.choice([-1, 1])
                    
                    # Check Diagonal Left/Right
                    # Logic: We can slide into EMPTY or we can sink diagonally into lighter material
                    
                    # Check First Direction
                    if 0 <= c + dir < self.cols:
                        target = self.grid[r+1][c+dir]
                        if target is None:
                            self.grid[r+1][c+dir] = cell
                            self.grid[r][c] = None
                            continue
                        elif (m_type == STONE and target[0] in (SAND, WATER)) or \
                             (m_type == SAND and target[0] == WATER):
                             # Diagonal Swap
                             self.grid[r+1][c+dir] = cell
                             self.grid[r][c] = target
                             continue
                    
                    # Check Second Direction
                    if 0 <= c - dir < self.cols:
                        target = self.grid[r+1][c-dir]
                        if target is None:
                            self.grid[r+1][c-dir] = cell
                            self.grid[r][c] = None
                            continue
                        elif (m_type == STONE and target[0] in (SAND, WATER)) or \
                             (m_type == SAND and target[0] == WATER):
                             self.grid[r+1][c-dir] = cell
                             self.grid[r][c] = target
                             continue

                # --- SIDEWAYS FLOW (Liquids Only) ---
                if m_type == WATER:
                    dir = random.choice([-1, 1])
                    # Try to move strictly left/right if on flat ground
                    if 0 <= c + dir < self.cols:
                        if self.grid[r][c+dir] is None:
                            self.grid[r][c+dir] = cell
                            self.grid[r][c] = None


    def draw(self, screen):
        pygame.draw.rect(screen, BLACK, (0, 0, WIDTH, WORLD_HEIGHT))
        
        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.grid[r][c]
                if cell is not None:
                    # Draw rect
                    pygame.draw.rect(screen, cell[1], 
                                     (c * self.cell_size, r * self.cell_size, self.cell_size, self.cell_size))

# --- UI CLASSES ---
class Button:
    def __init__(self, x, y, w, h, text, m_type):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.m_type = m_type
    
    def is_active(self):
        return STATE["current_material"] == self.m_type

    def draw(self, screen, font):
        color = BLUE if self.is_active() else DARK_GREY
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=5)
        txt = font.render(self.text, True, WHITE)
        screen.blit(txt, txt.get_rect(center=self.rect.center))
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                STATE["current_material"] = self.m_type

class Slider:
    def __init__(self, x, y, w, min_v, max_v, key, label, is_int=False):
        self.rect = pygame.Rect(x, y, w, 20)
        self.min = min_v
        self.max = max_v
        self.key = key
        self.label = label
        self.is_int = is_int
        self.dragging = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos): self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP: self.dragging = False
        
        if self.dragging and event.type == pygame.MOUSEMOTION:
            rel_x = event.pos[0] - self.rect.x
            ratio = max(0, min(1, rel_x / self.rect.width))
            val = self.min + (self.max - self.min) * ratio
            
            if self.is_int: 
                val = int(val)
                if val < 2: val = 2 # Minimum size 2 to prevent crash
            
            if self.key == "sand_size" and val != STATE["sand_size"]:
                STATE["sand_size"] = val
                return True
            STATE[self.key] = val
        return False

    def draw(self, screen, font):
        val = STATE[self.key]
        txt = f"{self.label}: {val}"
        screen.blit(font.render(txt, True, WHITE), (self.rect.x, self.rect.y - 18))
        pygame.draw.rect(screen, DARK_GREY, self.rect)
        handle_x = self.rect.x + ((val - self.min) / (self.max - self.min)) * self.rect.width
        pygame.draw.rect(screen, BLUE, (handle_x - 5, self.rect.y - 5, 10, 30))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Heavy Physics Engine")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 14)
    title_font = pygame.font.SysFont("Arial", 16, bold=True)

    sim = ElementalSim(WIDTH, WORLD_HEIGHT, STATE["sand_size"])

    # UI SETUP
    ui_y = HEIGHT - UI_HEIGHT
    btn_sand = Button(20, ui_y + 40, 80, 40, "SAND", SAND)
    btn_water = Button(110, ui_y + 40, 80, 40, "WATER", WATER)
    btn_stone = Button(200, ui_y + 40, 80, 40, "STONE", STONE)
    buttons = [btn_sand, btn_water, btn_stone]
    
    # Sliders allow smaller sizes now (Min 2)
    sliders = [
        Slider(320, ui_y + 40, 150, 2, 10, "sand_size", "Resolution (Size)", True),
        Slider(320, ui_y + 90, 150, 1, 10, "brush_size", "Brush Size", True)
    ]

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r: 
                    sim = ElementalSim(WIDTH, WORLD_HEIGHT, STATE["sand_size"])
                if event.key == pygame.K_SPACE: STATE["paused"] = not STATE["paused"]
                if event.key == pygame.K_1: STATE["current_material"] = SAND
                if event.key == pygame.K_2: STATE["current_material"] = WATER
                if event.key == pygame.K_3: STATE["current_material"] = STONE

            for b in buttons: b.handle_event(event)
            for s in sliders:
                if s.handle_event(event): sim.resize(STATE["sand_size"])

        # Input
        if pygame.mouse.get_pressed()[0]:
            mx, my = pygame.mouse.get_pos()
            if my < WORLD_HEIGHT: sim.add_particle(mx, my, STATE["current_material"])
        elif pygame.mouse.get_pressed()[2]:
            mx, my = pygame.mouse.get_pos()
            if my < WORLD_HEIGHT: sim.remove_particle(mx, my)

        sim.update()
        sim.draw(screen)

        # UI Draw
        pygame.draw.rect(screen, (20, 20, 30), (0, ui_y, WIDTH, UI_HEIGHT))
        pygame.draw.line(screen, GREY, (0, ui_y), (WIDTH, ui_y), 3)
        
        screen.blit(title_font.render("ELEMENTS", True, YELLOW), (20, ui_y + 10))
        for b in buttons: b.draw(screen, font)
        
        screen.blit(title_font.render("SETTINGS", True, YELLOW), (320, ui_y + 10))
        for s in sliders: s.draw(screen, font)
        
        instr = ["Left Click: Place", "Right Click: Erase", "[R] Clear", "1-3 Select"]
        for i, l in enumerate(instr):
             screen.blit(font.render(l, True, GREY), (550, ui_y + 15 + i*20))

        # FPS
        fps = int(clock.get_fps())
        pygame.draw.rect(screen, BLACK, (WIDTH-80, 10, 70, 30))
        col = GREEN if fps > 30 else RED
        screen.blit(font.render(f"FPS: {fps}", True, col), (WIDTH-70, 15))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()