"""One interface for DS-FT and DS-ZS."""

from __future__ import annotations

from pathlib import Path

from decisionscore.api import MODELS, api_key_from_env, call
from decisionscore.questions import COVERAGE, FAITH, SUMMARIZE


class DecisionScore:
    def __init__(self, kind: str, model: str | None = None, device: str = "cuda", adapter: Path | None = None, chunk: int = 4):
        self.kind = kind
        self.model = model
        self.chunk = chunk
        self._engine = None
        self._key = None
        if kind == "ft":
            from decisionscore.local import DEFAULT_ADAPTER, load

            self._engine = load(device=device, adapter=adapter or DEFAULT_ADAPTER)
        elif kind == "zs":
            if model not in MODELS:
                raise ValueError(f"DS-ZS model must be one of {sorted(MODELS)}")
            self._key = api_key_from_env()
        else:
            raise ValueError("kind must be 'ft' or 'zs'")

    @classmethod
    def finetuned(cls, device: str = "cuda", adapter: str | Path | None = None, chunk: int = 4) -> "DecisionScore":
        path = None if adapter is None else Path(adapter)
        return cls("ft", device=device, adapter=path, chunk=chunk)

    @classmethod
    def zeroshot(cls, model: str = "d1-ultra") -> "DecisionScore":
        return cls("zs", model=model)

    def score(self, sources: list[str], summaries: list[str], question: str = FAITH, instructions: list[str] | None = None) -> list[float]:
        if len(sources) != len(summaries):
            raise ValueError("sources and summaries must have the same length")
        if instructions is None:
            states = [{"source": source, "summary": summary} for source, summary in zip(sources, summaries)]
        else:
            if len(instructions) != len(sources):
                raise ValueError("instructions must match sources")
            states = [
                {"summarization_instruction": instruction, "source": source, "summary": summary}
                for instruction, source, summary in zip(instructions, sources, summaries)
            ]
        if self.kind == "ft":
            from decisionscore.local import score

            return score(self._engine, states, question, self.chunk)
        return [call(self.model, state, question, self._key) for state in states]

    def score_coverage(self, sources: list[str], summaries: list[str], instructions: list[str] | None = None) -> list[float]:
        tasks = instructions if instructions is not None else [SUMMARIZE] * len(sources)
        return self.score(sources, summaries, COVERAGE, tasks)
