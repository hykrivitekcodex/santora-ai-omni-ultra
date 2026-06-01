# Security Best Practices

- Keep `SANTORA_ENABLE_CODE_EXECUTION=false` in production unless the app runs inside a locked-down sandbox.
- Do not expose Gradio with `SANTORA_SHARE=true` unless `SANTORA_AUTH_TOKEN` is set.
- Treat every uploaded file as untrusted. Keep uploads out of privileged directories.
- Store API keys in environment variables or a secret manager, not source code.
- Rotate any key pasted into chat. Santora redacts obvious secrets from memory, but redaction is not a security boundary.
- Put vLLM behind TLS, authentication, rate limits, request size limits, and audit logging.
- Use least-privilege filesystem permissions for `runtime/`, `generated/`, and `models/`.
- Run Docker with GPU access only for the vLLM service. Keep the Gradio/API container without host mounts except explicit runtime folders.
- Review generated code before execution. The built-in scanner is lightweight and does not replace a real security review.
- Validate fine-tuning data for private information, copyrighted material, toxic content, and prompt-injection strings before training.
