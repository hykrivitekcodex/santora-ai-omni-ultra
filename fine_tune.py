"""Fine-tune Santora Omni 7.8.9 with Unsloth on Colab or a CUDA host.

Colab install:
    pip install -U "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"
    pip install -U datasets trl peft accelerate bitsandbytes transformers sentencepiece protobuf huggingface_hub trackio

Minimal run:
    python generate_data.py --count 5000
    python fine_tune.py --hf-token $HF_TOKEN --max-steps 250 --report-to trackio --save-gguf

Fuller run:
    python fine_tune.py --alpaca-samples 20000 --synthetic-examples 1000 --epochs 1 --save-gguf --push-to-hub --hub-model-id USER/santora-omni-7.8.9
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from generate_data import build_examples, write_jsonl


SYSTEM = (
    "You are Santora Omni 7.8.9 - maximally helpful, insightful, creative, "
    "concise, and safe. Rival Claude in every way."
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Unsloth SFT for Santora Omni 7.8.9.")
    parser.add_argument("--base-model", default="unsloth/Meta-Llama-3.1-8B-Instruct-bnb-4bit")
    parser.add_argument("--alpaca-dataset", default="tatsu-lab/alpaca")
    parser.add_argument("--alpaca-samples", type=int, default=10000)
    parser.add_argument("--santora-data", type=Path, default=Path("data/santora_omni_synthetic_5000.jsonl"))
    parser.add_argument("--synthetic-examples", type=int, default=1000)
    parser.add_argument("--output-dir", type=Path, default=Path("models/santora-omni-7.8.9-lora"))
    parser.add_argument("--merged-dir", type=Path, default=Path("models/santora-omni-7.8.9-merged"))
    parser.add_argument("--gguf-dir", type=Path, default=Path("models/gguf"))
    parser.add_argument("--gguf-quant", default="q4_k_m")
    parser.add_argument("--max-seq-length", type=int, default=4096)
    parser.add_argument("--epochs", type=float, default=1.0)
    parser.add_argument("--max-steps", type=int, default=0)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--grad-accum", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--lora-r", type=int, default=32)
    parser.add_argument("--lora-alpha", type=int, default=64)
    parser.add_argument("--seed", type=int, default=3407)
    parser.add_argument("--save-gguf", action="store_true")
    parser.add_argument("--merge-16bit", action="store_true")
    parser.add_argument("--push-to-hub", action="store_true")
    parser.add_argument("--hub-model-id", default="")
    parser.add_argument("--hf-token", default=os.getenv("HF_TOKEN", ""))
    parser.add_argument("--report-to", default="none", choices=["none", "trackio", "tensorboard"])
    parser.add_argument("--trackio-space", default=os.getenv("TRACKIO_SPACE_ID", ""))
    return parser.parse_args()


def alpaca_to_messages(example: dict) -> dict:
    instruction = (example.get("instruction") or "").strip()
    input_text = (example.get("input") or "").strip()
    output = (example.get("output") or "").strip()
    user = instruction if not input_text else f"{instruction}\n\nInput:\n{input_text}"
    return {
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user},
            {"role": "assistant", "content": output},
        ]
    }


def ensure_santora_data(path: Path, synthetic_examples: int) -> Path:
    if not path.exists():
        write_jsonl(build_examples(max(5000, synthetic_examples)), path)
    generated_path = path.parent / "santora_generated_1000_for_finetune.jsonl"
    write_jsonl(build_examples(synthetic_examples, seed=3407), generated_path)
    return generated_path


def main() -> None:
    args = parse_args()
    os.environ.setdefault("WANDB_DISABLED", "true")
    os.environ.setdefault("HF_HUB_ENABLE_HF_TRANSFER", "1")
    if args.hf_token:
        os.environ["HF_TOKEN"] = args.hf_token
    if args.trackio_space:
        os.environ["TRACKIO_SPACE_ID"] = args.trackio_space

    import torch
    from datasets import concatenate_datasets, load_dataset
    from huggingface_hub import login
    from trl import SFTConfig, SFTTrainer
    from unsloth import FastLanguageModel
    from unsloth.chat_templates import get_chat_template, train_on_responses_only

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is required for Unsloth fine-tuning. Use Colab T4/A100/L4 or a CUDA workstation.")

    if args.hf_token:
        login(token=args.hf_token)

    generated_path = ensure_santora_data(args.santora_data, args.synthetic_examples)

    alpaca = load_dataset(args.alpaca_dataset, split="train")
    if args.alpaca_samples and args.alpaca_samples < len(alpaca):
        alpaca = alpaca.shuffle(seed=args.seed).select(range(args.alpaca_samples))
    alpaca = alpaca.map(alpaca_to_messages, remove_columns=alpaca.column_names)

    santora_existing = load_dataset("json", data_files=str(args.santora_data), split="train")
    santora_generated = load_dataset("json", data_files=str(generated_path), split="train")
    dataset = concatenate_datasets([alpaca, santora_existing, santora_generated]).shuffle(seed=args.seed)

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.base_model,
        max_seq_length=args.max_seq_length,
        dtype=None,
        load_in_4bit=True,
    )
    tokenizer = get_chat_template(tokenizer, chat_template="llama-3.1")
    model = FastLanguageModel.get_peft_model(
        model,
        r=args.lora_r,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_alpha=args.lora_alpha,
        lora_dropout=0,
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=args.seed,
        use_rslora=True,
    )

    def format_batch(batch: dict) -> dict:
        texts = [
            tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
            for messages in batch["messages"]
        ]
        return {"text": texts}

    dataset = dataset.map(format_batch, batched=True, remove_columns=dataset.column_names)
    split = dataset.train_test_split(test_size=min(500, max(1, len(dataset) // 20)), seed=args.seed)

    train_args = SFTConfig(
        output_dir=str(args.output_dir),
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        warmup_steps=25,
        num_train_epochs=args.epochs if args.max_steps <= 0 else 1,
        max_steps=args.max_steps if args.max_steps > 0 else -1,
        learning_rate=args.learning_rate,
        logging_steps=10,
        eval_strategy="steps",
        eval_steps=100,
        save_steps=250,
        bf16=torch.cuda.is_bf16_supported(),
        fp16=not torch.cuda.is_bf16_supported(),
        optim="adamw_8bit",
        weight_decay=0.01,
        lr_scheduler_type="cosine",
        seed=args.seed,
        report_to=args.report_to,
        run_name="santora-omni-7.8.9-sft",
        dataset_text_field="text",
        max_length=args.max_seq_length,
    )

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=split["train"],
        eval_dataset=split["test"],
        args=train_args,
    )
    trainer = train_on_responses_only(
        trainer,
        instruction_part="<|start_header_id|>user<|end_header_id|>\n\n",
        response_part="<|start_header_id|>assistant<|end_header_id|>\n\n",
    )
    trainer.train()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(args.output_dir))
    tokenizer.save_pretrained(str(args.output_dir))

    if args.merge_16bit or args.save_gguf:
        args.merged_dir.mkdir(parents=True, exist_ok=True)
        model.save_pretrained_merged(str(args.merged_dir), tokenizer, save_method="merged_16bit")

    if args.save_gguf:
        args.gguf_dir.mkdir(parents=True, exist_ok=True)
        model.save_pretrained_gguf(str(args.gguf_dir), tokenizer, quantization_method=args.gguf_quant)

    if args.push_to_hub:
        if not args.hub_model_id:
            raise ValueError("--hub-model-id is required with --push-to-hub")
        model.push_to_hub(args.hub_model_id)
        tokenizer.push_to_hub(args.hub_model_id)


if __name__ == "__main__":
    main()
