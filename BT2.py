import heapq
import tkinter as tk

ROWS, COLS = 8, 10
CELL = 55
DELAY_MS = 1600

S = (3, 0)
G = (3, 9)

obstacles = {
    (1,1),(1,2),(1,3),(1,4),(1,5),
    (2,4),(2,5),(2,6),(2,7),
    (3,7),
    (4,4),(4,5),(4,6),(4,7),
    (5,1),(5,2),(5,3),(5,4),(5,5)
}

def h(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def astar_collect_frames():
    pq = []
    heapq.heappush(pq, (h(S, G), 0, S))
    g = {S: 0}
    parent = {S: None}

    open_set = {S}
    closed_set = set()

    frames = []

    while pq:
        _, _, cur = heapq.heappop(pq)
        if cur in closed_set:
            continue

        open_set.discard(cur)
        closed_set.add(cur)

        frames.append((set(open_set), set(closed_set), None))

        if cur == G:
            break

        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = cur[0] + dr, cur[1] + dc
            nxt = (nr, nc)

            if not (0 <= nr < ROWS and 0 <= nc < COLS):
                continue
            if nxt in obstacles or nxt in closed_set:
                continue

            new_g = g[cur] + 1
            if nxt not in g or new_g < g[nxt]:
                g[nxt] = new_g
                f = new_g + h(nxt, G)
                heapq.heappush(pq, (f, new_g, nxt))
                parent[nxt] = cur
                open_set.add(nxt)

    if G in parent:
        path = set()
        cur = G
        while cur is not None:
            path.add(cur)
            cur = parent[cur]
        frames.append((set(open_set), set(closed_set), path))

    return frames

frames = astar_collect_frames()

COLOR_FREE   = "white"
COLOR_WALL   = "#2b2b2b"
COLOR_OPEN   = "#7ec8ff"
COLOR_CLOSED = "#b0b0b0"
COLOR_PATH   = "#ffd54f"
COLOR_SG     = "white"

root = tk.Tk()
root.title("A* Progress (Your Map)")

canvas = tk.Canvas(root, width=COLS*CELL, height=ROWS*CELL, bg="white")
canvas.pack()

rects = {}
for r in range(ROWS):
    for c in range(COLS):
        x1, y1 = c*CELL, r*CELL
        x2, y2 = x1 + CELL, y1 + CELL
        rect = canvas.create_rectangle(x1, y1, x2, y2, outline="black", width=1, fill=COLOR_FREE)
        rects[(r, c)] = rect

def draw_label(pos, text):
    r, c = pos
    x = c*CELL + CELL/2
    y = r*CELL + CELL/2
    canvas.create_text(x, y, text=text, font=("Arial", 22, "bold"), fill="black")

draw_label(S, "S")
draw_label(G, "G")

def paint(open_set, closed_set, path):
    for r in range(ROWS):
        for c in range(COLS):
            p = (r, c)
            if p in obstacles:
                canvas.itemconfig(rects[p], fill=COLOR_WALL)
            else:
                canvas.itemconfig(rects[p], fill=COLOR_FREE)

    for p in closed_set:
        if p not in obstacles and p != S and p != G:
            canvas.itemconfig(rects[p], fill=COLOR_CLOSED)

    for p in open_set:
        if p not in obstacles and p != S and p != G:
            canvas.itemconfig(rects[p], fill=COLOR_OPEN)

    if path:
        for p in path:
            if p not in obstacles and p != S and p != G:
                canvas.itemconfig(rects[p], fill=COLOR_PATH)

    canvas.itemconfig(rects[S], fill=COLOR_SG)
    canvas.itemconfig(rects[G], fill=COLOR_SG)

step_text = canvas.create_text(10, 10, anchor="nw", text="", font=("Arial", 12, "bold"), fill="black")

def animate(i=0):
    if i >= len(frames):
        return
    open_set, closed_set, path = frames[i]
    paint(open_set, closed_set, path)
    canvas.itemconfig(step_text, text=f"Step {i+1}/{len(frames)}")
    root.after(DELAY_MS, lambda: animate(i+1))

animate()
root.mainloop()