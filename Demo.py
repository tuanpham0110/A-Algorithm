import pygame
import heapq
import time

# =======================
# CONFIG
# =======================
CELL = 60
FPS = 60
FRAME_DELAY = 0.04    # tốc độ vẽ frame
EXPAND_DELAY = 0.08   # tốc độ khi "Step" tăng (expand)

COL_BG = (245, 245, 245)
COL_GRID = (210, 210, 210)

COL_WALL = (45, 45, 45)       # obstacle
COL_OPEN = (255, 220, 120)    # OPEN (vàng)
COL_CLOSED = (185, 185, 185)  # CLOSED (xám)
COL_PATH = (120, 200, 255)    # PATH (xanh)
COL_TEXT = (20, 20, 20)

# =======================
# MAP: '.' free, '#' wall, 'S', 'G'
# Bạn thay đúng map bài của bạn
# =======================
GRID_STR = [
    "..........",
    ".#####....",
    "....####..",
    "S......#.G",
    "....####..",
    ".#####....",
    "..........",
    "..........",
]

R = len(GRID_STR)
C = len(GRID_STR[0])
INF = 10**18

def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def find_points(grid):
    s = g = None
    for i in range(R):
        for j in range(C):
            if grid[i][j] == 'S': s = (i, j)
            if grid[i][j] == 'G': g = (i, j)
    return s, g

def reconstruct(parent, start, goal):
    path = []
    cur = goal
    while cur != start and cur in parent:
        path.append(cur)
        cur = parent[cur]
    path.append(start)
    path.reverse()
    return path

# =======================
# PYGAME INIT
# =======================
pygame.init()
W = C * CELL
H = R * CELL + 60
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("A* Progress (Your Map)")
font = pygame.font.SysFont("Arial", 22, bold=True)

def pump_events():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
    return True

def draw(grid, open_set, closed_set, path_set, start, goal, step, total_steps):
    screen.fill(COL_BG)

    for i in range(R):
        for j in range(C):
            x, y = j * CELL, i * CELL
            rect = pygame.Rect(x, y, CELL, CELL)

            ch = grid[i][j]
            color = COL_BG

            if ch == '#':
                color = COL_WALL
            elif (i, j) in path_set:
                color = COL_PATH
            elif (i, j) in closed_set:
                color = COL_CLOSED
            elif (i, j) in open_set:
                color = COL_OPEN

            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, COL_GRID, rect, 1)

            if (i, j) == start:
                t = font.render("S", True, COL_TEXT)
                screen.blit(t, (x + CELL//2 - t.get_width()//2, y + CELL//2 - t.get_height()//2))
            elif (i, j) == goal:
                t = font.render("G", True, COL_TEXT)
                screen.blit(t, (x + CELL//2 - t.get_width()//2, y + CELL//2 - t.get_height()//2))

    bar = pygame.Rect(0, R * CELL, W, 60)
    pygame.draw.rect(screen, (255, 240, 180), bar)

    info = f"Step {step}/{total_steps}"
    text = font.render(info, True, COL_TEXT)
    screen.blit(text, (10, R * CELL + 18))

    pygame.display.flip()

# =======================
# A* + RECORD FRAMES
# Frame = (open_set, closed_set, path_set, step_count)
# step_count chỉ tăng khi expand
# =======================
grid = GRID_STR
start, goal = find_points(grid)
if start is None or goal is None:
    raise SystemExit("Map must contain S and G")

gScore = [[INF] * C for _ in range(R)]
parent = {}
open_heap = []
open_set = set()
closed_set = set()
path_set = set()

gScore[start[0]][start[1]] = 0
heapq.heappush(open_heap, (manhattan(start, goal), 0, start))
open_set.add(start)

dirs = [(-1,0), (1,0), (0,-1), (0,1)]

frames = []
expand_steps = 0

def snapshot(step_count):
    frames.append((set(open_set), set(closed_set), set(path_set), step_count))

snapshot(expand_steps)

found = False

while open_heap:
    f, g, cur = heapq.heappop(open_heap)
    if cur in closed_set:
        continue

    # EXPAND: pop -> CLOSED (Step +1)
    open_set.discard(cur)
    closed_set.add(cur)
    expand_steps += 1
    snapshot(expand_steps)

    if cur == goal:
        found = True
        break

    cr, cc = cur
    for dr, dc in dirs:
        nr, nc = cr + dr, cc + dc
        if not (0 <= nr < R and 0 <= nc < C):
            continue
        if grid[nr][nc] == '#':
            continue
        if (nr, nc) in closed_set:
            continue

        tentative_g = gScore[cr][cc] + 1
        if tentative_g < gScore[nr][nc]:
            gScore[nr][nc] = tentative_g
            parent[(nr, nc)] = (cr, cc)
            fn = tentative_g + manhattan((nr, nc), goal)
            heapq.heappush(open_heap, (fn, tentative_g, (nr, nc)))
            open_set.add((nr, nc))

    # frame phụ sau khi thêm neighbor (KHÔNG tăng Step)
    snapshot(expand_steps)

# reveal path (KHÔNG tăng Step)
if found:
    path = reconstruct(parent, start, goal)
    for p in path:
        path_set.add(p)
        snapshot(expand_steps)

TOTAL_STEPS = expand_steps  # chuẩn như ảnh (52/52)

# =======================
# PLAY ANIMATION
# =======================
clock = pygame.time.Clock()
idx = 0
running = True
last = time.time()

while running:
    running = pump_events()
    clock.tick(FPS)

    now = time.time()
    # nếu frame này làm step tăng => delay lâu hơn
    if idx < len(frames):
        o, cl, pa, step_now = frames[idx]
        prev_step = frames[idx-1][3] if idx > 0 else step_now
        delay = EXPAND_DELAY if step_now != prev_step else FRAME_DELAY

        if now - last >= delay:
            last = now
            draw(grid, o, cl, pa, start, goal, step_now, TOTAL_STEPS)
            idx += 1
    else:
        # giữ frame cuối
        o, cl, pa, step_now = frames[-1]
        draw(grid, o, cl, pa, start, goal, step_now, TOTAL_STEPS)
        time.sleep(0.02)

pygame.quit()
