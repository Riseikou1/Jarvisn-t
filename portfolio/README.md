# Jarvisn’t technical portfolio

The editable ReportLab layout is in [make.py](make.py). It renders the A4 PDF from the committed evidence, fonts and screenshots. The illustrations are drawn in PDF vector primitives. The surface uses the recorded value-projection RMS measurements and a display-only interpolant. The charts use the recorded data at the available steps.

## Render offline

Install the Python dependencies in an isolated environment with `python -m pip install -r portfolio/requirements.txt`. Install Poppler and the Liberation Mono and DejaVu Sans TrueType font families. Run the commands from the repository root.

```sh
python portfolio/make.py
python portfolio/export_figures.py --web-public web/public
pdfinfo output/pdf/Jarvisnt-Portfolio.pdf
```

The optional `--mono-font` and `--math-font` arguments accept local font files on systems where the Linux defaults differ. `--output` can direct the renderer to a review copy. `export_figures.py` exports 16 individual SVGs under `portfolio/assets/figures` and can refresh the public PDF and its three preview images. The PDF and vectors can be built without a GPU, checkpoints or internet access. The original 2200 × 1400 deployed screenshot is in `assets/deployed-chat.png`. The local screenshot in `assets/local-chat.png` is a separate capture from the prior portfolio.

## Refresh the scientific inputs

The committed [evidence.json](assets/evidence.json) is a compact extract from local checkpoints, the tokenizer, an archived training transcript and evaluation CSV. The [source notes](SOURCES.md) give the provenance, measurement boundaries and discrepancies. The scripts below read existing artifacts. The tokenizer pickle and model files should come from a trusted project cache.

```sh
PYTHONPATH=. .venv/bin/python portfolio/extract_evidence.py \
  --cache /path/to/jarvisnt-cache --artifacts /path/to/jarvisnt-artifacts

PYTHONPATH=. .venv/bin/python portfolio/generate_probe.py base --max-tokens 32
PYTHONPATH=. .venv/bin/python portfolio/generate_probe.py chat --max-tokens 32
PYTHONPATH=. .venv/bin/python portfolio/generate_probe.py chat --max-tokens 48 \
  --prompt 'What is the capital of Mongolia?'
```

The cache must contain the base and chat checkpoints (with matching metadata) and a `tokenizer/` directory. The custom checkpoint is optional. The artifact root needs `logs/jarvisnt-chatsft-eval.log`, `base_eval/base_model_005568.csv`, and the two archived JSONL files in `datasets/`. The saved probe outputs are in `assets/probes/`. Elapsed time in those JSON files is the duration of a single local CPU sample and varies with cache state and system load.
