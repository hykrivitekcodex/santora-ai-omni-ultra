---
title: Santora Omni 7.8.9
emoji: S
colorFrom: teal
colorTo: slate
sdk: streamlit
sdk_version: 1.39.0
app_file: streamlit_app.py
pinned: false
license: mit
hardware: a10g-small
---

# Santora Omni 7.8.9

Deploy files at the repository root of a Hugging Face Streamlit Space:

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Required Space secrets for an external vLLM/OpenAI-compatible endpoint:

```text
SANTORA_PROVIDER=openai-compatible
OPENAI_BASE_URL=https://YOUR-ENDPOINT/v1
OPENAI_API_KEY=YOUR_KEY
SANTORA_MODEL=santora-omni-7.8.9
SANTORA_ENABLE_CODE_EXECUTION=false
```
