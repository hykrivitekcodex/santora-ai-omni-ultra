# Data

Generate training data:

```bash
python generate_data.py --count 5000
```

Files:

- `santora_omni_synthetic_5000.jsonl`: default generated SFT set.
- `santora_omni_validation_250.jsonl`: default validation split.
- `imports/`: small Santora files discovered from local Downloads.

Schema:

```json
{"messages":[{"role":"system","content":"..."},{"role":"user","content":"..."},{"role":"assistant","content":"..."}],"metadata":{"id":"..."}}
```
