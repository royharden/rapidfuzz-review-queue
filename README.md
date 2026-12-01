# RapidFuzz reconciliation review queue

Generate suggested name pairs for human review from two synthetic record
collections. The queue ranks candidates by raw similarity score (highest first),
then by left and right IDs. The default minimum score is 90. Every result
carries the status `candidate_for_human_review`.

```python
from review_queue import Candidate, Record, review_queue

left = [Record("L1", " ALPHA "), Record("L2", "beta")]
right = [Record("R1", "alpha"), Record("R2", "gamma")]
assert review_queue(left, right) == [Candidate("L1", "R1", 100.0)]
```

Pass up to 100 records per side. Each ID must contain 1–32 ASCII letters,
digits, underscores or hyphens and be unique within its collection. Names
must be printable ASCII and contain 1–80 characters after trimming spaces.
The scorer trims and lowercases names. A supplied threshold must be a finite
real number from 0 to 100. Invalid input raises `QueueError` before scoring.

## Installation and checks

Use Python 3.11 or newer and run these commands in a virtual environment.

```sh
python -m pip install --only-binary=:all: -r requirements.txt
python -m unittest -v
python mutation_check.py
python review_queue.py
```

The tests cover validation, normalization, score boundaries and deterministic
ordering. The mutation check verifies that the tests catch a loss of
normalization. The demo prints the single candidate from the example.

## Upstream dependency

The study uses the public `rapidfuzz.fuzz.ratio` API from RapidFuzz 3.14.6.
The reference source is [RapidFuzz at v3.14.6-1](https://github.com/rapidfuzz/RapidFuzz/tree/377d0c0ace35bbb4683180ebf110414dfff11abb).
Verification compared the official Windows CPython 3.11 wheel's overlapping
Python files and scores against that source. The wheel's compiled backend
comes from the official release artifact. See [LICENSE-RAPIDFUZZ](LICENSE-RAPIDFUZZ)
for the upstream MIT notice.
