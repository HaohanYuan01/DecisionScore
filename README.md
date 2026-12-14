# DecisionScore

Reference implementation of **DecisionScore: Exploring Decision Models for Summarization Evaluation**.

DecisionScore scores how well a summary is supported by its source, or how much of the source it covers. The output is P(Yes) for one question — one forward pass, no generated text.

[**Project page**](https://haohanyuan01.github.io/DecisionScore/) · [**arXiv**](https://arxiv.org/abs/2612.15773) · [**Online Demo**](https://huggingface.co/spaces/HaohanYuan01/DecisionScore) · [**DS-FT adapter on Hugging Face**](https://huggingface.co/HaohanYuan01/DecisionScore-FT)

```
DecisionScore/
  evaluate.py
  src/decisionscore/     DS-FT and DS-ZS
  web/                   source of the project page
```

Two models:

- **DS-FT** is a 2B decision model fine-tuned with LoRA from [LiquidAI/d1-2B](https://huggingface.co/LiquidAI/d1-2B), revision `652f920e544ea37f81e4b0ce89b81d4ed0da90b1`. The LoRA adapter is published at [HaohanYuan01/DecisionScore-FT](https://huggingface.co/HaohanYuan01/DecisionScore-FT) and downloaded on first use.
- **DS-ZS** is the zero-shot decision model, either `d1-ultra` or `jev-1.13`, called through the decisions API.

## Leaderboards

**Per 1k** reports the estimated OpenRouter API cost or the wall-clock time on a single H200 NVL for scoring 1,000 summaries.

### Faithfulness

Ranked by **Overall**. FRANK, FactCC, and TofuEval are held-out benchmarks reported as AUROC. **Transfer** averages five held-out metrics. **Overall** averages ten metrics across seven benchmarks.

| Rank | Evaluator | Base model | FRANK | FactCC | TofuEval | Transfer ↑ | Overall ↑ | Per 1k | Links |
| :--: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--: |
| 1 | **DecisionScore-ZS** | d1-ultra | 0.881 | **0.981** | **0.878** | **0.880** | **0.888** | \$0.027 | [Paper](https://arxiv.org/abs/2612.15773) · [Code](https://github.com/HaohanYuan01/DecisionScore) |
| 2 | **DecisionScore-ZS** | JEV 1.13 | 0.870 | 0.970 | 0.872 | 0.874 | 0.871 | \$0.037 | [Paper](https://arxiv.org/abs/2612.15773) · [Code](https://github.com/HaohanYuan01/DecisionScore) |
| 3 | **DecisionScore-FT** | d1-2B (1.9B) | 0.874 | 0.953 | 0.808 | 0.853 | 0.850 | 16.6 s | [Paper](https://arxiv.org/abs/2612.15773) · [Code](https://github.com/HaohanYuan01/DecisionScore) |
| 4 | G-Eval | GPT-5.6-terra | 0.779 | 0.926 | 0.811 | 0.819 | 0.815 | \$1.93 | [Paper](https://aclanthology.org/2023.emnlp-main.153/ "paper") · [Code](https://github.com/nlpyang/geval "code") |
| 5 | FineSurE | GPT-5.6-terra | 0.805 | 0.927 | 0.774 | 0.806 | 0.795 | \$4.50 | [Paper](https://aclanthology.org/2024.acl-long.51/ "paper") · [Code](https://github.com/DISL-Lab/FineSurE-ACL24 "code") |
| 6 | MiniCheck | Flan-T5-Large | 0.791 | 0.846 | 0.831 | 0.795 | 0.777 | 37.3 s | [Paper](https://aclanthology.org/2024.emnlp-main.499/ "paper") · [Code](https://github.com/Liyan06/MiniCheck "code") |
| 7 | AlignScore | RoBERTa-base | 0.810 | 0.887 | 0.789 | 0.793 | 0.747 | 20.4 s | [Paper](https://aclanthology.org/2023.acl-long.634/ "paper") · [Code](https://github.com/yuh-zha/AlignScore "code") |
| 8 | SummaC-Conv | ALBERT-xlarge | 0.826 | 0.923 | 0.596 | 0.743 | 0.721 | 31.5 s | [Paper](https://aclanthology.org/2022.tacl-1.10/ "paper") · [Code](https://github.com/tingofurro/summac "code") |
| 9 | UniEval | T5-v1.1-Large | 0.780 | 0.805 | 0.515 | 0.684 | 0.712 | 42.1 s | [Paper](https://aclanthology.org/2022.emnlp-main.131/ "paper") · [Code](https://github.com/maszhongming/UniEval "code") |
| 10 | QuestEval | QA pipeline | 0.761 | 0.767 | 0.628 | 0.688 | 0.672 | 509 s | [Paper](https://aclanthology.org/2021.emnlp-main.529/ "paper") · [Code](https://github.com/ThomasScialom/QuestEval "code") |

[Full faithfulness results and confidence intervals](https://haohanyuan01.github.io/DecisionScore/#leaderboard-1--faithfulness)

### Coverage

Pairwise accuracy (PairAcc) on REALSumm and SummHay, ranked by REALSumm.

| Rank | Evaluator | Base model | REALSumm ↑ | SummHay ↑ | Per 1k | Links |
| :--: | :--- | :--- | :---: | :---: | :---: | :--: |
| 1 | **DecisionScore-FT** | d1-2B (1.9B) | **0.632** | 0.828 | 28.7 s | [Paper](https://arxiv.org/abs/2612.15773) · [Code](https://github.com/HaohanYuan01/DecisionScore) |
| 2 | **DecisionScore-ZS** | d1-ultra | 0.624 | 0.851 | \$0.31 | [Paper](https://arxiv.org/abs/2612.15773) · [Code](https://github.com/HaohanYuan01/DecisionScore) |
| 3 | FineSurE | GPT-5.6-terra | 0.612 | 0.710 | \$9.37 | [Paper](https://aclanthology.org/2024.acl-long.51/ "paper") · [Code](https://github.com/DISL-Lab/FineSurE-ACL24 "code") |
| 4 | **DecisionScore-ZS** | JEV 1.13 | 0.605 | **0.868** | \$0.64 | [Paper](https://arxiv.org/abs/2612.15773) · [Code](https://github.com/HaohanYuan01/DecisionScore) |
| 5 | AlignScore | RoBERTa-base | 0.569 | 0.738 | 49.7 s | [Paper](https://aclanthology.org/2023.acl-long.634/ "paper") · [Code](https://github.com/yuh-zha/AlignScore "code") |
| 6 | G-Eval | GPT-5.6-terra | 0.555 | 0.840 | \$3.11 | [Paper](https://aclanthology.org/2023.emnlp-main.153/ "paper") · [Code](https://github.com/nlpyang/geval "code") |
| 7 | QuestEval | QA pipeline | 0.548 | 0.774 | 1,479 s | [Paper](https://aclanthology.org/2021.emnlp-main.529/ "paper") · [Code](https://github.com/ThomasScialom/QuestEval "code") |
| 8 | SummaC-Conv | ALBERT-xlarge | 0.534 | 0.699 | 88.2 s | [Paper](https://aclanthology.org/2022.tacl-1.10/ "paper") · [Code](https://github.com/tingofurro/summac "code") |
| 9 | MiniCheck | Flan-T5-Large | 0.467 | 0.779 | 68.8 s | [Paper](https://aclanthology.org/2024.emnlp-main.499/ "paper") · [Code](https://github.com/Liyan06/MiniCheck "code") |
| 10 | UniEval | T5-v1.1-Large | — | 0.664 | 8.3 s \* | [Paper](https://aclanthology.org/2022.emnlp-main.131/ "paper") · [Code](https://github.com/maszhongming/UniEval "code") |

\* UniEval requires a reference summary for relevance scoring. Its REALSumm result is unavailable, and its timing uses a different setup from the reference-free evaluators.

[Full coverage results, including Spearman correlations](https://haohanyuan01.github.io/DecisionScore/#leaderboard-2--coverage)

## Installation

The reported numbers were produced with PyTorch 2.14.1 and torchvision 0.29.1, both CUDA 13.0 builds, together with Transformers 5.19.0, PEFT 0.21.2 and Accelerate 1.15.0. Those PyTorch wheels are not on PyPI, so install them from PyTorch's cu130 index first:

```bash
pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu130
pip install -e .
```

`requirements.txt` pins the full set if you want to reproduce the environment exactly; it carries the extra index URL, so `pip install -r requirements.txt` works on its own.

torchvision and pillow are required even though nothing here scores images: d1-2B is a vision-language model, and its remote modeling code imports them when the model loads.

The base model and the adapter are both downloaded from Hugging Face the first time DS-FT runs; neither is stored in this repository. To use a local adapter instead, put it in `checkpoints/ds-ft/` — a directory found there takes precedence over the Hub — or pass `adapter=` explicitly.

## DS-FT

```python
from decisionscore import DecisionScore

scorer = DecisionScore.finetuned(device="cuda")
scores = scorer.score(
    sources=["The source document."],
    summaries=["A summary of that document."],
)
```

`scores[0]` is P(Yes). The loader checks that the adapter's `val_metrics.json` is step 800 before attaching it.

**P(Yes) depends on which other rows share its batch.** DS-FT uses batches of 4, the size used for the reported scores. Pass `chunk` to `finetuned` only when you intend to change that, and be aware that scores produced at a different batch size are not directly comparable with the numbers in the paper.

## DS-ZS

Set `OPENROUTER_API_KEY`, then:

```python
scorer = DecisionScore.zeroshot("d1-ultra")
scores = scorer.score(sources=["..."], summaries=["..."])
```

`jev-1.13` is the other zero-shot model. Each row is a separate request. The response used here is the `noul` probability.

## Coverage

Faithfulness is the default question. Coverage takes a task instruction for every row:

```python
scores = scorer.score_coverage(sources, summaries, instructions=["Summarize the main points."])
```

The question strings live in `src/decisionscore/questions.py`.

A sentence uses the same call with `SENTENCE`, and the `summary` argument is that sentence. For a key fact, put the summary in `sources`, the fact in `summaries`, and pass `PRESENT` together with `FACT_TASK`:

```python
from decisionscore.questions import FACT_TASK, PRESENT, SENTENCE

scorer.score(sources, sentences, SENTENCE)
scorer.score(summaries, facts, PRESENT, [FACT_TASK] * len(facts))
```

## Evaluation

`data.jsonl` has one row per summary:

```json
{"source": "...", "summary": "...", "label": 1.0, "group": "article-1"}
```

`group` is the document id. PairAcc and Spearman are averaged over documents. AUROC treats a label of exactly 1 as the positive class. MAE uses the raw label.

```bash
python evaluate.py --jsonl data.jsonl --model ft --task faith
python evaluate.py --jsonl data.jsonl --model zs --zs-name d1-ultra --task faith
python evaluate.py --jsonl data.jsonl --model ft --task coverage --out scored.jsonl
python evaluate.py --jsonl data.jsonl --model ft --task sentence
python evaluate.py --jsonl data.jsonl --model ft --task present
```

`--task` is `faith`, `coverage`, `sentence`, or `present`. For `sentence`, `summary` is that sentence. Coverage rows need `instruction`. For `present`, `source` is the summary, `summary` is the key fact, and a missing `instruction` uses `FACT_TASK`.

When a summary is judged one sentence at a time, average those sentence scores and drop the summary if any sentence has no score. PairAcc then uses one row per summary.

PairAcc ignores pairs whose gold labels are equal, and skips a document that has no such pair. A tie in the predicted scores counts as 0.5. Spearman correlates midranks, so tied values share one rank. A document with fewer than two rows, or with no variation in the labels or the scores, is left out of the average.

## Checkpoint

The adapter is rank 16, alpha 32, selected at step 800. The vision tower and multimodal projector are not part of it.

SHA-256 of `adapter_model.safetensors`:

`066b92f2f72aedd519a2f8069ae60ae876a9360812fca55fabb581ece34f11cf`

DS-ZS has no local weights; `d1-ultra` and `jev-1.13` are called from the same package.

## Licensing

**The code in this repository is MIT licensed** — see [`LICENSE`](LICENSE).

**The DS-FT adapter is not.** It is a derivative work of `LiquidAI/d1-2B` and carries the **LFM Open License v1.0**, whose terms include a Commercial Use limitation for legal entities with annual revenue of USD 10,000,000 or more. That limitation passes to anyone who uses the adapter. Research and non-commercial use is unrestricted. The full text ships with the adapter on [Hugging Face](https://huggingface.co/HaohanYuan01/DecisionScore-FT).

## Citation

```bibtex
@misc{yuan2026decisionscore,
  title         = {DecisionScore: Exploring Decision Models for Summarization Evaluation},
  author        = {Yuan, Haohan and Niu, Xi and Tan, Zhen and Xu, Depeng and Zhang, Haopeng},
  year          = {2026},
  eprint        = {2612.15773},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL}
}
```
