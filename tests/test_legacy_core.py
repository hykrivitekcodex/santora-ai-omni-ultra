from santora.legacy_core import (
    HierarchicalMemoryIndex,
    classify_dashboard_intent,
    imported_dataset_seeds,
    roadmapping_report,
    secure_python_sandbox,
)


def test_dashboard_intent_detects_strategy() -> None:
    assert classify_dashboard_intent("Create a roadmap with budget and milestones") == "Strategic Analysis"


def test_memory_index_queries_layers() -> None:
    memory = HierarchicalMemoryIndex()
    memory.remember("Streamlit UI was integrated")
    assert "Streamlit" in memory.query("streamlit")


def test_sandbox_blocks_imports() -> None:
    assert "blocked" in secure_python_sandbox("import os").lower()


def test_roadmap_report_contains_risk() -> None:
    assert "Risk profile" in roadmapping_report(1.0, 1, 1000.0, "Test")


def test_imported_dataset_seeds_available() -> None:
    assert imported_dataset_seeds()
