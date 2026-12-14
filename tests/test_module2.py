import pytest
from loader import Process
from module2_rr_priority import round_robin, priority_aging


def test_round_robin_hand_worked():
    # P1(arr0,burst5) P2(1,3) P3(2,1), quantum 2 -- worked by hand
    procs = [Process("P1", 0, 5), Process("P2", 1, 3), Process("P3", 2, 1)]
    r = round_robin(procs, 2)
    assert r["timeline"] == [
        ("P1", 0, 2),
        ("P2", 2, 4),
        ("P3", 4, 5),
        ("P1", 5, 7),
        ("P2", 7, 8),
        ("P1", 8, 9),
    ]
    comp = {row["pid"]: row["completion"] for row in r["rows"]}
    assert comp == {"P1": 9, "P2": 8, "P3": 5}
    assert r["avg_waiting"] == pytest.approx(10 / 3)
    assert r["avg_turnaround"] == pytest.approx(19 / 3)
    assert r["avg_response"] == pytest.approx(1.0)
