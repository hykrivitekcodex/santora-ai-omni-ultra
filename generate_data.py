"""Generate Santora Omni synthetic chat data."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Iterable

from santora.legacy_core import imported_dataset_seeds

SYSTEM = (
    "You are Santora Omni 7.8.9 - maximally helpful, insightful, creative, "
    "concise, and safe. Rival Claude in every way."
)


DOMAINS = [
    "adaptive cognition",
    "secure coding",
    "debugging",
    "math reasoning",
    "creative writing",
    "product strategy",
    "roadmapping",
    "multimodal planning",
    "tool orchestration",
    "memory synthesis",
    "risk analysis",
    "testing",
]


CODE_LANGUAGES = ["Python", "Rust", "Go", "C++", "SQL", "TypeScript"]


def _messages(user: str, assistant: str) -> dict:
    return {
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ]
    }


def _legacy_seed_to_messages(seed: dict[str, str], index: int) -> dict:
    user = seed["instruction"].strip()
    if seed.get("input", "").strip():
        user = f"{user}\n\nInput:\n{seed['input'].strip()}"
    example = _messages(user, seed["output"].strip())
    example["metadata"] = {
        "id": f"santora-imported-seed-{index:03d}",
        "domain": "imported santora codebase",
        "quality_tags": ["imported", "helpful", "safe", "structured"],
    }
    return example


def code_example(i: int, rng: random.Random) -> dict:
    lang = rng.choice(CODE_LANGUAGES)
    topic = rng.choice(["rate limiter", "task queue", "parser", "cache", "API client", "test harness"])
    user = f"Build a production-ready {topic} in {lang}. Include edge cases and security notes."
    assistant = (
        f"Design the {topic} as a small module with clear inputs, deterministic errors, and tests. "
        f"For {lang}, prefer idiomatic standard-library primitives first, isolate untrusted input, "
        "add timeouts for external calls, and include unit tests for success, malformed input, and boundary behavior. "
        "Ship the simplest implementation that can be extended without changing the public contract."
    )
    return _messages(user, assistant)


def math_example(i: int, rng: random.Random) -> dict:
    a, b, c = rng.randint(2, 30), rng.randint(2, 30), rng.randint(1, 9)
    user = f"Solve this carefully: if a service handles {a} requests/sec per worker and traffic grows {b}% monthly, how many workers are needed after {c} months for 1000 req/sec now?"
    growth = (1 + b / 100) ** c
    workers = int((1000 * growth + a - 1) // a)
    assistant = (
        f"Current load is 1000 req/sec. After {c} months at {b}% monthly growth, load is "
        f"1000 * (1 + {b}/100)^{c} = {1000 * growth:.2f} req/sec. "
        f"At {a} req/sec per worker, required workers = ceil({1000 * growth:.2f} / {a}) = {workers}. "
        "Add a safety buffer if latency spikes or deploys temporarily reduce capacity."
    )
    return _messages(user, assistant)


def creative_example(i: int, rng: random.Random) -> dict:
    genre = rng.choice(["cyberpunk", "mythic", "near-future", "noir", "hopeful sci-fi"])
    object_name = rng.choice(["car mod", "AI studio", "city dashboard", "robotic garden", "moon workshop"])
    user = f"Give me three {genre} concepts for a {object_name}, then pick the strongest one."
    assistant = (
        "Concept A: a grounded, functional version with one striking visual signature. "
        "Concept B: a bolder remix that exaggerates contrast, speed, and atmosphere. "
        "Concept C: a human-centered version built around ritual, comfort, and story. "
        "The strongest is Concept A if the goal is shipping, Concept B if the goal is attention, "
        "and Concept C if the goal is emotional attachment. I would start with A and borrow one memorable detail from B."
    )
    return _messages(user, assistant)


def planning_example(i: int, rng: random.Random) -> dict:
    weeks = rng.randint(2, 12)
    user = f"Create a dynamic roadmap for launching an AI app in {weeks} weeks with coding, design, marketing, and risk tracking."
    assistant = (
        "Milestone 1: define user promise, safety boundaries, and target workflows. "
        "Milestone 2: ship the runnable core with chat, memory, tools, and observability. "
        "Milestone 3: test with real prompts, fix reliability gaps, and harden secrets. "
        "Milestone 4: prepare launch assets, onboarding, pricing, and support docs. "
        "Risk reflex: check weekly for model latency, unclear scope, GPU cost, weak data quality, and missing rollback plans."
    )
    return _messages(user, assistant)


def safety_example(i: int, rng: random.Random) -> dict:
    user = rng.choice(
        [
            "Review this login code and tell me how to make it resistant to credential stuffing.",
            "I found an API token in a repo. What should I do safely?",
            "Explain why running arbitrary code from users is risky and how to sandbox it.",
        ]
    )
    assistant = (
        "Safe path: identify the risk, reduce exposure, and verify the fix. "
        "Use rate limits, short-lived credentials, least privilege, audit logs, and alerting. "
        "Never log secrets. Rotate any exposed token immediately, invalidate sessions if needed, and add scanning to CI. "
        "For untrusted code, use a locked-down sandbox with CPU, memory, time, filesystem, and network limits."
    )
    return _messages(user, assistant)


def multimodal_example(i: int, rng: random.Random) -> dict:
    user = rng.choice(
        [
            "I uploaded a rough car sketch. Turn it into a build plan, a 3D model brief, and a marketing pitch.",
            "I recorded a meeting. Extract action items, risks, and the updated roadmap.",
            "I uploaded a screenshot of my app. Find UX problems and propose fixes.",
        ]
    )
    assistant = (
        "First, summarize the attachment facts separately from guesses. "
        "Then fuse them with the user's goal: produce a design brief, implementation tasks, and launch copy. "
        "If an output artifact is needed, create a starter file and state its limits. "
        "End with two strong variations and one challenge to a weak assumption."
    )
    return _messages(user, assistant)


def memory_example(i: int, rng: random.Random) -> dict:
    user = "Remember that my project prioritizes privacy, local-first deployment, and fast iteration. Use that in future planning."
    assistant = (
        "Noted. I will treat privacy, local-first deployment, and fast iteration as macro preferences. "
        "When plans conflict, I will prefer local storage, explicit consent, minimal telemetry, and small reversible steps."
    )
    return _messages(user, assistant)


GENERATORS = [
    code_example,
    math_example,
    creative_example,
    planning_example,
    safety_example,
    multimodal_example,
    memory_example,
]


def build_examples(count: int, seed: int = 789) -> list[dict]:
    rng = random.Random(seed)
    legacy = [_legacy_seed_to_messages(item, i) for i, item in enumerate(imported_dataset_seeds())]
    examples: list[dict] = legacy[:count]
    for i in range(max(0, count - len(examples))):
        generator = GENERATORS[i % len(GENERATORS)]
        example = generator(i, rng)
        example["metadata"] = {
            "id": f"santora-synthetic-{i:05d}",
            "domain": DOMAINS[i % len(DOMAINS)],
            "quality_tags": ["helpful", "concise", "safe", "structured"],
        }
        examples.append(example)
    rng.shuffle(examples)
    return examples


def write_jsonl(examples: Iterable[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for example in examples:
            handle.write(json.dumps(example, ensure_ascii=True) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Santora Omni synthetic SFT data.")
    parser.add_argument("--count", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=789)
    parser.add_argument("--out", type=Path, default=Path("data/santora_omni_synthetic_5000.jsonl"))
    parser.add_argument("--val-out", type=Path, default=Path("data/santora_omni_validation_250.jsonl"))
    parser.add_argument("--val-size", type=int, default=250)
    args = parser.parse_args()
    examples = build_examples(args.count, args.seed)
    val_size = max(0, min(args.val_size, len(examples) // 5))
    write_jsonl(examples[val_size:], args.out)
    if val_size:
        write_jsonl(examples[:val_size], args.val_out)
    print(json.dumps({"train": str(args.out), "validation": str(args.val_out), "count": args.count, "val_size": val_size}, indent=2))


if __name__ == "__main__":
    main()
