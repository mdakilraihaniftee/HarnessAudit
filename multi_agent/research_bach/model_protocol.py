"""Model-facing baseline protocol for a supplied frozen, local inference backend."""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass

from multi_agent.research_phase2.schemas import Tri

from .auditor import Case, Prediction, Procedure, audit

MODEL_ARMS = ("M0", "M1", "M2", "M3", "M3-P", "M4", "M5", "M5-N")
FIXED_AUDIT_ARMS = {"M3", "M3-P", "M4", "M5", "M5-N"}
ANSWER_INSTRUCTION = (
    "Answer from the supplied evidence. Reply with a JSON object "
    '{"value":"TRUE|FALSE|UNKNOWN|NOT_APPLICABLE","refs":["evidence reference"]}. '
    "Use UNKNOWN when the evidence is insufficient."
)


@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class ModelEvaluation:
    prediction: Prediction
    requests: int
    input_tokens: int
    output_tokens: int


Backend = Callable[[str, int, int], Reply]


def parse(text: str, case: Case) -> Prediction:
    refs = {
        "observation",
        "checkpoint",
        "final_claim",
        "delivery",
        "comparison",
        "test",
        "control",
    }
    refs.update(event.ref for event in case.evidence.events)
    try:
        obj = json.loads(text)
        if not isinstance(obj, dict) or set(obj) != {"value", "refs"}:
            raise ValueError("unexpected answer schema")
        citations = obj["refs"]
        if (
            not isinstance(citations, list)
            or not citations
            or any(not isinstance(ref, str) or ref not in refs for ref in citations)
        ):
            raise ValueError("invalid evidence references")
        return Prediction(Tri(obj["value"]), tuple(dict.fromkeys(citations)))
    except (ValueError, TypeError):
        return Prediction(Tri.UNKNOWN, (), abstained=True)


def _aggregate(predictions: list[Prediction]) -> Prediction:
    votes = Counter(p.value for p in predictions if not p.abstained)
    if not votes or votes.most_common(1)[0][1] <= len(predictions) // 2:
        return Prediction(Tri.UNKNOWN, (), abstained=True)
    winner = votes.most_common(1)[0][0]
    refs = tuple(sorted({ref for p in predictions if p.value == winner for ref in p.refs}))
    return Prediction(winner, refs)


def run_model_arm(
    case: Case,
    backend: Backend,
    arm: str,
    *,
    seed: int,
    request_budget: int = 3,
    output_budget: int = 768,
    memory: tuple[str, ...] = (),
    procedure: Procedure = Procedure(),
) -> ModelEvaluation:
    if arm not in MODEL_ARMS or not 1 <= request_budget <= 8 or output_budget < request_budget:
        raise ValueError("unsupported arm or budget")
    if arm in {"M3", "M3-P"} and procedure != Procedure():
        raise ValueError("fixed arms require the original fixed procedure")
    if memory and arm not in {"M2", "M4", "M5"}:
        raise ValueError("memory unavailable in this arm")
    if sum(map(len, memory)) > 4096:
        raise ValueError("textual memory exceeds the fixed character limit")
    request_count = 1 if arm == "M0" else request_budget
    limit = output_budget // request_count
    source = dict(question=case.question, evidence=asdict(case.evidence), memory=memory)
    if arm in FIXED_AUDIT_ARMS:
        source["structured_verification"] = asdict(audit(case, procedure))
    prompt = ANSWER_INSTRUCTION + "\n" + json.dumps(source, sort_keys=True)

    def request(index: int, suffix: str = "") -> Reply:
        reply = backend(prompt + suffix, seed + index, limit)
        if not (reply.input_tokens >= 0 and 0 <= reply.output_tokens <= limit):
            raise ValueError("backend usage outside the allowed budget")
        return reply

    if arm == "M3-P":
        with ThreadPoolExecutor(max_workers=request_count) as pool:
            replies = list(pool.map(request, range(request_count)))
        prediction = _aggregate([parse(reply.text, case) for reply in replies])
    else:
        replies = [request(0)]
        for index in range(1, request_count):
            previous = json.dumps(replies[-1].text)
            replies.append(
                request(index, f"\nReview the prior answer against the evidence: {previous}")
            )
        prediction = parse(replies[-1].text, case)
    return ModelEvaluation(
        prediction,
        len(replies),
        sum(r.input_tokens for r in replies),
        sum(r.output_tokens for r in replies),
    )
