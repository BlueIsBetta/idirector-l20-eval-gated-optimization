"""Deterministic retrieval evaluation with disjoint splits.

Optimization may read train/dev only. Held-out queries are scored
once, before/after, and are never part of candidate selection.
"""
import re

DOCS = [
    {"id": "doc-pump", "title": "pump repair",
     "text": "pump seal leaks pressure repair valve gasket"},
    {"id": "doc-battery", "title": "battery care",
     "text": "battery charge voltage terminal corrosion cleaning"},
    {"id": "doc-garden", "title": "garden watering",
     "text": "garden soil moisture watering seedlings shade"},
    {"id": "doc-bike", "title": "bicycle brakes",
     "text": "bicycle brake pads cable adjustment wheel"},
    {"id": "doc-roof", "title": "roof shingles",
     "text": "roof shingle nail flashing leak repair"},
    {"id": "doc-bees", "title": "bee hive",
     "text": "bee hive honey frames smoke inspection"},
]

SYNONYMS = {
    "fix": "repair", "leaking": "leaks", "power": "battery",
    "plants": "garden", "dry": "moisture", "cycle": "bicycle",
    "stopping": "brake", "tiles": "shingle", "insects": "bee",
    "sweet": "honey", "pressure": "pressure", "water": "watering",
}

# Short original queries; splits share vocabulary, never query text.
TRAIN = [
    {"id": "train-1", "query": "fix leaking pump", "relevant": "doc-pump"},
    {"id": "train-2", "query": "power charge care", "relevant": "doc-battery"},
    {"id": "train-3", "query": "plants dry soil", "relevant": "doc-garden"},
    {"id": "train-4", "query": "cycle stopping pads", "relevant": "doc-bike"},
]
DEV = [
    {"id": "dev-1", "query": "pump pressure seal", "relevant": "doc-pump"},
    {"id": "dev-2", "query": "battery terminal voltage", "relevant": "doc-battery"},
    {"id": "dev-3", "query": "garden seedlings shade", "relevant": "doc-garden"},
    {"id": "dev-4", "query": "bicycle cable wheel", "relevant": "doc-bike"},
    {"id": "dev-5", "query": "fix leaking tiles", "relevant": "doc-roof"},
    {"id": "dev-6", "query": "insects sweet frames", "relevant": "doc-bees"},
]
HELD_OUT = [
    {"id": "held-1", "query": "leaking valve gasket", "relevant": "doc-pump"},
    {"id": "held-2", "query": "corrosion cleaning terminal", "relevant": "doc-battery"},
    {"id": "held-3", "query": "water plants seedlings", "relevant": "doc-garden"},
    {"id": "held-4", "query": "stopping cable adjustment", "relevant": "doc-bike"},
    {"id": "held-5", "query": "tiles flashing nail", "relevant": "doc-roof"},
    {"id": "held-6", "query": "insects smoke inspection", "relevant": "doc-bees"},
]
SPLITS = {"train": TRAIN, "dev": DEV, "held_out": HELD_OUT}


def tokens(text):
    return re.findall(r"[a-z]+", text.lower())


def retrieve(query, config):
    terms = tokens(query)
    if config.get("use_synonyms"):
        terms = [SYNONYMS.get(t, t) for t in terms]
    scored = []
    for doc in DOCS:
        body = set(tokens(doc["text"]))
        title = set(tokens(doc["title"]))
        hits = sum(1 for t in terms if t in body)
        title_hits = sum(1 for t in terms if t in title)
        score = (hits + config.get("title_weight", 0.0) * title_hits) / max(len(terms), 1)
        if score >= config.get("min_score", 0.0) and score > 0:
            scored.append((score, doc["id"]))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [doc_id for _, doc_id in scored[:config.get("top_k", 1)]]


def evaluate(config, split):
    """Recall of the relevant doc within top_k for one split."""
    rows = SPLITS[split]
    hits = sum(1 for row in rows if row["relevant"] in retrieve(row["query"], config))
    return {"split": split, "n": len(rows), "hits": hits,
            "recall": hits / len(rows) if rows else 0.0}


def _ngrams(text, n=4):
    words = tokens(text)
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def contamination_check():
    """Exact overlap and shared 4-grams between optimization and held-out."""
    opt = TRAIN + DEV
    exact = {r["query"] for r in opt} & {r["query"] for r in HELD_OUT}
    opt_grams = set().union(*(_ngrams(r["query"]) for r in opt)) if opt else set()
    held_grams = set().union(*(_ngrams(r["query"]) for r in HELD_OUT)) if HELD_OUT else set()
    shared = opt_grams & held_grams
    ids_overlap = {r["id"] for r in opt} & {r["id"] for r in HELD_OUT}
    return {"clean": not exact and not shared and not ids_overlap,
            "exact_overlap": sorted(exact), "shared_4grams": sorted(shared),
            "id_overlap": sorted(ids_overlap)}
