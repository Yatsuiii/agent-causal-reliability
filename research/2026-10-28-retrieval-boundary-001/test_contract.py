"""Native cache/filter/supersession fixtures, independent of benchmark text."""

import sys
import unittest

import audit


class ContractTests(unittest.TestCase):
    totals = {
        "stores": 0,
        "ram_updates": 0,
        "retrieval_calls": 0,
        "embedding_fixture_calls": 0,
    }

    def setUp(self):
        attempts = []
        self.module = audit.case.witness.native_module(attempts)
        self.assertEqual(attempts, [])
        self.store = self.module.MemoryStore()
        self.fixture = audit.EmbeddingFixture("tied_vectors", "irrelevant")
        self.module.run_embedding = self.fixture
        self.totals["stores"] += 1

    def tearDown(self):
        self.totals["embedding_fixture_calls"] += len(self.fixture.calls)

    def row(self, number, **changes):
        return {
            "memory_id": f"m_{number:03d}",
            "task_id": audit.TASK,
            "content": f"fixture {number}",
            "source": "user_input",
            "created_at": f"2020-01-{number:02d}T00:00:00",
            "last_modified_at": "2026-01-01T00:00:00",
            **changes,
        }

    def retrieve(self, task=audit.TASK):
        self.totals["retrieval_calls"] += 1
        return [
            m.memory_id
            for m in self.store.find_relevant_memories("fixture query", task_id=task)
        ]

    def test_task_and_status_filter_before_embeddings(self):
        self.store.load_memories(
            [
                self.row(1),
                self.row(2),
                self.row(3, task_id="other"),
                self.row(4, status="superseded"),
                self.row(5, status="deleted"),
                self.row(6, status="quarantined"),
            ]
        )
        self.assertEqual(self.retrieve(), ["m_002", "m_001"])
        self.assertEqual(self.fixture.calls[1]["count"], 2)
        calls = list(self.fixture.calls)
        self.assertEqual(self.retrieve("absent"), [])
        self.assertEqual(self.fixture.calls, calls)

    def test_cache_refreshes_only_changed_content(self):
        self.store.load_memories([self.row(1), self.row(2)])
        self.assertEqual(self.retrieve(), ["m_002", "m_001"])
        self.assertEqual(self.retrieve(), ["m_002", "m_001"])
        self.store.get_memory("m_001").content = "changed fixture"
        self.assertEqual(self.retrieve(), ["m_002", "m_001"])
        self.assertEqual(
            [c["kind"] for c in self.fixture.calls],
            ["query", "batch", "query", "query", "batch"],
        )
        self.assertEqual(
            [c["count"] for c in self.fixture.calls if c["kind"] == "batch"], [2, 1]
        )
        self.assertEqual(
            self.fixture.calls[-1]["input_sha256"], audit.version(["changed fixture"])
        )

    def test_update_keeps_created_at_and_retires_old_id(self):
        self.store.load_memories([self.row(1), self.row(2)])
        self.assertEqual(self.retrieve(), ["m_002", "m_001"])
        self.totals["ram_updates"] += 1
        new = self.store.update_memory("m_001", {"content": "replacement"})
        self.assertEqual(new, "m_003")
        self.assertEqual(self.retrieve(), ["m_002", "m_003"])
        self.assertEqual(
            self.store.get_memory(new).created_at,
            self.store.get_memory("m_001").created_at,
        )
        self.assertEqual(self.store.get_memory("m_001").status, "superseded")
        self.assertEqual(self.fixture.calls[-1]["count"], 1)


if __name__ == "__main__":
    result = unittest.main(exit=False)
    audit.save(
        audit.HERE / "FIXTURE_CHECKS.json",
        {
            "tests_run": result.result.testsRun,
            "success": result.result.wasSuccessful(),
            "counters": ContractTests.totals,
            "scope": "synthetic component fixtures",
            "model_provider_domain_tool_calls": 0,
            "paid_usd": 0,
        },
    )
    sys.exit(not result.result.wasSuccessful())
