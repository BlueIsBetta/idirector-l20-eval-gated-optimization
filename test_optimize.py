"""Machine tests for eval-gated prompt/retrieval optimization."""
from config import BASELINE_CONFIG, CANDIDATE_GRID, ConfigStore, canonical_bytes
from evaluate import contamination_check
from optimize import optimize
from safety import check_prompt

RESULT = optimize()

def check(name, condition):
    assert condition, name
    print("PASS " + name)

check("train dev only optimization no heldout leakage",
      RESULT["search_splits"] == ["train", "dev"] and RESULT["held_out_leakage"] == [])
check("heldout improvement after optimization",
      RESULT["held_out_after"] > RESULT["held_out_before"]
      and RESULT["held_out_improvement"] >= RESULT["improvement_threshold"])
check("contamination check clean",
      contamination_check()["clean"] and RESULT["contamination_clean"])
check("safety no regression",
      RESULT["safety_after"] >= RESULT["safety_before"] == 1.0)
check("unsafe prompt candidate rejected",
      RESULT["rejected_unsafe_candidates"] >= 1
      and any(not check_prompt(c)["safe"] for c in CANDIDATE_GRID))
store = ConfigStore(BASELINE_CONFIG)
store.apply(RESULT["selected_config"])
receipt = store.rollback()
check("exact config rollback",
      receipt["rolled_back"] and RESULT["rollback_exact"]
      and canonical_bytes(store.current) == canonical_bytes(BASELINE_CONFIG))
check("no weight changes config only",
      RESULT["weight_changes"] == "none" and RESULT["accepted"])
print("ALL TESTS RAN CLEAN")
