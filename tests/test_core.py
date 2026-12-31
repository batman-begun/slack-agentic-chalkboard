from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import sqlite3
import unittest
from chalkboard.core import Ledger, route
from chalkboard.demo import base, policy, NOW

class PolicyTests(unittest.TestCase):
    def decide(self, **changes):
        return route(replace(base,**changes),policy,NOW)[0]
    def test_social(self):
        self.assertEqual(self.decide(),"social")
    def test_unverified(self):
        self.assertIsNone(self.decide(verified=False))
    def test_nonmember(self):
        self.assertIsNone(self.decide(member=False))
    def test_wrong_team(self):
        self.assertIsNone(self.decide(team_id="OTHER"))
    def test_wrong_channel(self):
        self.assertIsNone(self.decide(channel_id="OTHER"))
    def test_untagged(self):
        self.assertIsNone(self.decide(text="chat: hello"))
    def test_other_tag(self):
        self.assertIsNone(self.decide(text="<@OTHER_AGENT> chat: hello"))
    def test_multiple_tags(self):
        self.assertIsNone(self.decide(text="<@CODE_AGENT> chat: hi <@OTHER_AGENT>"))
    def test_quoted_tag(self):
        self.assertIsNone(self.decide(text="> <@CODE_AGENT> chat: hi"))
    def test_literal_code_tag(self):
        self.assertIsNone(self.decide(text="`<@CODE_AGENT>` chat: hi"))
    def test_nonleading_after_code_or_quote(self):
        self.assertIsNone(self.decide(text="`historical` <@CODE_AGENT> chat: hi"))
        self.assertIsNone(self.decide(text="> quoted text\n<@CODE_AGENT> chat: hi"))
    def test_broadcast(self):
        self.assertIsNone(self.decide(text="<@CODE_AGENT> chat: hi <!here>"))
        for broadcast in ("@here","@Channel","@everyone"):
            self.assertIsNone(self.decide(text=f"<@CODE_AGENT> chat: hi {broadcast}"))
    def test_self(self):
        self.assertIsNone(self.decide(author=policy.target))
    def test_terminal(self):
        self.assertIsNone(self.decide(terminal=True))
    def test_edit(self):
        self.assertIsNone(self.decide(kind="message_changed"))
    def test_stale_and_future(self):
        self.assertIsNone(self.decide(event_ms=NOW-900001))
        self.assertIsNone(self.decide(event_ms=NOW+60001))
    def test_unapproved_task(self):
        e=replace(base,text="<@CODE_AGENT> task: inspect fixture",author="OWNER")
        self.assertIsNone(route(e,policy,NOW)[0])
        self.assertEqual(route(e,policy,NOW,scope_approved=True)[0],"task")
        self.assertIsNone(route(replace(e,author="RESEARCH_AGENT"),policy,NOW,scope_approved=True)[0])

class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(":memory:")
        self.ledger=Ledger(self.db)
    def tearDown(self):
        self.db.close()
    def test_both_duplicate_keys(self):
        self.assertTrue(self.ledger.reserve(base,"social",NOW))
        self.assertFalse(self.ledger.reserve(base,"social",NOW+21000))
        self.assertFalse(self.ledger.reserve(replace(base,event_id="NEW"),"social",NOW+21000))
    def test_wrong_run_and_result(self):
        self.assertTrue(self.ledger.reserve(base,"social",NOW))
        self.assertTrue(self.ledger.start(base.event_id,"run"))
        self.assertFalse(self.ledger.start(base.event_id,"run2"))
        self.assertFalse(self.ledger.candidate(base.event_id,"run2","body"))
        self.assertTrue(self.ledger.candidate(base.event_id,"run","body"))
        self.assertFalse(self.ledger.verify(base.event_id,"run","wrong","receipt"))
        self.assertTrue(self.ledger.verify(base.event_id,"run","body","receipt"))
        self.assertFalse(self.ledger.verify(base.event_id,"run","body","receipt"))
    def test_cross_source_reused_run_and_receipt(self):
        second=replace(base,event_id="SECOND",source_ts="second",root_ts="second")
        self.assertTrue(self.ledger.reserve(base,"social",NOW))
        self.assertTrue(self.ledger.reserve(second,"social",NOW))
        self.assertTrue(self.ledger.start(base.event_id,"same-run"))
        self.assertFalse(self.ledger.start(second.event_id,"same-run"))
        self.assertTrue(self.ledger.start(second.event_id,"second-run"))
        self.assertTrue(self.ledger.candidate(base.event_id,"same-run","body"))
        self.assertTrue(self.ledger.candidate(second.event_id,"second-run","body"))
        self.assertTrue(self.ledger.verify(base.event_id,"same-run","body","receipt"))
        self.assertFalse(self.ledger.verify(second.event_id,"second-run","body","receipt"))
    def test_empty_run_and_receipt(self):
        self.assertTrue(self.ledger.reserve(base,"social",NOW))
        self.assertFalse(self.ledger.start(base.event_id,""))
        self.assertTrue(self.ledger.start(base.event_id,"run"))
        self.assertTrue(self.ledger.candidate(base.event_id,"run","body"))
        self.assertFalse(self.ledger.verify(base.event_id,"run","body"," "))
    def test_unknown_is_terminal(self):
        self.assertTrue(self.ledger.reserve(base,"social",NOW))
        self.assertTrue(self.ledger.unknown(base.event_id))
        self.assertFalse(self.ledger.start(base.event_id,"run"))
        self.assertFalse(self.ledger.reserve(base,"social",NOW+21000))
    def test_thread_rate(self):
        for i,delay in enumerate([0,21000,42000,63000]):
            e=replace(base,event_id=f"event{i}",source_ts=f"event{i}",event_ms=NOW+delay)
            self.assertEqual(self.ledger.reserve(e,"social",NOW+delay),i<3)
    def test_thread_cooldown(self):
        self.assertTrue(self.ledger.reserve(base,"social",NOW))
        self.assertFalse(self.ledger.reserve(replace(base,event_id="OTHER",source_ts="2"),"social",NOW+19999))
    def test_channel_rate(self):
        for i in range(11):
            e=replace(base,event_id=f"e{i}",source_ts=f"s{i}",root_ts=f"r{i}")
            self.assertEqual(self.ledger.reserve(e,"social",NOW),i<10)
    def test_stale_reservation(self):
        self.assertFalse(self.ledger.reserve(replace(base,event_ms=NOW-900001),"social",NOW))
    def test_competing_claims(self):
        with TemporaryDirectory() as d:
            path=Path(d)/"turns.sqlite"
            with sqlite3.connect(path) as db:
                Ledger(db)
            def claim(i):
                with sqlite3.connect(path,timeout=5) as db:
                    return Ledger(db).reserve(base,"social",NOW)
            with ThreadPoolExecutor(max_workers=6) as pool:
                results=list(pool.map(claim,range(12)))
            self.assertEqual(sum(results),1)

if __name__=="__main__":
    unittest.main()
