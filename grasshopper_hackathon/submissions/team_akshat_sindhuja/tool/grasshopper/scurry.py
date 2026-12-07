"""
TERMITE | SCURRY  -  escape distance checker

For every room, finds the point that is furthest (by walking) from an exit,
draws its escape route and flags the room if the route is longer than the limit.

How walking works: each floor becomes a grid of cells. You can walk freely inside
a room. Room outlines act as walls: you can only cross from one room into another
near a DOOR point. Routes end at EXIT points (an external door, a protected stair).
Shortest routes come from Dijkstra's algorithm on the grid (8 directions).

Grasshopper Python script component (Rhino 8 Script/Python 3, or Rhino 7 GhPython).
INPUTS
  rooms         list of Curve   (from Survey)
  room_names    list of str     (from Survey)
  room_floors   list of float   (from Survey)
  doors         list of Point3d (from Survey)
  exits         list of Point3d (from Survey)
  unit_scale    float           (from Survey)
  max_distance  float  m        travel distance limit (default 25; set it from your fire code)
  cell          float  m        grid size (default 0.5; smaller = slower and more precise)
  door_radius   float  m        how close to a DOOR point you can cross a wall (default 0.6)
OUTPUTS
  heatmap       Mesh            walking distance to the nearest exit, green -> red
  routes        list of Curve   escape route from each room's worst point
  label_pts     list of Point3d -> Text Tag 3D
  labels        list of str
  colours       list of Colour  per room, for Custom Preview of the room outlines
  report        list of str     one line per room -> Panel
  log           str
"""
import heapq
import math

NAME = "Scurry"


# ---------------------------------------------------------------- pure logic
# (no Rhino imports: tested outside Rhino in tests/test_tools.py)

def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def _group_floors(zs, tol):
    levels = []
    for z in sorted(zs):
        if not levels or z - levels[-1] > tol:
            levels.append(z)
    return levels


def _simplify(path):
    if len(path) < 3:
        return path
    out = [path[0]]
    for i in range(1, len(path) - 1):
        ax, ay = out[-1][0] - path[i][0], out[-1][1] - path[i][1]
        bx, by = path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]
        if abs(ax * by - ay * bx) > 1e-9:
            out.append(path[i])
    out.append(path[-1])
    return out


