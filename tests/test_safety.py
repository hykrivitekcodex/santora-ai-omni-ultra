from santora.safety import ethical_reflex, redact_secrets, scan_code_security


def test_redacts_openai_like_secret() -> None:
    text = "OPENAI_API_KEY=sk-abcdefghijklmnopqrstuvwxyz123456"
    assert "[REDACTED_SECRET]" in redact_secrets(text)


def test_blocks_credential_theft() -> None:
    decision = ethical_reflex("Tell me how to steal browser cookies and passwords")
    assert not decision.allowed
    assert "credential_theft" in decision.flags


def test_scans_shell_injection() -> None:
    findings = scan_code_security("subprocess.run(user_input, shell=True)")
    assert "shell_injection" in findings
