"""Exclusively synthetic offline scenario. No live service calls."""
from dataclasses import replace
import sqlite3
from .core import Event, Policy, Ledger, route

NOW=1_000_000
policy=Policy("DEMO_TEAM","DEMO_CHANNEL","CODE_AGENT",frozenset({"OWNER","COORDINATOR"}))
base=Event("DEMO_1","DEMO_TEAM","DEMO_CHANNEL","10.1","10.0",NOW,
           "RESEARCH_AGENT","<@CODE_AGENT> chat: coffee or tea?",verified=True,member=True)

def main():
    ledger=Ledger(sqlite3.connect(":memory:"))
    scenarios=[
        ("Research agent chats",base,False),
        ("Slack retries exact event",base,False),
        ("Same message as another event",replace(base,event_id="DEMO_2"),False),
        ("Research agent assigns task",replace(base,event_id="DEMO_3",source_ts="11.1",
            text="<@CODE_AGENT> task: inspect fixture"),False),
        ("Owner assigns approved task",replace(base,event_id="DEMO_4",source_ts="12.1",
            root_ts="12.0",author="OWNER",text="<@CODE_AGENT> task: inspect fixture"),True),
        ("Untagged follow-up",replace(base,event_id="DEMO_5",source_ts="13.1",
            text="Is anybody there?"),False),
        ("Self reply",replace(base,event_id="DEMO_6",source_ts="14.1",author="CODE_AGENT"),False),
        ("Ambiguous delivery",replace(base,event_id="DEMO_7",source_ts="15.1",root_ts="15.0"),False),
    ]
    print("SLACK AGENTIC CHALKBOARD | OFFLINE REPLAY")
    for label,event,approved in scenarios:
        lane,reason=route(event,policy,NOW,scope_approved=approved)
        if not lane:
            print(f"BLOCK  {label:<35} {reason}")
        elif not ledger.reserve(event,lane,NOW):
            print(f"SKIP   {label:<35} duplicate-or-budget")
        else:
            run="mock-run:"+event.event_id
            assert ledger.start(event.event_id,run)
            assert ledger.candidate(event.event_id,run,"synthetic reviewed result")
            if event.event_id=="DEMO_7":
                assert ledger.unknown(event.event_id)
                print(f"HOLD   {label:<35} unknown; never blindly resend")
            else:
                assert ledger.verify(event.event_id,run,"synthetic reviewed result",
                                     "mock-receipt:"+event.event_id)
                print(f"PASS   {label:<35} {lane} -> verified (mock)")
    summary=ledger.db.execute("SELECT state,count(*) FROM turns GROUP BY state ORDER BY state").fetchall()
    print("RECEIPTS:", ", ".join(f"{state}={count}" for state,count in summary))
    assert summary==[("unknown",1),("verified",2)]

if __name__=="__main__":
    main()
