from santora.cognition import detect_mode, detect_tools, make_runtime_decision


def test_detect_mode_for_code() -> None:
    assert detect_mode("Please debug this Python API and write tests") == "coding"


def test_detect_mode_for_planning() -> None:
    assert detect_mode("Build a roadmap with milestones, risks, and timeline") == "planning"


def test_detect_tools_for_security_and_roadmap() -> None:
    tools = detect_tools("Review SQL injection risk and create a launch roadmap")
    assert "secure_code_review" in tools
    assert "roadmap_builder" in tools


def test_runtime_decision_blends_persona() -> None:
    decision = make_runtime_decision("Brainstorm a campaign", selected_mode="auto")
    assert decision.mode == "creative"
    assert "Designer" in decision.personas
