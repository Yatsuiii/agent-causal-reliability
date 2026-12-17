"""Every offline analysis reproduces the committed scores, outputs and generated scenario files."""
import pytest

import rerun_offline


@pytest.fixture(scope="module")
def tree(tmp_path_factory):
    return rerun_offline.copy_tree(tmp_path_factory.mktemp("rerun"))


@pytest.mark.parametrize("job", rerun_offline.JOBS, ids=rerun_offline.job_name)
def test_reproduces(job, tree):
    ok, msg = rerun_offline.run_job(job, tree)
    assert ok, msg
