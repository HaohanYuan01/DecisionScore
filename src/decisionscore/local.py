"""Local d1-2B, with or without the DS-FT adapter."""

from __future__ import annotations

import importlib
import json
from pathlib import Path

import torch

BASE = "LiquidAI/d1-2B"
REVISION = "652f920e544ea37f81e4b0ce89b81d4ed0da90b1"
ADAPTER_REPO = "HaohanYuan01/DecisionScore-FT"


class _Auto:
    """Marker: resolve the adapter at load time rather than at import time."""

    def __repr__(self) -> str:
        return "AUTO"


AUTO = _Auto()
DEFAULT_ADAPTER = AUTO


def default_adapter() -> Path:
    """A checkout next to src/ wins; otherwise fetch the adapter from the Hub.

    Resolved lazily, so importing the package neither touches the network nor
    fails when the adapter is absent. Pass adapter=None to load the base model
    with no adapter at all.
    """
    for parent in Path(__file__).resolve().parents:
        candidate = parent / "checkpoints" / "ds-ft"
        if (candidate / "adapter_config.json").is_file():
            return candidate
    from huggingface_hub import snapshot_download

    return Path(snapshot_download(ADAPTER_REPO))


STEP = 800


def load(device: str = "cuda", adapter: Path | None | _Auto = DEFAULT_ADAPTER):
    from transformers import AutoModel, AutoTokenizer

    if isinstance(adapter, _Auto):
        adapter = default_adapter()

    tokenizer = AutoTokenizer.from_pretrained(BASE, revision=REVISION, trust_remote_code=True)
    model = AutoModel.from_pretrained(BASE, revision=REVISION, trust_remote_code=True, dtype=torch.bfloat16)
    # Leave projections unfused until the adapter, if any, is attached.
    model.fuse_projections = lambda: None
    model.config.use_cache = False
    package = type(model).__module__.rsplit(".", 1)[0]
    runner = importlib.import_module(package + ".runner")
    calibration = importlib.import_module(package + ".calibration")
    calib_path = model.d1_file("calibration.json", required=False)
    loaded = calibration.Calibration.load(calib_path) if calib_path else None
    # Build on the host and move once the adapter is attached. SystemOne places
    # the model on its device in __init__, and PEFT then loads the adapter onto
    # whatever device the model already sits on — a direct safetensors load that
    # fails wherever CUDA is not really there yet, such as outside a ZeroGPU
    # @spaces.GPU function. Attaching first and moving afterwards also keeps the
    # base and adapter weights off the accelerator until both are ready.
    engine = runner.SystemOne(model=model, tokenizer=tokenizer, calibration=loaded, device="cpu")
    if adapter is not None:
        metrics = json.loads((adapter / "val_metrics.json").read_text(encoding="utf-8"))
        if metrics.get("step") != STEP:
            raise RuntimeError(f"adapter step is {metrics.get('step')}, expected {STEP}")
        from peft import PeftModel

        # torch_device is explicit because PEFT does not look at where the model
        # already is: load_adapter falls back to infer_device(), which answers
        # "cuda" whenever torch.cuda.is_available() does. That is true under
        # ZeroGPU's CUDA emulation outside a @spaces.GPU function, where the
        # direct safetensors load it then attempts has no real GPU to land on.
        engine.model = PeftModel.from_pretrained(model, str(adapter), torch_device="cpu")
        engine.model.eval()
        engine.model.config.use_cache = False
        for param in engine.model.parameters():
            param.requires_grad_(False)
    engine.device = torch.device(device)
    engine.model.to(engine.device)
    return engine


def score(engine, states: list[dict], question: str, chunk: int = 4) -> list[float]:
    # P(Yes) changes when the other rows in the batch change. The reported scores use 4.
    asked = engine.ask({"type": "noul", "instructions": question})
    scores = []
    for start in range(0, len(states), chunk):
        batch = states[start : start + chunk]
        with torch.inference_mode():
            done = engine.run([(state, [asked], ()) for state in batch])
        scores.extend(float(probs[0][0]) for probs, _read in done)
    return scores
