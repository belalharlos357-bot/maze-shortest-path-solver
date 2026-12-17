import heapq
import os
import sys

def solve_bfs(padded, W, pos_S, pos_E, TRANS):
    vis = bytearray(padded.translate(TRANS))
    vis[pos_S] = 1
    frontier = [pos_S]
    level = 0

    while frontier:
        level += 1
        next_f = []
        for u in frontier:
            nbr = u - W
            if not vis[nbr]:
                if nbr == pos_E:
                    return level
                vis[nbr] = 1
                next_f.append(nbr)

            nbr = u - 1
            if not vis[nbr]:
                if nbr == pos_E:
                    return level
                vis[nbr] = 1
                next_f.append(nbr)

            nbr = u + 1
            if not vis[nbr]:
                if nbr == pos_E:
                    return level
                vis[nbr] = 1
                next_f.append(nbr)

            nbr = u + W
            if not vis[nbr]:
                if nbr == pos_E:
                    return level
                vis[nbr] = 1
                next_f.append(nbr)

        frontier = next_f

    return -1

def solve_astar(padded, W, pos_S, pos_E, cap, TRANS, manhattan):
    INF = 1000000000
    rE, cE = divmod(pos_E, W)
    rS, cS = divmod(pos_S, W)

    wall_map = bytearray(padded.translate(TRANS))
    dist = [INF] * len(padded)
    dist[pos_S] = 0

    h_start = abs(rS - rE) + abs(cS - cE)
    heap = [(h_start, 0, pos_S)]

    expansions = 0
    abort_threshold = 2.5 * manhattan + 500

    while heap:
        f, neg_g, u = heapq.heappop(heap)
        g = -neg_g

        if g > dist[u]:
            continue

        if u == pos_E:
            return g

        expansions += 1
        if expansions > cap or (expansions > 3000 and f > abort_threshold):
            return None

        r_u, c_u = divmod(u, W)
        dr = abs(r_u - rE)
        dc = abs(c_u - cE)
        ng = g + 1

        nbr = u - W
        if wall_map[nbr] != 3 and ng < dist[nbr]:
            dist[nbr] = ng
            nh = abs(r_u - 1 - rE) + dc
            heapq.heappush(heap, (ng + nh, -ng, nbr))

        nbr = u - 1
        if wall_map[nbr] != 3 and ng < dist[nbr]:
            dist[nbr] = ng
            nh = dr + abs(c_u - 1 - cE)
            heapq.heappush(heap, (ng + nh, -ng, nbr))

        nbr = u + 1
        if wall_map[nbr] != 3 and ng < dist[nbr]:
            dist[nbr] = ng
            nh = dr + abs(c_u + 1 - cE)
            heapq.heappush(heap, (ng + nh, -ng, nbr))

        nbr = u + W
        if wall_map[nbr] != 3 and ng < dist[nbr]:
            dist[nbr] = ng
            nh = abs(r_u + 1 - rE) + dc
            heapq.heappush(heap, (ng + nh, -ng, nbr))

    return -1

def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)

    in_file = None
    for f in os.listdir(input_dir):
        if f.endswith(".in"):
            in_file = f
            break
    if not in_file:
        return

    in_path = os.path.join(input_dir, in_file)
    stem = os.path.splitext(in_file)[0]
    out_path = os.path.join(output_dir, stem + ".out")

    with open(in_path, "rb") as f:
        content = f.read()

    mazes = content.split(b"\n\n")
    results = []

    TRANS = bytearray(256)
    TRANS[35] = 3
    TRANS[10] = 3
    TRANS[13] = 3

    for maze_bytes in mazes:
        lines = [line.rstrip(b"\r") for line in maze_bytes.split(b"\n") if line.rstrip(b"\r")]
        if not lines:
            continue
        R = len(lines)
        C = len(lines[0])
        total_cells = R * C

        wall_count = maze_bytes.count(b'#')
        wall_row = b'#' * C + b'\n'
        padded = bytearray(wall_row + b''.join(line + b'\n' for line in lines) + wall_row)
        W = C + 1

        pos_S = padded.find(b'S')
        pos_E = padded.find(b'E')

        if pos_S == -1 or pos_E == -1:
            results.append("-1")
            continue

        if pos_S == pos_E:
            results.append("0")
            continue

        rS, cS = divmod(pos_S, W)
        rE, cE = divmod(pos_E, W)
        manhattan = abs(rS - rE) + abs(cS - cE)

        if wall_count == 0:
            results.append(str(manhattan))
            continue

        wall_ratio = wall_count / total_cells
        open_cells = total_cells - wall_count

        if wall_ratio <= 0.36 and total_cells >= 2000:
            cap = min(int(open_cells * 0.35), max(15000, manhattan * 40))
            ans = solve_astar(padded, W, pos_S, pos_E, cap, TRANS, manhattan)
            if ans is None:
                ans = solve_bfs(padded, W, pos_S, pos_E, TRANS)
        else:
            ans = solve_bfs(padded, W, pos_S, pos_E, TRANS)

        results.append(str(ans))

    with open(out_path, "w") as f:
        f.write("\n".join(results) + "\n")

if __name__ == "__main__":
    main()
