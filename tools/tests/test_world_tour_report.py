"""Exercise offline journey evidence without launching a game or a browser."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import world_tour_render as render, world_tour_report as report
from tools.world_tour_mobile_source import COURSES


class FlightReportTest(unittest.TestCase):
    def setUp(self):
        self.course = dict(id="coral", length_m=3895.69, gates=range(18), zone_names=range(16),
                           challenge={"target": 82})
        self.proof = "PASS steering required coral neutral fails at 3\nPASS coral 7 full gameplay runs"
        guardians = ("sunrise-dragon", "ember-phoenix", "storm-white-tiger", "azure-dragon")
        self.rows = [dict(id="coral", mode="same", avatar=key, seconds=89.9, splits=list(range(16)),
                          gates=18, laps=1, recoveries=0, bits=0, wind=0) for key in guardians]
        azure = self.rows[-1]
        self.rows += [
            dict(azure, mode="three", seconds=269.7, gates=54, laps=3, splits=list(range(48))),
            dict(azure, mode="keyboard", seconds=89.25, pulses=241),
            dict(azure, mode="tour", seconds=74.12, bits=7, wind=1),
        ]

    def test_equal_flights_include_the_fourth_guardian(self):
        free, three, pulses, tour = report.verify_flights(self.course, self.rows, self.proof)
        self.assertEqual([free, three, pulses, tour], [self.rows[0], *self.rows[4:]])
        args = render.parse_args(["shots", "azure", "--course", "coral", "--guardian", "azure-dragon", "--dry-run"])
        self.assertEqual(args.guardian, "azure-dragon")

    def test_omission_duplicate_or_unequal_flight_rejects_report(self):
        with self.assertRaisesRegex(ValueError, "controls"):
            report.verify_flights(self.course, self.rows[:3]+self.rows[4:], self.proof)
        for change, reason in (({"avatar": "sunrise-dragon"}, "roster"), ({"seconds": 89.8}, "equal input"),
                               ({"splits": [0]*16}, "equal input"), ({"recoveries": 1}, "recovery")):
            with self.subTest(change=change), patch.dict(self.rows[3], change), self.assertRaisesRegex(ValueError, reason):
                report.verify_flights(self.course, self.rows, self.proof)
        with self.assertRaisesRegex(ValueError, "neutral"):
            report.verify_flights(self.course, self.rows, self.proof.replace("7 full", "six full"))
        with self.assertRaisesRegex(ValueError, "flight log"):
            report.verify_flights(self.course, self.rows, self.proof+"\nERROR: resources still in use at exit")


class TourReportTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.enterContext(patch.object(report, "TESTS", self.folder))

    def write_journey(self, courses, gear=None):
        split = len(courses) // 2
        for group, stages in (("restart", ("first","midpoint","resume","verify")),
                              ("continuous", ("continuous","verify"))):
            for stage in stages:
                start = split if stage == "resume" else 0
                stop = split if stage in ("first", "midpoint") else len(courses)
                lines = []
                for i in range(start, stop):
                    if stage in ("midpoint", "verify"):
                        lines.append(f"STATS reloaded {courses[i]} 79.20 gear 0")
                    else:
                        award = {3: 1, 6: 2, 9: 4}.get(i, 0) if gear is None else gear
                        lines.append(f"TOUR {courses[i]} dragon 79.20 s, 15 gates, {(i+1)*3} stars, new gear {award}")
                lines.append(f"PASS journey {stage} {stop*3} stars using actual controls")
                (self.folder / f"tour_journey-{stage}-{group}_abcdef12.log").write_text("\n".join(lines), encoding="utf-8")

    def test_full_tour_matches_across_resume_and_continuous_run(self):
        self.assertEqual(report.IDS, list(COURSES))
        self.assertIn("coral", report.IDS)
        self.assertIn("clockwork", report.IDS)
        self.write_journey(COURSES)
        runs = report.verify_journeys()
        for run in runs.values():
            self.assertEqual(run["legs"][-1][0], COURSES[-1])
            self.assertEqual(int(run["legs"][-1][4]), 3*len(COURSES))

    def test_old_ten_course_logs_are_not_release_evidence(self):
        self.write_journey(COURSES[:10])
        with self.assertRaises(ValueError):
            report.verify_journeys()

    def test_full_stars_do_not_hide_missing_gear(self):
        self.write_journey(COURSES, gear=0)
        with self.assertRaisesRegex(ValueError, "Equipment thresholds"):
            report.verify_journeys()
