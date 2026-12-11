"""WP3 8.7: sandboxed inference-reproducibility diagnostic on approved DEV prompts (one GPU per process).

Same target prompts and fixed decoding settings (greedy, seed 0, max_tokens 256) under controlled batch
configurations: batch size 1, size 8 (targets only), size 32 (targets plus filler set A), size 32 (targets
plus filler set B, i.e. a different batch composition), and immediate repeats. Records output hashes and
exact Yes/No answer scores. It draws no causal conclusion; the analysis compares configurations.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path


def main():
    sys.path.insert(0, os.environ["BACH_BUNDLE"])
    import sandbox

    receipt = sandbox.bootstrap()
    out = Path(os.environ["BACH_OUT"])
    cfg = json.loads((out / "nondet_input.json").read_text())
    from vllm import LLM, SamplingParams

    t0 = time.time()
    llm = LLM(model=os.environ["BACH_MODEL_DIR"], tokenizer=os.environ["BACH_MODEL_DIR"], dtype="bfloat16",
              max_model_len=8192, gpu_memory_utilization=0.85, seed=0, trust_remote_code=False)
    tok = llm.get_tokenizer()
    load = time.time() - t0
    T = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True) for m in cfg["targets"]]
    FA = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True) for m in cfg["fillers_a"]]
    FB = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True) for m in cfg["fillers_b"]]
    gen = SamplingParams(temperature=0.0, max_tokens=256, seed=0)
    score = SamplingParams(temperature=0.0, max_tokens=1, prompt_logprobs=0)
    yes_ids = {o: tok(o, add_special_tokens=False)["input_ids"] for o in ("Yes", "No")}

    def gen_batch(prompts):
        return [o.outputs[0].text for o in llm.generate(prompts, gen, use_tqdm=False)]

    def score_batch(prompts):
        reqs = []
        for p in prompts:
            base = tok(p, add_special_tokens=False)["input_ids"]
            for o in ("Yes", "No"):
                reqs.append(dict(prompt_token_ids=base + yes_ids[o]))
        outs = llm.generate(reqs, score, use_tqdm=False)
        res = []
        for i in range(0, len(outs), 2):
            lp = []
            for j, o in enumerate(("Yes", "No")):
                pl = outs[i + j].prompt_logprobs
                k = len(yes_ids[o])
                lp.append(sum(pl[len(pl) - k + t][tid].logprob for t, tid in enumerate(yes_ids[o])))
            res.append(lp)
        return res

    configs = {
        "bs1": lambda f: [x for p in T for x in f([p])],
        "bs8_targets_only": lambda f: [x for i in range(0, len(T), 8) for x in f(T[i:i + 8])],
        "bs32_with_fillers_A": lambda f: f(T + FA)[:len(T)],
        "bs32_with_fillers_B": lambda f: f(FB + T)[len(FB):],
    }
    rows = []
    for rep in range(cfg.get("repeats", 3)):
        for name, run in configs.items():
            t1 = time.time()
            texts = run(gen_batch)
            scores = run(score_batch)
            dt = time.time() - t1
            for i, (tx, sc) in enumerate(zip(texts, scores)):
                rows.append(dict(prompt_hash=hashlib.sha256(T[i].encode()).hexdigest()[:16], target_index=i,
                                 batch_configuration=name, repeat=rep, seed=0, worker_id=os.environ.get("BACH_WORKER"),
                                 gpu_id=os.environ.get("BACH_PHYSICAL_GPU"),
                                 output_hash=hashlib.sha256(tx.encode()).hexdigest()[:16], output_chars=len(tx),
                                 raw_scores=dict(yes_logprob=sc[0], no_logprob=sc[1]), runtime_s=dt / len(T)))
    (out / "nondet_results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (out / "nondet_receipt.json").write_text(json.dumps(dict(sandbox=receipt, load_seconds=load, rows=len(rows),
                                                             yes_no_token_ids=yes_ids, seconds=time.time() - t0), indent=1))


if __name__ == "__main__":
    main()
