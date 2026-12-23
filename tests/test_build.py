import csv
import math
import sys
import unittest
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_gtfs as b


def dist(a, c):
    return math.hypot((a[0] - c[0]) * 110620, (a[1] - c[1]) * 109200)


class FeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = b.build(date(2026, 12, 23))
        cls.stops = {s["stop_id"]: s for s in cls.t["stops"]}
        cls.lines, cls.patterns = defaultdict(list), defaultdict(list)
        for p in cls.t["shapes"]:
            cls.lines[p["shape_id"]].append((float(p["shape_dist_traveled"]), float(p["shape_pt_lat"]), float(p["shape_pt_lon"])))
        for r in b.read("patterns"):
            cls.patterns[r["pattern_id"]].append(r)

    def place(self, sid):
        return float(self.stops[sid]["stop_lat"]), float(self.stops[sid]["stop_lon"])

    def test_routes_match_the_research(self):
        with (ROOT / "research/current_routes.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual({r["route_short_name"] for r in self.t["routes"]}, {r["number"] for r in rows if r["in_feed"] == "yes"})
        # 23 routes in 2022, plus route 13: the 24 that the SETP mentions in 2024
        self.assertEqual(sum(bool(r["name_2022"]) or r["number"] == "13" for r in rows), 24)

    def test_no_planned_routes(self):
        self.assertFalse([r for r in self.t["routes"] if r["route_short_name"].startswith("SM")])

    def test_published_headways(self):
        for rid, minutes in {"R03": 8, "R04": 4, "R08": 6, "R09": 10, "R24": 5, "R06": 12, "R07": 7, "R15": 8, "R20": 8, "R23": 12}.items():
            day = {f["headway_secs"] for f in self.t["frequencies"] if f["trip_id"] == f"{rid}_0-weekday" and f["start_time"] == "05:00:00"}
            self.assertEqual(day, {60 * minutes}, rid)

    def test_length_and_time_match_the_cards(self):
        with (ROOT / "research/stu_cards_2016.csv").open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["number"] == "05":  # No longer in the list of 2022
                    continue
                ends = [self.patterns[f"R{r['number']}_{d}"][-1] for d in (0, 1)]
                km = sum(float(e["shape_dist_traveled"]) for e in ends) / 1000
                self.assertLess(abs(km / float(r["round_trip_km"]) - 1), 0.15, (r["number"], km))
                self.assertLess(abs(sum(int(e["run_seconds"]) for e in ends) / 60 - int(r["round_trip_min"])), 1, r["number"])

    def test_stops_lie_on_their_line(self):
        for pid, stops in self.patterns.items():
            at = {d: (y, x) for d, y, x in self.lines[pid]}
            for s in stops:
                self.assertLess(dist(at[float(s["shape_dist_traveled"])], self.place(s["stop_id"])), 5, (pid, s["stop_id"]))

    def test_distances(self):
        for pid, line in self.lines.items():
            for p, q in zip(line, line[1:]):
                self.assertLess(abs(dist(p[1:], q[1:]) - (q[0] - p[0])), 8, pid)
            stops = [float(s["shape_dist_traveled"]) for s in self.patterns[pid]]
            self.assertEqual((stops[0], stops[-1]), (0, line[-1][0]), pid)
            for x, y in zip(stops, stops[1:]):
                self.assertTrue(50 < y - x < 950, (pid, y - x))

    def test_directions_belong_together(self):
        for r in self.t["routes"]:
            out, back = self.patterns[r["route_id"] + "_0"], self.patterns[r["route_id"] + "_1"]
            for x, y in ((out[-1], back[0]), (out[0], back[-1])):
                self.assertLess(dist(self.place(x["stop_id"]), self.place(y["stop_id"])), 700, r["route_id"])

    def test_speeds_are_plausible(self):
        for pid, s in self.patterns.items():
            speed = float(s[-1]["shape_dist_traveled"]) / int(s[-1]["run_seconds"]) * 3.6
            self.assertTrue(11.5 < speed < 23, (pid, speed))
            times = [int(r["run_seconds"]) for r in s]
            self.assertEqual(times, sorted(set(times)), pid)

    def test_public_names(self):
        for s in self.t["stops"]:
            self.assertNotRegex(s["stop_name"], r"(?i)^$|^parada$|geschat|(?-i:[A-ZÑ]{8,})|\(\d+\)|\s{2}|[-.,]$")

    def test_calendar_and_bands(self):
        last = {}
        for f in self.t["frequencies"]:
            self.assertLess(f["start_time"], f["end_time"])
            self.assertGreaterEqual(f["start_time"], last.get(f["trip_id"], ""))
            last[f["trip_id"]] = f["end_time"]
        self.assertEqual({r["date"] for r in self.t["calendar_dates"] if r["exception_type"] == 1}, {"20261225", "20270101", "20270111", "20270322"})
        self.assertEqual({s["stop_id"] for s in self.t["stop_times"]}, set(self.stops))


if __name__ == "__main__":
    unittest.main()
