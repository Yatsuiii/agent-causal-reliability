import verify_freezes


def test_frozen_files_unchanged():
    ok, drift = verify_freezes.check()
    known = verify_freezes.known_drift()
    new = [d for d in drift if (d[0], d[1]) not in known]
    assert ok > 300
    assert new == []


def test_known_drift_list_is_current():
    # an entry that matches again (or was removed) should be dropped from the list
    _, drift = verify_freezes.check()
    assert verify_freezes.known_drift() <= {(d[0], d[1]) for d in drift}
