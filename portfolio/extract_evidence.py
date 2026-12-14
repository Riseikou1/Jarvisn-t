"""Export small, shareable figure inputs from existing local Jarvisn't artifacts."""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import torch

from jarvisnt.gpt import GPT, GPTConfig
from jarvisnt.tokenizer import RustBPETokenizer


def checkpoint(root, directory, step):
    folder = root / directory / "d24"
    metadata = json.loads((folder / f"meta_{step:06}.json").read_text())
    path = folder / f"model_{step:06}.pt"
    tensors = torch.load(path, mmap=True, weights_only=True, map_location="cpu")
    return metadata, path, {key.removeprefix("_orig_mod."): value for key, value in tensors.items()}


def inspect_checkpoints(root):
    checkpoints = {}
    for label, directory, step in [
        ("base", "base_checkpoints", 5568),
        ("chat", "chatsft_checkpoints", 467),
        ("custom", "customsft_checkpoints", 100),
    ]:
        if label == "custom" and not (root / directory / "d24" / f"model_{step:06}.pt").is_file():
            continue
        meta, path, tensors = checkpoint(root, directory, step)
        config = GPTConfig(**meta["model_config"])
        with torch.device("meta"):
            model = GPT(config)
        model.load_state_dict(tensors, strict=True, assign=True)
        counts = Counter()
        for tensor in tensors.values():
            counts[str(tensor.dtype).removeprefix("torch.")] += tensor.numel()
        checkpoints[label] = {
            "metadata": meta,
            "checkpoint_bytes": path.stat().st_size,
            "dtype_parameter_counts": dict(counts),
            "parameters": model.num_scaling_params(),
            "windows": [window for window, _ in model.window_sizes],
        }
        if label == "chat":
            heads = config.n_head
            checkpoints[label]["value_projection_rms"] = [
                tensors[f"transformer.h.{index}.attn.c_v.weight"]
                .float().reshape(heads, -1).square().mean(dim=1).sqrt().tolist()
                for index in range(config.n_layer)
            ]
            checkpoints[label]["attention_matrix_parameters"] = sum(
                tensor.numel() for key, tensor in tensors.items() if ".attn." in key
            )
            checkpoints[label]["ffn_matrix_parameters"] = sum(
                tensor.numel() for key, tensor in tensors.items() if ".mlp." in key
            )
    return checkpoints


def parse_logs(artifacts):
    path = artifacts / "logs/jarvisnt-chatsft-eval.log"
    log = path.read_text()
    pattern = (
        r"^step (\d+)(/\d+)? .*?loss: ([\d.]+) .*?dt: ([\d.]+)ms "
        r"\| tok/sec: ([\d,]+).*?total time: ([\d.]+)m"
    )
    train = {"base": {}, "chat": {}}
    for step, denominator, loss, duration, tps, elapsed in re.findall(pattern, log, re.M):
        train["base" if denominator else "chat"][int(step)] = {
            "loss": float(loss), "step_ms": float(duration),
            "tokens_per_second": int(tps.replace(",", "")), "timed_minutes": float(elapsed),
        }
    valid = {"base": {}, "chat": {}}
    for step, bpb in re.findall(r"^Step (\d+) \| Validation bpb: ([\d.]+)", log, re.M):
        valid["base" if int(step) > 1000 else "chat"][int(step)] = float(bpb)
    peak_mib = [float(x) for x in re.findall(r"^Peak memory usage: ([\d.]+)MiB", log, re.M)]
    assert len(peak_mib) == 2 and max(train["chat"]) == 467
    chat_final = log.split("Step 00467 | Validation bpb:", 1)[1].split("Saved optimizer state", 1)[0]
    chat_metrics = {
        name: {"correct": int(correct), "count": int(total)}
        for correct, total, name in re.findall(
            r"Final: (\d+)/(\d+) \([\d.]+%\)\n\s+(\S+):", chat_final
        )
    }
    core, chatcore_cat = re.search(
        r"Step 00467 \| ChatCORE: ([\d.]+) \| ChatCORE_cat: ([\d.]+)", log
    ).groups()
    standalone_train, standalone_val = re.search(
        r"^train bpb: ([\d.]+)\nval bpb: ([\d.]+)", log, re.M
    ).groups()
    cli_failure = re.search(
        r"^User: i mean i ate 4 of them sry\n\nAssistant: (.+?)<\|assistant_end\|>", log, re.M
    ).group(1)
    csv_path = artifacts / "base_eval/base_model_005568.csv"
    base_rows = {}
    for name, accuracy, centered in list(csv.reader(csv_path.read_text().splitlines()))[1:]:
        base_rows[name.strip()] = {
            "accuracy": float(accuracy) if accuracy.strip() else None, "centered": float(centered),
        }
    return {
        "train": train, "validation_bpb": valid, "peak_allocated_mib": peak_mib,
        "chat_metrics": chat_metrics, "chatcore": float(core), "chatcore_categorical": float(chatcore_cat),
        "base_metrics": base_rows,
        "base_in_run_core": float(re.search(r"wandb:\s+core_metric ([\d.]+)", log).group(1)),
        "base_logged_flops": int(re.search(r"wandb:\s+total_training_flops (\d+)", log).group(1)),
        "base_standalone_bpb": {"train": float(standalone_train), "validation": float(standalone_val)},
        "chat_training_rows": int(re.search(r"^Training mixture: ([\d,]+) rows", log, re.M).group(1).replace(",", "")),
        "chat_cli_arithmetic_response": cli_failure,
        "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (path, csv_path)},
    }


def tokenizer_example(root):
    tokenizer = RustBPETokenizer.from_directory(str(root / "tokenizer"))
    sentence = "What is the capital of Mongolia?"
    ids = tokenizer.encode(sentence)
    assert tokenizer.decode(ids) == sentence
    return {
        "sentence": sentence, "ids": ids,
        "pieces": [tokenizer.decode_single_token_bytes(i).decode("utf-8") for i in ids],
        "special": {token: tokenizer.encode_special(token) for token in sorted(tokenizer.get_special_tokens())},
        "size": tokenizer.get_vocab_size(),
    }


def sft_example(directory):
    paths = {name: directory / f"{name}.jsonl" for name in ("identity", "personality")}
    data = {name: [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
            for name, path in paths.items()}
    return {
        "counts": {name: len(rows) for name, rows in data.items()},
        "example": data["identity"][0],
        "source_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths.values()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache/jarvisnt")
    parser.add_argument("--artifacts", type=Path, default=Path.home() / "Downloads/jarvisnt-artifacts")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "assets/evidence.json")
    args = parser.parse_args()
    evidence = {
        "checkpoints": inspect_checkpoints(args.cache), "logs": parse_logs(args.artifacts),
        "tokenizer": tokenizer_example(args.cache), "datasets": sft_example(args.artifacts / "datasets"),
    }
    args.output.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
