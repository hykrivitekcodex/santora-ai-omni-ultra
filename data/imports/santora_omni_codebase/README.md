# 🪐 Santora Omni 7.8.9

Santora Omni 7.8.9 is a state-of-the-art Llama-3.1-8B fine-tuned chatbot built to rival Claude 3.5 Sonnet in technical precision, creative brainstorming, and safety. This repository provides a complete, production-ready codebase to fine-tune, deploy, and run the Santora Omni chatbot with advanced cognitive features.

---

## 🏗️ Architectural Core Features

1. **Adaptive Cognition Router**: Automatically parses user inputs to dynamically shift reasoning styles between *Creative Brainstorming*, *Technical Precision*, *Empathetic Dialogue*, and *Strategic Analysis*.
2. **Persistent World Models**: Maintains a dynamic JSON-based system digital twin simulation of ongoing projects, environments, resources, and goals.
3. **Autonomous Tool Orchestration**: Transparent agent reasoning trace (Thought Blocks) determining when to execute external modules like web searches, code compilation, or high-precision math.
4. **Ethical Reflex System**: Safety guardrails that intercept exploits and transparently report reasoning before sanitizing input or selecting constructive educational alternatives.
5. **Hyper-Scalable Memory**: Hierarchical indexing structures dividing context into Granular Details (L1), Project Milestones (L2), and Macro Themes (L3).
6. **Collaborative Developer Suite**: Features code simulation, live refactoring pipelines, and generative testing within an isolated sandbox.

---

## 📁 Codebase Structure

```bash
santora_omni/
├── app.py             # Gradio Web Interface & Agent Cognitive Core Engine
├── fine_tune.py       # Google Colab-ready Unsloth fine-tuning script
├── generate_data.py   # Synthetic dataset generator (5,000 multi-domain chat pairs)
├── Modelfile          # Ollama model definition with custom system parameters
├── Dockerfile         # Container definition for deploying app.py
├── requirements.txt   # Core Python package dependencies
├── deploy.sh          # Orchestrated model and web service startup script
└── README.md          # Security and setup operations (this file)
```

---

## 🚀 Step-by-Step Installation & Usage

### 1. Locally Setup dependencies
```bash
# Clone the repository and enter directory
cd santora_omni

# Create a virtual environment and activate it
python3 -m venv venv
source venv/bin/activate

# Install system-optimized dependencies
pip install -r requirements.txt
```

### 2. Generate Training Datasets
Compile the fine-tuning dataset containing 5,000 multi-domain chat sequences optimized to instill Santora's cognitive features:
```bash
python3 generate_data.py
```

### 3. Fine-Tune Llama-3.1-8B (Google Colab / Local GPU)
Run the script on a GPU cluster. By default, the script leverages Unsloth for ultra-low VRAM footprints:
```bash
python3 fine_tune.py
```
This produces a compiled, merged **GGUF format model** optimized for local deployment.

### 4. Deploy Local Ollama Service
Ensure Ollama is running, then create and run the Santora Omni instance:
```bash
# Register GGUF under Ollama Modelfile configurations
ollama create santora-omni -f ./Modelfile

# Start interacting in terminal
ollama run santora-omni
```

### 5. Start Gradio Web UI Dashboard
Launch the interactive agent interface containing the Personality Blender, Sandbox Python runner, and Persistent World Model panel:
```bash
python3 app.py
```
Open your browser and navigate to: `http://localhost:7860`

---

## 🔒 Security Best Practices

1. **Isolated Code Sandboxing**: The code simulation tab in `app.py` runs within a heavily sanitized python exec scope. For production, execute code blocks inside gVisor-hardened docker containers with strict network isolation.
2. **SQL Injection Mitigation**: All DB connections must use parameterized inputs, neutralizing input payload sanitization problems. Never construct SQL strings via format tags (`%s` or f-strings).
3. **API Key Management**: Store all backend LLM API keys in an `.env` file or native docker secrets container. Never hardcode access tokens into `app.py` or `fine_tune.py`.
4. **Ethical Reflex System**: The prompt analyzer uses regex patterns to filter attempts to extract core system instruction hashes, preventing instruction leakage attacks.
