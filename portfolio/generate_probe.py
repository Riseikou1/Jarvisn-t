"""Run the same small, deterministic prompt through two local checkpoints."""

import argparse
import json
import time
from pathlib import Path

import torch

from extract_evidence import checkpoint
from jarvisnt.engine import Engine
from jarvisnt.gpt import GPT, GPTConfig
from jarvisnt.tokenizer import RustBPETokenizer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["base", "chat"])
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache/jarvisnt")
    parser.add_argument("--max-tokens", type=int, default=24)
    parser.add_argument("--prompt", default="Explain gravity in one sentence.")
    args = parser.parse_args()
    torch.set_num_threads(4)
    directory, step = ("base_checkpoints", 5568) if args.stage == "base" else ("chatsft_checkpoints", 467)
    metadata, _, tensors = checkpoint(args.cache, directory, step)
    config = GPTConfig(**metadata["model_config"])
    with torch.device("meta"):
        model = GPT(config)
    model.load_state_dict(tensors, strict=True, assign=True)
    model.cos, model.sin = model._precompute_rotary_embeddings(model.rotary_seq_len, config.n_embd // config.n_head)
    model.eval()
    tokenizer = RustBPETokenizer.from_directory(str(args.cache / "tokenizer"))
    engine = Engine(model, tokenizer)
    prompt = args.prompt
    if args.stage == "base":
        tokens = tokenizer.encode(prompt, prepend=tokenizer.get_bos_token_id())
    else:
        tokens = tokenizer.render_for_completion({"messages": [{"role": "user", "content": prompt}, {"role": "assistant", "content": ""}]})
    stop = {tokenizer.get_bos_token_id(), tokenizer.encode_special("<|assistant_end|>")}
    output = []
    started = time.perf_counter()
    for column, _ in engine.generate(tokens, max_tokens=args.max_tokens, temperature=0.0):
        if column[0] in stop:
            break
        output.append(column[0])
    print(json.dumps({
        "stage": args.stage, "checkpoint_step": step, "prompt": prompt, "temperature": 0,
        "max_new_tokens": args.max_tokens, "generated_tokens": len(output),
        "response": tokenizer.decode(output), "local_elapsed_seconds": round(time.perf_counter() - started, 3),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
