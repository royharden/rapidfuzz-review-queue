"""An in-memory removal of normalization must be killed by the real test suite."""
import io
import unittest
from unittest.mock import patch
import test_review_queue

with patch("review_queue._normalize", side_effect=lambda name: name):
    suite = unittest.defaultTestLoader.loadTestsFromName(
        "QueueTests.test_example_normalization_and_ties", test_review_queue)
    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
if len(result.failures) != 1 or result.errors:
    raise SystemExit("FAIL: normalization-removal mutant survived or errored")
print("PASS: normalization-removal mutant killed by assertion failure")
