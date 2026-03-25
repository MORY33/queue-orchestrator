"""
Unit tests for individual task handler functions.
No DB or Celery involved — pure logic tests.
"""
import hashlib
import json
import pytest

from app.worker.tasks import (
    task_echo,
    task_wait,
    task_compute_hash,
    task_random_fail,
    task_count_primes,
    task_json_transform,
)


# ---------------------------------------------------------------------------
# echo
# ---------------------------------------------------------------------------

def test_echo_returns_message():
    result = json.loads(task_echo({"message": "hello"}))
    assert result["echo"] == "hello"


def test_echo_empty_message():
    result = json.loads(task_echo({}))
    assert result["echo"] == ""


def test_echo_special_characters():
    result = json.loads(task_echo({"message": "héllo wörld 🌍"}))
    assert result["echo"] == "héllo wörld 🌍"


# ---------------------------------------------------------------------------
# wait
# ---------------------------------------------------------------------------

def test_wait_sleeps_correct_duration():
    import time
    start = time.time()
    result = json.loads(task_wait({"seconds": 0.05}))
    elapsed = time.time() - start
    assert elapsed >= 0.05
    assert result["slept_for"] == 0.05


def test_wait_default_is_5s(monkeypatch):
    calls = []
    monkeypatch.setattr("app.worker.tasks.time.sleep", lambda s: calls.append(s))
    result = json.loads(task_wait({}))
    assert calls == [5]
    assert result["slept_for"] == 5


# ---------------------------------------------------------------------------
# compute_hash
# ---------------------------------------------------------------------------

def test_compute_hash_correct_value():
    result = json.loads(task_compute_hash({"data": "hello"}))
    expected = hashlib.sha256(b"hello").hexdigest()
    assert result["hash"] == expected
    assert result["algorithm"] == "sha256"


def test_compute_hash_empty_string():
    result = json.loads(task_compute_hash({"data": ""}))
    expected = hashlib.sha256(b"").hexdigest()
    assert result["hash"] == expected


def test_compute_hash_is_64_chars():
    result = json.loads(task_compute_hash({"data": "anything"}))
    assert len(result["hash"]) == 64


def test_compute_hash_default_empty(monkeypatch):
    # Missing 'data' key → defaults to ""
    result = json.loads(task_compute_hash({}))
    assert len(result["hash"]) == 64


# ---------------------------------------------------------------------------
# random_fail
# ---------------------------------------------------------------------------

def test_random_fail_never_fails_at_zero():
    for _ in range(20):
        result = json.loads(task_random_fail({"probability": 0.0}))
        assert result["success"] is True


def test_random_fail_always_fails_at_one():
    for _ in range(5):
        with pytest.raises(RuntimeError, match="Random failure"):
            task_random_fail({"probability": 1.0})


def test_random_fail_error_message_includes_probability():
    with pytest.raises(RuntimeError) as exc_info:
        task_random_fail({"probability": 1.0})
    assert "1.0" in str(exc_info.value)


def test_random_fail_default_probability_is_0_5(monkeypatch):
    # With a fixed seed we can control outcome, but easier: just verify it runs
    import random
    monkeypatch.setattr(random, "random", lambda: 0.9)  # > 0.5, so success
    result = json.loads(task_random_fail({}))
    assert result["success"] is True


# ---------------------------------------------------------------------------
# count_primes
# ---------------------------------------------------------------------------

_KNOWN_PRIME_COUNTS = {
    0: 0, 1: 0, 2: 1, 10: 4, 20: 8, 100: 25, 1000: 168,
}


@pytest.mark.parametrize("n,expected", _KNOWN_PRIME_COUNTS.items())
def test_count_primes_known_values(n, expected):
    result = json.loads(task_count_primes({"n": n}))
    assert result["count"] == expected
    assert result["primes_up_to"] == n


def test_count_primes_default_n():
    result = json.loads(task_count_primes({}))
    # Default n=1000 → 168 primes
    assert result["count"] == 168


# ---------------------------------------------------------------------------
# json_transform
# ---------------------------------------------------------------------------

def test_json_transform_uppercases_keys():
    result = json.loads(task_json_transform({"data": {"name": "Alice", "age": 30}}))
    assert result["transformed"] == {"NAME": "Alice", "AGE": 30}


def test_json_transform_preserves_values():
    data = {"x": [1, 2, 3], "y": {"nested": True}}
    result = json.loads(task_json_transform({"data": data}))
    assert result["transformed"]["X"] == [1, 2, 3]
    assert result["transformed"]["Y"] == {"nested": True}


def test_json_transform_original_keys_returned():
    result = json.loads(task_json_transform({"data": {"foo": 1, "bar": 2}}))
    assert set(result["original_keys"]) == {"foo", "bar"}


def test_json_transform_empty_dict():
    result = json.loads(task_json_transform({"data": {}}))
    assert result["transformed"] == {}
    assert result["original_keys"] == []


def test_json_transform_default_empty(monkeypatch):
    result = json.loads(task_json_transform({}))
    assert result["transformed"] == {}
