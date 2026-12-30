"""Offline checks. The expected values were worked out by hand."""
import math
import unittest

import radar

DOCS = [["xx", "yy"], ["xx", "zz"], ["yy", "zz"], ["xx", "ww"]]


class RadarTest(unittest.TestCase):
    def test_idf(self):
        idf = radar.learn_idf(DOCS)
        self.assertAlmostEqual(idf["ww"], math.log(4))
        self.assertAlmostEqual(idf["xx"], math.log(4 / 3))

    def test_cosine(self):
        idf = radar.learn_idf(DOCS)
        target = radar.vector(["yy", "ww"], idf)
        scores = [radar.cosine(target, radar.vector(d, idf)) for d in DOCS]
        for got, expected in zip(scores, [0.4130, 0.0, 0.3162, 0.8758]):
            self.assertAlmostEqual(got, expected, places=3)

    def test_internship_titles(self):
        for title in ["Finance Intern", "Praktikum im Consulting",
                      "Werkstudent:in Marketing", "Strategy Working Student"]:
            self.assertTrue(radar.INTERNSHIP.search(title), title)
        for title in ["Internal Auditor", "International Sales Lead"]:
            self.assertFalse(radar.INTERNSHIP.search(title), title)


if __name__ == "__main__":
    unittest.main()
