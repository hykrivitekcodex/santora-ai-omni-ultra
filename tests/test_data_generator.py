from generate_data import build_examples


def test_build_examples_count_and_schema() -> None:
    examples = build_examples(12, seed=1)
    assert len(examples) == 12
    first = examples[0]
    assert "messages" in first
    assert first["messages"][0]["role"] == "system"
    assert first["messages"][-1]["role"] == "assistant"
    assert "metadata" in first
