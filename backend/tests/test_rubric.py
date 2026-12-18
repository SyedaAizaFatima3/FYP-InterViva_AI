from django.test import SimpleTestCase

from assessments.services import rubric

Q = "Explain the difference between SQL and NoSQL databases."
KW = ["relational", "schema", "joins", "transactions", "acid", "document", "scalability", "flexible"]
GOOD = ("SQL databases are relational: data lives in tables with a fixed schema, supports joins and ACID transactions, which suits "
        "financial data. NoSQL databases such as document stores are flexible about schema and scale horizontally, so I would use "
        "them for fast-changing content. For example, I used PostgreSQL for orders and MongoDB for product catalogues. "
        "In summary, I choose by consistency needs versus scalability.")
WEAK = "um i think maybe sql is like basically a database and nosql is kind of another one i guess"


class RubricTests(SimpleTestCase):
    def test_deterministic(self):
        a = rubric.score_answer(GOOD, Q, KW, "technical")
        b = rubric.score_answer(GOOD, Q, KW, "technical")
        self.assertEqual(a, b)

    def test_scores_in_range_and_ordering(self):
        good = rubric.score_answer(GOOD, Q, KW, "technical")
        weak = rubric.score_answer(WEAK, Q, KW, "technical")
        empty = rubric.score_answer("", Q, KW, "technical")
        for r in (good, weak, empty):
            for d in rubric.DIMENSIONS + ["overall"]:
                self.assertTrue(0 <= r[d] <= 100)
        self.assertGreater(good["overall"], weak["overall"] + 25)
        self.assertEqual(empty["overall"], 0)
        self.assertGreater(good["technical"], 60)
        self.assertLess(weak["clarity"], good["clarity"])
        self.assertLess(weak["communication"], good["communication"])

    def test_keyword_coverage_reported(self):
        sig = rubric.score_answer(GOOD, Q, KW, "technical")["signals"]
        self.assertIn("acid", sig["matched_keywords"])
        self.assertIn("scalability", sig["matched_keywords"] + sig["missing_keywords"])

    def test_star_detection_for_behavioral(self):
        star = ("When I was leading a class project the situation was a missed deadline. My task was to recover the schedule. "
                "I decided to split the work, I organized daily check-ins, and as a result we delivered on time and I learned to plan buffers.")
        sig = rubric.score_answer(star, "Tell me about a deadline.", ["situation", "task", "action", "result"], "behavioral")["signals"]
        self.assertTrue(all(sig["star"].values()))
        fb = rubric.build_feedback(rubric.score_answer(star, "Tell me about a deadline.", [], "behavioral"), "behavioral", [], [])
        self.assertTrue(any("STAR" in s for s in fb["strengths"]))

    def test_very_short_answers_are_capped(self):
        r = rubric.score_answer("Yes SQL.", Q, KW, "technical")
        self.assertLess(r["overall"], 25)

    def test_outline_is_labelled_as_outline(self):
        self.assertTrue(rubric.build_outline("technical", ["A", "B"], ["acid"]).startswith("Suggested answer outline"))
