#!/usr/bin/env python3
"""Deterministic roster selection for the roundtable-debate skill.

Usage:
    python scripts/select_roster.py \
        --topic "Should we turn this repo into a product?" \
        --keyword repo --keyword product --keyword distribution \
        --pool references/participant-pool.md \
        --roster-hint huashu-perspective
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


BUCKET_ORDER = [
    "systems-seat",
    "execution-seat",
    "business-seat",
    "risk-seat",
    "distribution-seat",
    "user-fit-seat",
]

PRIMARY_BUCKET_BONUS = 4
SECONDARY_BUCKET_BONUS = 2
FALLBACK_BUCKET_BONUS = 1
HINT_BONUS = 2
MIN_BUCKET_SCORE = 5

def normalize_text(value: str) -> str:
    lowered = value.casefold()
    return re.sub(r"\s+", " ", lowered).strip()


def tokenize(value: str) -> set[str]:
    return {
        token
        for token in re.split(r"[^\w\u4e00-\u9fff\-\+]+", normalize_text(value))
        if token
    }


def extract_json_block(markdown_text: str) -> Any:
    match = re.search(r"```json\s*(.*?)\s*```", markdown_text, flags=re.S)
    if not match:
        raise ValueError("participant-pool.md must contain a fenced ```json block")
    return json.loads(match.group(1))


def load_pool(pool_path: Path) -> list[dict[str, Any]]:
    raw = extract_json_block(pool_path.read_text(encoding="utf-8"))
    candidates = raw["candidates"] if isinstance(raw, dict) and "candidates" in raw else raw
    normalized: list[dict[str, Any]] = []
    for entry in candidates:
        normalized.append(
            {
                "candidate_id": entry["id"],
                "primary_bucket": entry["primary_bucket"],
                "secondary_buckets": tuple(entry.get("secondary_buckets", [])),
                "topics": tuple(entry.get("topics", [])),
                "blind_spots": tuple(entry.get("blind_spots", [])),
                "voice": tuple(entry.get("voice", [])),
                "contrarian_axes": tuple(entry.get("contrarian_axes", [])),
            }
        )
    return normalized


def build_query(topic: str, keywords: list[str]) -> tuple[str, set[str]]:
    query_text = normalize_text(" ".join([topic, *keywords]))
    return query_text, tokenize(query_text)


def topic_fit(candidate: dict[str, Any], query_text: str, query_tokens: set[str], hinted: bool) -> int:
    score = 0
    for phrase in candidate["topics"]:
        phrase_norm = normalize_text(phrase)
        phrase_tokens = tokenize(phrase_norm)
        if phrase_norm and phrase_norm in query_text:
            score += 3
            continue
        overlap = len(query_tokens & phrase_tokens)
        if overlap:
            score += min(overlap, 2)
    if hinted:
        score += HINT_BONUS
    return score


def bucket_fit(candidate: dict[str, Any], bucket: str, *, fallback: bool = False) -> int:
    if candidate["primary_bucket"] == bucket:
        return PRIMARY_BUCKET_BONUS
    if bucket in candidate["secondary_buckets"]:
        return SECONDARY_BUCKET_BONUS
    if fallback:
        return FALLBACK_BUCKET_BONUS
    return -10_000


def diversity_bonus(candidate: dict[str, Any]) -> int:
    return min(len(candidate["secondary_buckets"]), 2)


def contrarian_bonus(candidate: dict[str, Any], query_text: str) -> int:
    score = 1 if candidate["contrarian_axes"] else 0
    for axis in candidate["contrarian_axes"]:
        if normalize_text(axis) in query_text:
            score += 1
    return score


def score_candidate(
    candidate: dict[str, Any],
    bucket: str,
    query_text: str,
    query_tokens: set[str],
    roster_hints: set[str],
    *,
    fallback: bool = False,
) -> dict[str, Any]:
    hinted = candidate["candidate_id"] in roster_hints
    topic_score = topic_fit(candidate, query_text, query_tokens, hinted)
    bucket_score = bucket_fit(candidate, bucket, fallback=fallback)
    diversity_score = diversity_bonus(candidate)
    contrarian_score = contrarian_bonus(candidate, query_text)
    total = topic_score + bucket_score + diversity_score + contrarian_score
    return {
        "candidate_id": candidate["candidate_id"],
        "topic_fit": topic_score,
        "bucket_fit": bucket_score,
        "diversity_bonus": diversity_score,
        "contrarian_bonus": contrarian_score,
        "total": total,
        "hinted": hinted,
        "fallback_mode": fallback,
    }


def pick_best(scores: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not scores:
        return None
    return sorted(scores, key=lambda item: (-item["total"], item["candidate_id"]))[0]


def select_roster(
    topic: str,
    keywords: list[str],
    pool_path: str | Path,
    roster_hints: list[str] | None = None,
) -> dict[str, Any]:
    pool = load_pool(Path(pool_path))
    roster_hints = roster_hints or []
    roster_hint_set = {hint.strip() for hint in roster_hints if hint.strip()}
    query_text, query_tokens = build_query(topic, keywords)
    selected: list[dict[str, Any]] = []
    used_ids: set[str] = set()
    unresolved_buckets: list[str] = []

    for bucket in BUCKET_ORDER:
        candidate_scores = [
            score_candidate(candidate, bucket, query_text, query_tokens, roster_hint_set)
            for candidate in pool
            if candidate["candidate_id"] not in used_ids
            and (
                candidate["primary_bucket"] == bucket
                or bucket in candidate["secondary_buckets"]
            )
        ]
        best = pick_best(candidate_scores)
        if best is None or best["total"] < MIN_BUCKET_SCORE:
            unresolved_buckets.append(bucket)
            continue
        used_ids.add(best["candidate_id"])
        selected.append(
            {
                "bucket": bucket,
                "candidate_id": best["candidate_id"],
                "score_breakdown": {
                    "topic_fit": best["topic_fit"],
                    "bucket_fit": best["bucket_fit"],
                    "diversity_bonus": best["diversity_bonus"],
                    "contrarian_bonus": best["contrarian_bonus"],
                },
                "total_score": best["total"],
                "reason": build_reason(best, bucket),
            }
        )

    for bucket in unresolved_buckets:
        fallback_scores = [
            score_candidate(candidate, bucket, query_text, query_tokens, roster_hint_set, fallback=True)
            for candidate in pool
            if candidate["candidate_id"] not in used_ids
        ]
        best = pick_best(fallback_scores)
        if best is None:
            continue
        used_ids.add(best["candidate_id"])
        selected.append(
            {
                "bucket": bucket,
                "candidate_id": best["candidate_id"],
                "score_breakdown": {
                    "topic_fit": best["topic_fit"],
                    "bucket_fit": best["bucket_fit"],
                    "diversity_bonus": best["diversity_bonus"],
                    "contrarian_bonus": best["contrarian_bonus"],
                },
                "total_score": best["total"],
                "reason": build_reason(best, bucket),
            }
        )

    selected = sorted(selected, key=lambda item: BUCKET_ORDER.index(item["bucket"]))
    return {
        "topic": topic,
        "keywords": keywords,
        "roster_hints": sorted(roster_hint_set),
        "selected": selected,
        "unfilled_buckets_before_fallback": unresolved_buckets,
    }


def build_reason(score: dict[str, Any], bucket: str) -> str:
    parts = [
        f"selected for {bucket}",
        f"topic_fit={score['topic_fit']}",
        f"bucket_fit={score['bucket_fit']}",
        f"diversity_bonus={score['diversity_bonus']}",
        f"contrarian_bonus={score['contrarian_bonus']}",
    ]
    if score["hinted"]:
        parts.append("roster_hint_applied")
    if score["fallback_mode"]:
        parts.append("fallback_fill")
    return ", ".join(parts)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Select a six-seat debate roster from participant metadata.")
    parser.add_argument("--topic", required=True, help="Main debate topic.")
    parser.add_argument("--keyword", action="append", default=[], help="Keyword to boost topical fit. Repeatable.")
    parser.add_argument("--keywords", default="", help="Comma-separated keywords.")
    parser.add_argument("--pool", required=True, help="Path to participant-pool.md.")
    parser.add_argument("--roster-hint", action="append", default=[], help="Preferred participant IDs. Repeatable.")
    return parser.parse_args()


def merge_keywords(args: argparse.Namespace) -> list[str]:
    merged = list(args.keyword)
    if args.keywords:
        merged.extend([item.strip() for item in args.keywords.split(",") if item.strip()])
    return merged


def main() -> None:
    args = parse_args()
    result = select_roster(
        topic=args.topic,
        keywords=merge_keywords(args),
        pool_path=args.pool,
        roster_hints=args.roster_hint,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
