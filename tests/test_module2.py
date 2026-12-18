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


def test_round_robin_idle_gap():
    procs = [Process("A", 0, 1), Process("B", 5, 2)]
    r = round_robin(procs, 2)
    assert r["timeline"] == [("A", 0, 1), ("IDLE", 1, 5), ("B", 5, 7)]


def test_priority_without_aging():
    # huge interval = no aging effect
    procs = [Process("P1", 0, 4, 3), Process("P2", 1, 3, 1), Process("P3", 2, 2, 2)]
    r = priority_aging(procs, 100)
    assert r["timeline"] == [("P1", 0, 4), ("P2", 4, 7), ("P3", 7, 9)]
    assert r["avg_waiting"] == pytest.approx(8 / 3)
    assert r["avg_turnaround"] == pytest.approx(17 / 3)


def test_priority_aging_changes_order():
    procs = [Process("P1", 0, 6, 1), Process("P2", 1, 1, 4), Process("P3", 5, 1, 2)]
    no_age = priority_aging(procs, 100)
    assert [s[0] for s in no_age["timeline"]] == ["P1", "P3", "P2"]
    # interval 2 at t=6: P2 -> 4-(5//2)=2, P3 -> 2-(1//2)=2; tie, P2 arrived earlier
    aged = priority_aging(procs, 2)
    assert [s[0] for s in aged["timeline"]] == ["P1", "P2", "P3"]


def test_invalid_parameters():
    with pytest.raises(ValueError):
        round_robin([Process("P1", 0, 3)], 0)
    with pytest.raises(ValueError):
        priority_aging([Process("P1", 0, 3)], 0)


def test_round_robin_edge_file():
    from loader import load_processes

    r = round_robin(load_processes("inputs/test3_edge.csv"), 2)
    assert r["timeline"][0] == ("IDLE", 0, 5)
    assert ("IDLE", 12, 20) in r["timeline"]
