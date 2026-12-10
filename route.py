"""E-way router.  python route.py Rice_442 MEC_205 [map.png]"""
import csv, heapq, math, sys
from collections import deque

METERS_PER_PIXEL = 0.4   # PLACEHOLDER: calibrate against one real distance
WALK_SPEED = 1.3         # m/s
INDOOR_WEIGHT = 0.3      # "most AC" mode
STAIRS_UP, STAIRS_DOWN = 15, 12            # s per floor
ELEVATOR_WAIT, ELEVATOR_FLOOR = 30, 10     # s

def load():
    nodes = {r["id"]: r for r in csv.DictReader(open("nodes.csv"))}
    level = lambda n: 0 if nodes[n]["floor"] == "B" else int(nodes[n]["floor"])
    def meters(a, b):
        return METERS_PER_PIXEL * math.dist(*[(float(nodes[n]["x"]), float(nodes[n]["y"])) for n in (a, b)])
    graph = {n: [] for n in nodes}
    for r in csv.DictReader(open("edges.csv")):
        for a, b in ((r["from"], r["to"]), (r["to"], r["from"])):
            rise = level(b) - level(a)
            if r["measured_seconds"]:
                sec = float(r["measured_seconds"])
            elif r["kind"] == "stairs":
                sec = abs(rise) * (STAIRS_UP if rise > 0 else STAIRS_DOWN)
            elif r["kind"] == "elevator":
                sec = ELEVATOR_WAIT + abs(rise) * ELEVATOR_FLOOR
            else:
                sec = meters(a, b) / WALK_SPEED * (1.5 if r["kind"] == "outdoor_stairs" else 1)
            graph[a].append((b, dict(r, seconds=sec)))
    return nodes, graph, meters

COSTS = {
    "fastest":    lambda e: e["seconds"],
    "accessible": lambda e: e["seconds"] if e["accessible"] == "1" else None,
    "most_ac":    lambda e: e["seconds"] * (INDOOR_WEIGHT if e["indoor"] == "1" else 1),
    "least_ac":   lambda e: e["seconds"] * (3 if e["indoor"] == "1" else 1),
}

def best_first(graph, start, goal, cost, h=lambda n: 0):   # h = 0 is UCS
    frontier, best, done = [(h(start), 0, start, [start])], {start: 0}, set()
    while frontier:
        _, g, n, path = heapq.heappop(frontier)
        if n in done: continue
        done.add(n)
        if n == goal: return path, len(done)
        for m, e in graph[n]:
            c = cost(e)
            if c is not None and g + c < best.get(m, math.inf):
                best[m] = g + c
                heapq.heappush(frontier, (g + c + h(m), g + c, m, path + [m]))
    return None, len(done)

def bfs(graph, start, goal, cost):
    queue, seen, count = deque([[start]]), {start}, 0
    while queue:
        path = queue.popleft(); count += 1
        if path[-1] == goal: return path, count
        for m, e in graph[path[-1]]:
            if m not in seen and cost(e) is not None:
                seen.add(m); queue.append(path + [m])
    return None, count

def totals(graph, path, cost):
    sec = out = score = 0
    for a, b in zip(path, path[1:]):
        e = min((e for m, e in graph[a] if m == b and cost(e) is not None), key=cost)
        sec += e["seconds"]; score += cost(e)
        out += e["seconds"] if e["indoor"] == "0" else 0
    return sec, out, score

def heuristic(meters, goal, mode):
    # straight-line walking time never overestimates the remaining cost
    w = INDOOR_WEIGHT if mode == "most_ac" else 1
    return lambda n: w * meters(n, goal) / WALK_SPEED

def draw(nodes, path, source, out):
    from PIL import Image, ImageDraw
    im = Image.open(source).convert("RGB"); k = 3
    s = im.width / 612
    im = im.resize((612 * k, round(im.height / s) * k)); d = ImageDraw.Draw(im)
    pts = [(int(nodes[n]["x"]) * k, int(nodes[n]["y"]) * k) for n in path]
    d.line(pts, fill=(255, 0, 200), width=9, joint="curve")
    for p, color in ((pts[0], (0, 200, 0)), (pts[-1], (220, 0, 0))):
        d.ellipse([p[0]-14, p[1]-14, p[0]+14, p[1]+14], fill=color)
    im.save(out)

if __name__ == "__main__":
    nodes, graph, meters = load()
    if len(sys.argv) < 3 or sys.argv[1] not in nodes or sys.argv[2] not in nodes:
        sys.exit(__doc__ + "\nPlaces: " + ", ".join(nodes))
    start, goal = sys.argv[1:3]
    for mode, cost in COSTS.items():
        print(f"\n== {mode} ==")
        for name, (path, expanded) in {
            "UCS": best_first(graph, start, goal, cost),
            "A*":  best_first(graph, start, goal, cost, heuristic(meters, goal, mode)),
            "BFS": bfs(graph, start, goal, cost)}.items():
            if not path: print(f"{name}: no route"); continue
            sec, out, score = totals(graph, path, cost)
            print(f"{name:4} {sec:5.0f}s total, {out:4.0f}s outside, cost {score:5.0f}, expanded {expanded}")
            if name == "A*":
                print("     " + " > ".join(path))
                if len(sys.argv) > 3: draw(nodes, path, sys.argv[3], f"route_{mode}.png")
