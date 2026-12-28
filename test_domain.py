import unittest
from domain import *
class ProspectingTests(unittest.TestCase):
    def test_scoring(self):
        l=initial_state()["leads"][0]; self.assertEqual(score(l)[0],100)
    def test_no_consent(self):
        s=initial_state()
        with self.assertRaises(DomainError): apply_action(s,{"type":"draft","id":"l3"})
    def test_review_flow(self):
        s=initial_state();apply_action(s,{"type":"draft","id":"l1"});apply_action(s,{"type":"approve","id":"l1"})
        self.assertEqual(view(s)["approved"],1)
    def test_cannot_approve_without_draft(self):
        with self.assertRaises(DomainError): apply_action(initial_state(),{"type":"approve","id":"l1"})
