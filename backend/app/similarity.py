"""Hybrid similarity over the evidence shared by a pair of catalog entries."""
from collections import defaultdict


PYRAMID_WEIGHTS = {"top": .20, "heart": .30, "base": .50}
FEATURE_WEIGHTS = {"notes": .50, "accords": .30, "family": .15, "concentration": .05}


def jaccard(left, right):
    if left and right:
        return len(left & right) / len(left | right)
    return None


def load_notes(con):
    levels = defaultdict(lambda: defaultdict(set))
    all_notes = defaultdict(set)
    for perfume_id, note_id, level in con.execute("SELECT perfume_id,note_id,pyramid FROM perfume_notes"):
        levels[perfume_id][level].add(note_id)
        all_notes[perfume_id].add(note_id)
    return levels, all_notes


def compare_pyramids(left, right, all_left, all_right):
    score = coverage = 0.0
    for level, weight in PYRAMID_WEIGHTS.items():
        similarity = jaccard(left.get(level), right.get(level))
        if similarity is not None:
            score += weight * similarity
            coverage += weight
    # A list with unidentified levels still supplies evidence about note identity.
    if coverage < 1 and (left.get("unknown") or right.get("unknown")):
        fallback = jaccard(all_left, all_right)
        if fallback is not None:
            score += (1 - coverage) * .5 * fallback
            coverage += (1 - coverage) * .5
    return (score / coverage if coverage else None), coverage


def hybrid_score(note_score, note_coverage, accords, family, concentration):
    values = {"notes": note_score, "accords": accords, "family": family, "concentration": concentration}
    weights = dict(FEATURE_WEIGHTS)
    weights["notes"] *= note_coverage
    evidence = sum(weights[key] for key, value in values.items() if value is not None)
    similarity = sum(value * weights[key] for key, value in values.items() if value is not None)
    return (similarity / evidence if evidence else 0), evidence
