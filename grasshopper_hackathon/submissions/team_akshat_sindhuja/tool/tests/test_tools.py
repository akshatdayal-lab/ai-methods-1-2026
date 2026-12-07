"""
Tests for the pure logic of Quota and Scurry, run outside Rhino:
    python -m unittest discover -s tests -v      (from the tool/ folder)
"""
import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


quota = _load("quota", "grasshopper/quota.py")
scurry = _load("scurry", "grasshopper/scurry.py")
model = _load("model", "rhino/generate_test_model.py")


def shoelace(poly):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))) / 2.0


def flat_rooms():
    out = []
    for f in model.office_layout():
        for r in f["rooms"]:
            out.append(dict(r, z=f["z"]))
    return out


def all_points(key):
    return [(x, y, f["z"]) for f in model.office_layout() for x, y in f[key]]


class QuotaTest(unittest.TestCase):
    def setUp(self):
        self.brief, problems = quota.load_brief(os.path.join(ROOT, "data", "brief.csv"))
        self.assertEqual(problems, [])
        rooms = flat_rooms()
        floors = quota.floor_labels([r["z"] for r in rooms])
        data = [{"name": r["name"], "type": r["type"], "floor": fl, "area": shoelace(r["poly"])}
                for r, fl in zip(rooms, floors)]
        self.rows, self.types, self.summary = quota.check_rooms(data, self.brief)

    def status(self, name):
        return [r["status"] for r in self.rows if r["name"] == name][0]

    def test_room_statuses(self):
        self.assertEqual(self.status("L00 Office A"), "OK")
        self.assertEqual(self.status("L00 Open Office"), "OK")       # 126 vs 120, within 10 %
        self.assertEqual(self.status("L01 Meeting 1"), "OVER")       # 42 vs 30
        self.assertEqual(self.status("L01 Meeting 2"), "UNDER")      # 18 vs 30

    def test_type_summary(self):
        by = dict((t["type"], t) for t in self.types)
        self.assertEqual(by["Phone Booth"]["status"], "MISSING 4")
        self.assertEqual(by["Meeting"]["status"], "2 OFF SIZE")
        self.assertEqual(by["Office"]["status"], "OK")

    def test_totals(self):
        self.assertAlmostEqual(self.summary["net_area"], 900.0)
        self.assertAlmostEqual(self.summary["per_floor"]["L00"], 450.0)
        csv_text = quota.report_csv(self.rows, self.types, self.summary)
        self.assertIn("L01 Meeting 2", csv_text)

    def test_unknown_type(self):
        rows, types, _ = quota.check_rooms(
            [{"name": "X", "type": "Gym", "floor": "L00", "area": 50.0}], self.brief)
        self.assertEqual(rows[0]["status"], "NOT IN BRIEF")
        self.assertIn("NOT IN BRIEF", [t["status"] for t in types])


class ScurryTest(unittest.TestCase):
    def run_model(self, doors=None, limit=25.0):
        return scurry.escape_analysis(flat_rooms(), doors if doors is not None else all_points("doors"),
                                      all_points("exits"), max_distance=limit, cell=0.5)

    def test_single_room_matches_straight_line(self):
        room = [{"name": "Hall", "poly": [(0, 0), (20, 0), (20, 10), (0, 10)], "z": 0.0}]
        res = scurry.escape_analysis(room, [], [(0.0, 5.0, 0.0)], cell=0.25)
        r = res["rooms"][0]
        straight = ((20 - 0.125) ** 2 + (5 - 0.125) ** 2) ** 0.5
        self.assertAlmostEqual(r["worst"], straight, delta=0.08 * straight + 1.0)
        self.assertEqual(r["status"], "OK")

    def test_walls_block_and_doors_open(self):
        res = self.run_model()
        by = dict((r["name"], r) for r in res["rooms"])
        for r in res["rooms"]:
            self.assertIsNotNone(r["worst"], r["name"])
        # the upper floor has only the stair, so its far rooms are worse than downstairs
        self.assertGreater(by["L01 Office A"]["worst"], by["L00 Office A"]["worst"] + 5)
        self.assertEqual(by["L01 Office A"]["status"], "TOO FAR")
        self.assertEqual(by["L00 Kitchen"]["status"], "OK")
        # the route must go through the office door at x = 5 (walls are respected)
        route = by["L01 Office A"]["route"]
        self.assertTrue(any(abs(x - 5) < 1.0 and abs(y - 6) < 1.0 for x, y, z in route))

    def test_removing_a_door_cuts_the_room_off(self):
        doors = [d for d in all_points("doors") if not (d == (28, 8, 3.5))]  # L01 kitchen door
        by = dict((r["name"], r) for r in self.run_model(doors)["rooms"])
        self.assertEqual(by["L01 Kitchen"]["status"], "NO ROUTE")
        self.assertEqual(by["L00 Kitchen"]["status"], "OK")

    def test_heat_colour(self):
        self.assertEqual(scurry.heat_colour(0, 25), (40, 170, 90))
        self.assertEqual(scurry.heat_colour(30, 25), (120, 20, 35))
        self.assertEqual(scurry.heat_colour(None, 25), (150, 150, 150))


if __name__ == "__main__":
    unittest.main()
