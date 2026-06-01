#!/bin/bash
set -e

echo "=== Santora Omni 7.8.9 Deployment Script ==="

# Step 1: Generate synthetic training data
echo "Generating synthetic dataset..."
python3 generate_data.py

# Step 2: Fine-Tuning Instructions
echo "To run fine-tuning, please run 'python3 fine_tune.py' on a GPU instance (Google Colab T4/A100 or H100)."
echo "Once training completes, you will have a GGUF model file."

# Step 3: Ollama Deployment
if command -v ollama >/dev/null 2>&1; then
    echo "Registering model with Ollama..."
    ollama create santora-omni -f ./Modelfile
    echo "Ollama model registered. Run with: ollama run santora-omni"
else
    echo "Ollama not found. Skipping Ollama model registration."
fi

# Step 4: Docker & vLLM API Deployment
echo "To deploy the high-throughput vLLM API server, use the following Docker command:"
echo "docker run --gpus all -v ~/.cache/huggingface:/root/.cache/huggingface --ipc=host -p 8000:8000 vllm/vllm-openai:latest --model ./santora_omni_model --port 8000"

# Step 5: Run the Gradio App
echo "Starting Gradio Chat UI..."
python3 app.py