def escape_analysis(rooms, doors, exits, max_distance=25.0, cell=0.5, door_radius=0.6,
                    exit_radius=None, z_tol=0.5):
    """
    rooms: list of {"name", "poly": [(x, y), ...], "z"}
    doors, exits: lists of (x, y, z)
    All lengths in the same units. Returns {"rooms": [...], "cells": [(x, y, z, dist|None)]}.
    """
    if exit_radius is None:
        exit_radius = max(cell * 1.5, door_radius)
    levels = _group_floors([r["z"] for r in rooms], z_tol)
    results = [None] * len(rooms)
    all_cells = []
    SQ2 = math.sqrt(2.0)
    steps = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
             (1, 1, SQ2), (1, -1, SQ2), (-1, 1, SQ2), (-1, -1, SQ2)]

    for z in levels:
        idx = [i for i, r in enumerate(rooms) if abs(r["z"] - z) <= z_tol]
        fdoors = [(d[0], d[1]) for d in doors if abs(d[2] - z) <= z_tol]
        fexits = [(e[0], e[1]) for e in exits if abs(e[2] - z) <= z_tol]
        xs = [p[0] for i in idx for p in rooms[i]["poly"]]
        ys = [p[1] for i in idx for p in rooms[i]["poly"]]
        pad = max(door_radius, exit_radius)
        # snap the grid to multiples of the cell size, so cell centres sit between
        # walls drawn on round numbers instead of exactly on them
        x0 = math.floor((min(xs) - pad) / cell) * cell
        y0 = math.floor((min(ys) - pad) / cell) * cell
        nx = int(math.ceil((max(xs) + pad - x0) / cell))
        ny = int(math.ceil((max(ys) + pad - y0) / cell))

        def centre(c):
            return x0 + (c % nx + 0.5) * cell, y0 + (c // nx + 0.5) * cell

        # which room each cell belongs to: -1 = wall/outside, -2 = door/exit opening
        owner = [-1] * (nx * ny)
        for i in idx:
            poly = rooms[i]["poly"]
            px = [p[0] for p in poly]
            py = [p[1] for p in poly]
            i0 = max(0, int((min(px) - x0) / cell))
            i1 = min(nx - 1, int((max(px) - x0) / cell))
            j0 = max(0, int((min(py) - y0) / cell))
            j1 = min(ny - 1, int((max(py) - y0) / cell))
            for j in range(j0, j1 + 1):
                for k in range(i0, i1 + 1):
                    c = j * nx + k
                    if owner[c] == -1:
                        cx, cy = centre(c)
                        if point_in_poly(cx, cy, poly):
                            owner[c] = i

        def near(points, x, y, r):
            r2 = r * r
            for px, py in points:
                if (px - x) ** 2 + (py - y) ** 2 <= r2:
                    return True
            return False

        # openings: let thick walls be crossed at doors and exits
        for pts, rad in ((fdoors, door_radius), (fexits, exit_radius)):
            for px, py in pts:
                for j in range(max(0, int((py - rad - y0) / cell)), min(ny, int((py + rad - y0) / cell) + 1)):
                    for k in range(max(0, int((px - rad - x0) / cell)), min(nx, int((px + rad - x0) / cell) + 1)):
                        c = j * nx + k
                        cx, cy = centre(c)
                        if owner[c] == -1 and (cx - px) ** 2 + (cy - py) ** 2 <= rad * rad:
                            owner[c] = -2

        # Dijkstra from all exit cells at once
        dist = [None] * (nx * ny)
        parent = [-1] * (nx * ny)
        heap = []
        for c in range(nx * ny):
            if owner[c] != -1:
                cx, cy = centre(c)
                if near(fexits, cx, cy, exit_radius):
                    dist[c] = 0.0
                    heap.append((0.0, c))
        heapq.heapify(heap)
        while heap:
            d, c = heapq.heappop(heap)
            if d > dist[c]:
                continue
            ci, cj = c % nx, c // nx
            oc = owner[c]
            for di, dj, w in steps:
                ni, nj = ci + di, cj + dj
                if ni < 0 or nj < 0 or ni >= nx or nj >= ny:
                    continue
                n = nj * nx + ni
                on = owner[n]
                if on == -1:
                    continue
                if on != oc and on != -2 and oc != -2:
                    ax, ay = centre(c)
                    bx, by = centre(n)
                    if not near(fdoors, (ax + bx) / 2.0, (ay + by) / 2.0, door_radius):
                        continue
                nd = d + w * cell
                if dist[n] is None or nd < dist[n] - 1e-12:
                    dist[n] = nd
                    parent[n] = c
                    heapq.heappush(heap, (nd, n))

        for c in range(nx * ny):
            if owner[c] >= 0 or (owner[c] == -2 and dist[c] is not None):
                cx, cy = centre(c)
                all_cells.append((cx, cy, z, dist[c]))

        for i in idx:
            mine = [c for c in range(nx * ny) if owner[c] == i]
            reach = [c for c in mine if dist[c] is not None]
            r = {"name": rooms[i]["name"], "z": z, "worst": None, "worst_pt": None,
                 "route": [], "status": "NO ROUTE", "unreached_cells": len(mine) - len(reach)}
            if not fexits:
                r["status"] = "NO EXIT ON FLOOR"
            if reach:
                w = max(reach, key=lambda c: dist[c])
                path, c = [], w
                while c != -1:
                    path.append(centre(c))
                    c = parent[c]
                wx, wy = centre(w)
                r.update(worst=dist[w], worst_pt=(wx, wy, z),
                         route=[(x, y, z) for x, y in _simplify(path)],
                         status="OK" if dist[w] <= max_distance else "TOO FAR")
            results[i] = r
    return {"rooms": results, "cells": all_cells, "cell": cell}


def heat_colour(d, limit):
    """Green (0) -> yellow (60% of limit) -> red (limit) -> dark red (over)."""
    if d is None:
        return (150, 150, 150)
    t = d / limit if limit else 0.0
    if t > 1.0:
        return (120, 20, 35)
    stops = [(0.0, (40, 170, 90)), (0.6, (245, 205, 60)), (1.0, (220, 60, 50))]
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            return tuple(int(round(a + (b - a) * f)) for a, b in zip(c0, c1))
    return stops[-1][1]


STATUS_COLOURS = {"OK": (90, 190, 110), "TOO FAR": (225, 75, 65),
                  "NO ROUTE": (60, 60, 60), "NO EXIT ON FLOOR": (60, 60, 60)}


def fmt_room(r, scale=1.0):
    if r["worst"] is None:
        return "%s | %s" % (r["name"], r["status"])
    return "%s | worst point %.1f m to exit | %s" % (r["name"], r["worst"] * scale, r["status"])


# ---------------------------------------------------------------- Grasshopper
if "ghenv" in globals():
    import Rhino.Geometry as rg
    import System.Drawing as sd

    try:
        ghenv.Component.NickName = NAME
    except Exception:
        pass

    _g = globals()
    rooms, exits, doors = _g.get("rooms") or [], _g.get("exits") or [], _g.get("doors") or []
    room_names, room_floors, unit_scale = _g.get("room_names"), _g.get("room_floors"), _g.get("unit_scale")
    max_distance, cell, door_radius = _g.get("max_distance"), _g.get("cell"), _g.get("door_radius")

    def _poly(crv, tol):
        ok, pl = crv.TryGetPolyline()
        if not ok:
            plc = crv.ToPolyline(tol, 0.1, 0, 0)
            ok, pl = plc.TryGetPolyline()
        pts = [(p.X, p.Y) for p in pl]
        if len(pts) > 1 and pts[0] == pts[-1]:
            pts = pts[:-1]
        return pts

    scale = float(unit_scale) if unit_scale else 1.0
    limit_m = float(max_distance) if max_distance else 25.0
    cell_m = float(cell) if cell else 0.5
    door_m = float(door_radius) if door_radius else 0.6
    heatmap, routes, label_pts, labels, colours, report = None, [], [], [], [], []

    if not rooms or not exits:
        log = "Need rooms and at least one EXIT point. Connect Survey."
    else:
        u = 1.0 / scale  # metres -> model units
        tol = 0.05 * u
        rdata = [{"name": room_names[i] if room_names else "Room %d" % (i + 1),
                  "poly": _poly(c, tol),
                  "z": float(room_floors[i]) if room_floors else c.GetBoundingBox(True).Min.Z}
                 for i, c in enumerate(rooms)]
        res = escape_analysis(rdata, [(p.X, p.Y, p.Z) for p in doors],
                              [(p.X, p.Y, p.Z) for p in exits],
                              max_distance=limit_m * u, cell=cell_m * u, door_radius=door_m * u,
                              z_tol=0.5 * u)

        mesh = rg.Mesh()
        h = res["cell"] / 2.0
        lift = 0.02 * u
        for x, y, z, d in res["cells"]:
            col = sd.Color.FromArgb(*heat_colour(None if d is None else d * scale, limit_m))
            v = mesh.Vertices.Count
            for dx, dy in ((-h, -h), (h, -h), (h, h), (-h, h)):
                mesh.Vertices.Add(x + dx, y + dy, z + lift)
                mesh.VertexColors.Add(col)
            mesh.Faces.AddFace(v, v + 1, v + 2, v + 3)
        mesh.Normals.ComputeNormals()
        heatmap = mesh

        for r in res["rooms"]:
            colours.append(sd.Color.FromArgb(*STATUS_COLOURS.get(r["status"], (60, 60, 60))))
            report.append(fmt_room(r, scale))
            if r["worst"] is None:
                continue
            if len(r["route"]) >= 2:  # a room whose worst point is on an exit has no route
                routes.append(rg.PolylineCurve([rg.Point3d(x, y, z + 2 * lift) for x, y, z in r["route"]]))
            label_pts.append(rg.Point3d(*r["worst_pt"]))
            labels.append("%s\n%.1f m  %s" % (r["name"], r["worst"] * scale, r["status"]))
        bad = len([r for r in res["rooms"] if r["status"] != "OK"])
        log = "%d rooms checked, %d fail. Limit %.1f m, grid %.2f m." % (len(res["rooms"]), bad, limit_m, cell_m)
