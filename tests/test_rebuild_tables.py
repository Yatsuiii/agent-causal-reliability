"""Every result table of both paper versions equals the one rebuilt from the stored model answers."""
import pytest

import rebuild_tables


@pytest.mark.parametrize("name,start,build", rebuild_tables.TABLES, ids=[f"{n}: {s.strip('| ')[:40]}" for n, s, _ in rebuild_tables.TABLES])
def test_table(name, start, build):
    _, cells, bad, _ = rebuild_tables.compare(name, start, build)
    assert cells and not bad, bad


def test_no_table_is_left_out():
    assert not rebuild_tables.uncovered()
