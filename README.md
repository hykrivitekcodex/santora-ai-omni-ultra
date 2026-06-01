# Santora Omni 7.8.9

ZIP-ready project for a Streamlit chatbot, Unsloth fine-tuning workflow, Ollama GGUF deployment, vLLM API deployment, persistent memory, adaptive cognition, multimodal inputs, tool orchestration, and safety reflexes.

## Structure

```text
Santora-Omni-7.8.9/
  app.py
  streamlit_app.py
  api.py
  fine_tune.py
  generate_data.py
  launcher.py
  santora/
  ollama/
  scripts/
  data/
  data/imports/santora_omni_codebase/
  hf_space/
  Dockerfile
  docker-compose.yml
```

## Install

Windows:

```powershell
cd Santora-Omni-7.8.9
powershell -ExecutionPolicy Bypass -File scripts\install_windows.ps1
powershell -ExecutionPolicy Bypass -File scripts\run_windows.ps1
```

Linux/macOS:

```bash
cd Santora-Omni-7.8.9
bash scripts/install_linux.sh
bash scripts/run_linux.sh
```

Manual:

```bash
python -m venv .venv
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

## Run Modes

Offline smoke mode:

```bash
set SANTORA_PROVIDER=offline
set SANTORA_OFFLINE_MODE=true
python -m streamlit run streamlit_app.py
```

Ollama:

```bash
ollama serve
python -m streamlit run streamlit_app.py
```

vLLM/OpenAI-compatible:

```bash
set SANTORA_PROVIDER=openai-compatible
set OPENAI_BASE_URL=http://localhost:8000/v1
set OPENAI_API_KEY=EMPTY
set SANTORA_MODEL=santora-omni-7.8.9
python -m streamlit run streamlit_app.py
```

API:

```bash
uvicorn api:app --host 0.0.0.0 --port 8080
```

## Generate Data

```bash
python generate_data.py --count 5000
```

The generator now includes curated seed examples integrated from `C:/Users/91994/Downloads/santora_omni_codebase.zip`.

## Fine-Tune on Colab with Unsloth

```bash
pip install -U "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"
pip install -U datasets trl peft accelerate bitsandbytes transformers sentencepiece protobuf huggingface_hub trackio
python generate_data.py --count 5000
python fine_tune.py --hf-token $HF_TOKEN --max-steps 250 --synthetic-examples 1000 --report-to trackio --save-gguf
```

The script loads Llama 3.1 8B through Unsloth, mixes Alpaca with Santora synthetic examples, trains LoRA adapters, optionally merges the model, and saves GGUF for Ollama.

## Ollama

Place the GGUF at:

```text
models/gguf/santora-omni-7.8.9.Q4_K_M.gguf
```

Create the local model:

```powershell
powershell -ExecutionPolicy Bypass -File ollama\deploy.ps1
```

```bash
bash ollama/deploy.sh
```

Run:

```bash
ollama run santora-omni:7.8.9
```

## Docker and vLLM

```bash
docker compose up --build
```

Services:

- Streamlit UI: `http://localhost:7860`
- Santora API: `http://localhost:8080`
- vLLM OpenAI-compatible API: `http://localhost:8000/v1`

## Hugging Face Space

Copy the project root into a Streamlit Space and use `hf_space/README.md` metadata as the Space README front matter.

## Windows EXE Launcher

Build:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_exe.ps1
```

Run:

```powershell
.\SantoraOmniLauncher.exe
```

The launcher creates `.venv`, installs requirements, starts `streamlit_app.py`, and opens the browser.

If double-clicking the EXE closes quickly, run `RUN_SANTORA.bat` from the same folder to keep the console open and show the error.

## Security Defaults

- Code execution is disabled unless `SANTORA_ENABLE_CODE_EXECUTION=true` and the UI checkbox is enabled.
- Secrets are redacted before memory persistence.
- Do not expose the Streamlit app publicly without a reverse proxy, authentication, and rate limits.
- Uploaded files are summarized, not trusted.
- vLLM should be deployed behind authentication, TLS, rate limits, and logging.

## Imported Codebase Integration

The downloaded `santora_omni_codebase.zip` has been preserved under `data/imports/santora_omni_codebase/`.
Its dashboard concepts were adapted into the Streamlit tabs:

- `Cognitive Chat`: adaptive status indicators for cognition, tool choice, safety, and persona blend.
- `Developer Suite`: restricted sandbox demo, hierarchical memory search, and editable project world model.
- `Scenario Planner`: dynamic roadmap simulation with resource and risk reflexes.
- `Imported Codebase`: browse the original imported files directly in the app.

## Test

```bash
python scripts/smoke_test.py
python -m pytest
```
