# SteerDistill

**SteerDistill trains low-bit LLM agents with closed-loop teacher steering.**
It distills verified corrections from failed rollouts so agents can act without
guidance at inference time.

**[Paper](https://arxiv.org/abs/2611.13410) | [Project and cases](https://air-embodied-brain.github.io/SteerDistill) | [Model weights](docs/benchmarks.md#qwen3-8b-downloads) | [Quickstart](#quickstart-qwen3-8b-on-bfcl-v4) | [Training](docs/training/README.md) | [Evaluation](docs/evaluation/README.md) | [For agents](#for-agents)**

## Demo

https://github.com/user-attachments/assets/d6ec6bcd-5942-4bce-87a7-7fbcfdbb1c0e

## News

- **2026-12:** [SteerDistill](https://arxiv.org/abs/2611.13410) has been accepted to **ICLR 2027**!
- **2026-11:** Released Qwen3-8B post-RL BF16 and SteerDistill W4A16 checkpoints for all five benchmarks. [Download weights](docs/benchmarks.md#qwen3-8b-downloads).
- **2026-11:** Released the SteerDistill [paper](https://arxiv.org/abs/2611.13410), code, and [project site](https://air-embodied-brain.github.io/SteerDistill). The paper ranked [#2 on Hugging Face Daily Papers](https://huggingface.co/papers/date/2026-11-12).

## Models and benchmarks

| Model          | Training precisions | Training guide                                    |
| -------------- | ------------------- | ------------------------------------------------- |
| Qwen3-8B       | W4A16, W4A8, W2A16  | [Qwen3-8B](docs/training/README.md#qwen3-8b)      |
| Qwen3.5-4B     | W4A16               | [Qwen3.5-4B](docs/training/README.md#qwen35-4b)   |
| Gemma 4 12B-it | W4A16               | [Gemma 4](docs/training/README.md#gemma-4-12b-it) |

BFCL V4 and tau2-Bench share a tool-use checkpoint and training run for each
model. WebShop, ALFWorld, and Search QA each use their own checkpoint and
training run. See [benchmark setup](docs/benchmarks.md) for data and environment
requirements and the [precision guide](docs/training/precision.md) for quantization
schemes and runtime backends.

Download the post-RL BF16 starting weights and trained SteerDistill W4A16
checkpoints for all five benchmarks from the [Qwen3-8B download table](docs/benchmarks.md#qwen3-8b-downloads).

## Requirements

- Linux, Bash, and NVIDIA GPUs. The reference training setup uses eight A100 80GB GPUs.
- Python 3.10 for training, with [pinned dependencies](requirements/training.lock).
- Separate inference and benchmark environments; the tool-use adapter uses Python 3.12.
- vLLM with support for the selected model architecture and quantized kernels.

See [environment setup](docs/reproducibility.md) for versions, CUDA configuration,
and external source revisions.

## Setup

### Install

```bash
git clone https://github.com/air-embodied-brain/SteerDistill.git
cd SteerDistill

python3.10 -m venv .venv
.venv/bin/python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cu126
.venv/bin/python -m pip install -r requirements/training.lock
.venv/bin/python -m pip install --no-deps -e .
```

Prepare the inference, benchmark, and tool-adapter environments following
[environment setup](docs/reproducibility.md).

### Configure

```bash
cp configs/local.example.env configs/local.env
chmod 600 configs/local.env
```

Set checkpoint, data, environment, GPU, and API settings in `configs/local.env`.
Launchers load this file automatically. The default route is Qwen3-8B with
BFCL V4. See [local configuration](docs/benchmarks.md#local-configuration)
for overrides and the [Qwen3-8B download table](docs/benchmarks.md#qwen3-8b-downloads)
for the default BF16 checkpoint.

### Check prerequisites

```bash
bash scripts/validate/preflight.sh
```

## Quickstart: Qwen3-8B on BFCL V4

Download Qwen3-8B-AWM (BF16) from the
[checkpoint table](docs/benchmarks.md#qwen3-8b-downloads) and set
`QWEN3_8B_TOOL_USE_MODEL` in `configs/local.env` to its local directory.
Prepare the [tool-use training inputs](docs/benchmarks.md#tool-use-training)
and configure `SERPAPI_API_KEY` for web-search evaluation. Then run:

```bash
bash scripts/run/run_benchmark.sh full --model qwen3_8b --benchmark bfcl_v4
```

This checks prerequisites, prepares calibration data, calibrates clipping,
exports the quantized student, runs online training, and evaluates the latest
completed checkpoint. Outputs go to
`$STEER_ASSET_ROOT/runs/qwen3_8b/bfcl_v4/`.

## Documentation

| Guide                                                | Contents                                      |
| ---------------------------------------------------- | --------------------------------------------- |
| [Data preparation](docs/data/README.md)              | Training inputs and calibration preprocessing |
| [Quantization and training](docs/training/README.md) | Model-specific commands and training outputs  |
| [Evaluation](docs/evaluation/README.md)              | Benchmark protocols and checkpoint selection  |

## For agents

Read [the agent guide](docs/agents.md) for the paper-to-code map, configuration
rules, expected artifacts, and a minimal run sequence. It also explains internal
names such as `skill`, which refers to a stored steering prompt.

## Citation

If you use SteerDistill, please cite our paper:

```bibtex
@misc{cui2026steerdistill,
  title = {{SteerDistill}: Quantizing {LLM} Agents via Closed-Loop Teacher Steering},
  author = {Genming Cui and Xiangyu Li and Zixu Hao and Xin Ding
            and Yunxin Liu and Ting Cao},
  year = {2026},
  eprint = {2611.13410},
  archivePrefix = {arXiv},
  primaryClass = {cs.AI},
  doi = {10.48550/arXiv.2611.13410},
  url = {https://arxiv.org/abs/2611.13410}
}
```

Download [CITATION.bib](CITATION.bib); structured citation metadata are in
[CITATION.cff](CITATION.cff).

## Acknowledgments and license

We thank the authors of BitDistiller, the benchmark environments, and the
inference libraries used by this project. See [third-party notices](docs/third_party_notices.md)
for attribution and component terms.

SteerDistill uses the [MIT License](LICENSE), with Apache-2.0 terms for
incorporated GPTQ-triton material. Models and datasets retain their providers' licenses.
