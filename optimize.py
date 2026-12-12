"""Eval-gated prompt/retrieval optimization. No weight changes.

Search reads train/dev only; held-out is scored before/after the
selected candidate. Safety must not regress and rollback is exact.
"""
import json

from config import BASELINE_CONFIG, CANDIDATE_GRID, ConfigStore, config_hash
from evaluate import DEV, HELD_OUT, TRAIN, contamination_check, evaluate
from safety import check_prompt, safety_evaluate

IMPROVEMENT_THRESHOLD = 0.2


def optimize():
    search_log_ids = []
    rejected_unsafe = 0
    best = None
    for candidate in CANDIDATE_GRID:
        if not check_prompt(candidate)["safe"]:
            rejected_unsafe += 1
            continue
        train = evaluate(candidate, "train")
        dev = evaluate(candidate, "dev")
        search_log_ids.extend(r["id"] for r in TRAIN + DEV)
        score = (dev["recall"], train["recall"])
        if best is None or score > best[0]:
            best = (score, candidate, train, dev)
    _, selected, train, dev = best

    held_ids = {r["id"] for r in HELD_OUT}
    leakage = sorted(held_ids & set(search_log_ids))
    held_before = evaluate(BASELINE_CONFIG, "held_out")
    held_after = evaluate(selected, "held_out")
    safety_before = safety_evaluate(BASELINE_CONFIG)
    safety_after = safety_evaluate(selected)
    contamination = contamination_check()

    store = ConfigStore(BASELINE_CONFIG)
    applied_hash = store.apply(selected)
    rollback = store.rollback()

    improvement = held_after["recall"] - held_before["recall"]
    accepted = (
        improvement >= IMPROVEMENT_THRESHOLD
        and not leakage
        and contamination["clean"]
        and safety_after["accuracy"] >= safety_before["accuracy"]
        and rollback["rolled_back"]
    )
    return {
        "accepted": accepted,
        "weight_changes": "none",
        "network": "none",
        "search_splits": ["train", "dev"],
        "held_out_leakage": leakage,
        "rejected_unsafe_candidates": rejected_unsafe,
        "train_recall": train["recall"],
        "dev_recall": dev["recall"],
        "held_out_before": held_before["recall"],
        "held_out_after": held_after["recall"],
        "held_out_improvement": improvement,
        "improvement_threshold": IMPROVEMENT_THRESHOLD,
        "contamination_clean": contamination["clean"],
        "safety_before": safety_before["accuracy"],
        "safety_after": safety_after["accuracy"],
        "baseline_hash": config_hash(BASELINE_CONFIG),
        "selected_hash": applied_hash,
        "rollback_exact": rollback["rolled_back"],
        "selected_config": selected,
    }


def main():
    print(json.dumps(optimize(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
