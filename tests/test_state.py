import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "agent"))

from state import IncidentTracker  # noqa: E402


def test_incident_cycle():
    t = IncidentTracker(grace=60)
    assert t.update("OK", 0) is None
    assert t.update("FAILING", 10) == {"event": "suspect"}
    assert t.update("FAILING", 40) is None                        # still inside the grace window
    assert t.update("FAILING", 75) == {"event": "incident", "mttd": 65}
    assert t.update("FAILING", 85) is None                        # no duplicate alert
    assert t.update("OK", 300) == {"event": "resolved", "mttr": 290}


def test_short_blip_is_not_an_incident():
    t = IncidentTracker(grace=60)
    t.update("FAILING", 0)
    assert t.update("OK", 20) == {"event": "cleared"}


def test_unknown_keeps_state():
    t = IncidentTracker(grace=60)
    t.update("FAILING", 0)
    assert t.update("UNKNOWN", 30) is None
    assert t.state == "SUSPECT"