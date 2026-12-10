"""PairAcc, midrank Spearman, AUROC, and MAE."""

from __future__ import annotations

import math
from collections import defaultdict


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def _ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    start = 0
    while start < len(values):
        end = start
        while end + 1 < len(values) and values[order[end + 1]] == values[order[start]]:
            end += 1
        # Tied values share the average of the ranks they occupy.
        rank = (start + end) / 2 + 1
        for index in range(start, end + 1):
            ranks[order[index]] = rank
        start = end + 1
    return ranks


def _pearson(left: list[float], right: list[float]) -> float | None:
    if len(left) < 2:
        return None
    mean_left = sum(left) / len(left)
    mean_right = sum(right) / len(right)
    num = sum((a - mean_left) * (b - mean_right) for a, b in zip(left, right))
    den_left = math.sqrt(sum((a - mean_left) ** 2 for a in left))
    den_right = math.sqrt(sum((b - mean_right) ** 2 for b in right))
    if den_left == 0 or den_right == 0:
        return None
    return num / (den_left * den_right)


def spearman(labels: list[float], scores: list[float]) -> float | None:
    if len(labels) != len(scores) or len(labels) < 2:
        return None
    return _pearson(_ranks(labels), _ranks(scores))


def spearman_macro(groups: list[tuple[list[float], list[float]]]) -> float | None:
    values = []
    for labels, scores in groups:
        value = spearman(labels, scores)
        if value is not None:
            values.append(value)
    return _mean(values)


def pair_accuracy(labels: list[float], scores: list[float]) -> float | None:
    """Gold ties are ignored. A tie in the prediction scores 0.5."""
    correct = ties = total = 0
    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            gold = labels[i] - labels[j]
            if gold == 0:
                continue
            total += 1
            pred = scores[i] - scores[j]
            if pred == 0:
                ties += 1
            elif pred * gold > 0:
                correct += 1
    if total == 0:
        return None
    return (correct + 0.5 * ties) / total


def pair_accuracy_macro(groups: list[tuple[list[float], list[float]]]) -> float | None:
    values = []
    for labels, scores in groups:
        value = pair_accuracy(labels, scores)
        if value is not None:
            values.append(value)
    return _mean(values)


def auroc(labels: list[float], scores: list[float]) -> float | None:
    positive = [score for label, score in zip(labels, scores) if label == 1]
    negative = [score for label, score in zip(labels, scores) if label == 0]
    if not positive or not negative:
        return None
    correct = ties = 0
    for left in positive:
        for right in negative:
            if left > right:
                correct += 1
            elif left == right:
                ties += 1
    return (correct + 0.5 * ties) / (len(positive) * len(negative))


def mae(labels: list[float], scores: list[float]) -> float | None:
    if not labels or len(labels) != len(scores):
        return None
    return sum(abs(label - score) for label, score in zip(labels, scores)) / len(labels)


def grouped(rows: list[dict], key: str = "group") -> list[tuple[list[float], list[float]]]:
    buckets: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        buckets[str(row[key])].append(row)
    return [([float(row["label"]) for row in group], [float(row["score"]) for row in group]) for group in buckets.values()]
