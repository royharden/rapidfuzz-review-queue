"""Bounded synthetic reconciliation candidates; human review is always required."""
from dataclasses import dataclass
import math
from numbers import Real
import re

from rapidfuzz import fuzz


class QueueError(ValueError):
    """Invalid input; no partial candidate queue is returned."""


@dataclass(frozen=True)
class Record:
    id: str
    name: str


@dataclass(frozen=True)
class Candidate:
    left_id: str
    right_id: str
    score: float
    status: str = "candidate_for_human_review"


def _normalize(name):
    return name.strip().lower()


def _validate(records, side):
    if not isinstance(records, (list, tuple)) or len(records) > 100:
        raise QueueError(f"{side}: expected a list/tuple of at most 100 records")
    seen = set()
    result = []
    for record in records:
        if not isinstance(record, Record):
            raise QueueError(f"{side}: expected Record values")
        if not isinstance(record.id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", record.id):
            raise QueueError(f"{side}: invalid ASCII ID")
        if record.id in seen:
            raise QueueError(f"{side}: duplicate ID")
        seen.add(record.id)
        name = record.name
        # Reject controls before strip, including surrounding tabs/newlines and DEL.
        if not isinstance(name, str) or any(ord(c) < 32 or ord(c) > 126 for c in name):
            raise QueueError(f"{side}: expected printable ASCII name")
        if not 1 <= len(name.strip()) <= 80:
            raise QueueError(f"{side}: stripped name length must be 1..80")
        result.append((record.id, _normalize(name)))
    return result


def review_queue(left, right, threshold=90):
    """Return candidates sorted by raw score descending, then IDs ascending.

    This function never confirms an identity or merges records. Validation of both
    complete inputs finishes before scoring, even when either side is empty.
    """
    if isinstance(threshold, bool) or not isinstance(threshold, Real):
        raise QueueError("threshold must be a finite real number in 0..100")
    if not 0 <= threshold <= 100 or not math.isfinite(threshold):
        raise QueueError("threshold must be a finite real number in 0..100")
    left_names = _validate(left, "left")
    right_names = _validate(right, "right")
    candidates = []
    for left_id, left_name in left_names:
        for right_id, right_name in right_names:
            score = fuzz.ratio(left_name, right_name)
            if score >= threshold:
                candidates.append(Candidate(left_id, right_id, score))
    return sorted(candidates, key=lambda row: (-row.score, row.left_id, row.right_id))


if __name__ == "__main__":
    import json
    from dataclasses import asdict

    print(json.dumps([asdict(row) for row in review_queue(
        [Record("L1", "ALPHA"), Record("L2", "beta")],
        [Record("R1", "alpha"), Record("R2", "gamma")],
    )], indent=2))
