import os
from heapq import heappop, heappush

# 墙与换行护栏标记为 1，其余格子为 0
_TABLE = bytes(1 if i in (10, 35) else 0 for i in range(256))


def solve_block(block):
    rows = block.split(b"\n")
    if rows and not rows[-1]:
        rows.pop()
    if not rows:
        return None
    r_count = len(rows)
    c_count = len(rows[0])
    width = c_count + 1
    # 上下各垫一整行换行，左右由每行末尾的换行作护栏，
    # 于是四邻居下标 +-1 / +-width 永远落在界内且护栏已被标记。
    raw = b"\n" * width + block.rstrip(b"\n") + b"\n" + b"\n" * width
    start = raw.find(b"S")
    target = raw.find(b"E")
    sr, sc = divmod(start, width)
    er, ec = divmod(target, width)
    manhattan = abs(sr - er) + abs(sc - ec)
    walls = block.count(b"#")
    if walls == 0:
        return manhattan
    visited = bytearray(raw.translate(_TABLE))
    area = r_count * c_count
    if area >= 2000 and walls * 100 <= area * 36:
        ans = astar(visited, width, start, target, sr, sc, er, ec,
                    manhattan, area - walls)
        if ans is not None:
            return ans
    return bfs(visited, width, start, target)


def astar(visited, width, start, target, sr, sc, er, ec, manhattan, open_cells):
    # 返回步数；无路返回 -1；超过展开上限/早停条件返回 None 交给 BFS。
    cap = min(0.35 * open_cells, max(15000, 40 * manhattan))
    early_f = 2.5 * manhattan + 500
    gscore = [-1] * len(visited)
    gscore[start] = 0
    heap = [(manhattan, 0, start)]
    expansions = 0
    push = heappush
    pop = heappop
    while heap:
        f, neg_g, u = pop(heap)
        g = -neg_g
        if g != gscore[u]:
            continue
        if u == target:
            return g
        expansions += 1
        if expansions > cap:
            return None
        if expansions > 3000 and f > early_f:
            return None
        ur, uc = divmod(u, width)
        h_u = f - g
        ng = g + 1
        # 邻居的启发值由移动方向相对目标的位置增减 1 得到，免逐邻居 divmod
        for v, h in (
            (u - 1, h_u + (1 if uc <= ec else -1)),
            (u + 1, h_u + (1 if uc >= ec else -1)),
            (u - width, h_u + (1 if ur <= er else -1)),
            (u + width, h_u + (1 if ur >= er else -1)),
        ):
            if not visited[v]:
                old = gscore[v]
                if old < 0 or ng < old:
                    gscore[v] = ng
                    push(heap, (ng + h, -ng, v))
    return -1


def bfs(visited, width, start, target):
    visited[start] = 1
    frontier = [start]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for u in frontier:
            v = u - 1
            if not visited[v]:
                if v == target:
                    return dist
                visited[v] = 1
                append(v)
            v = u + 1
            if not visited[v]:
                if v == target:
                    return dist
                visited[v] = 1
                append(v)
            v = u - width
            if not visited[v]:
                if v == target:
                    return dist
                visited[v] = 1
                append(v)
            v = u + width
            if not visited[v]:
                if v == target:
                    return dist
                visited[v] = 1
                append(v)
        frontier = nxt
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = next(f for f in os.listdir(in_dir) if f.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    if b"\r" in data:
        data = data.replace(b"\r\n", b"\n")
    answers = []
    for block in data.split(b"\n\n"):
        if block.strip():
            ans = solve_block(block)
            if ans is not None:
                answers.append(str(ans))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-2] + "out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers))
        if answers:
            fh.write("\n")


if __name__ == "__main__":
    main()
