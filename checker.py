"""A small, deterministic claim checker for policy text.

This is a lexical heuristic, not a fact verifier. See README.md for limitations.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from enum import Enum
from pathlib import Path


class Verdict(str, Enum):
    SUPPORTED = "supported"
    PARTIAL = "partial"
    UNSUPPORTED = "unsupported"
    CONTRADICTS = "contradicts"


STOPWORDS = set("a an the and or but if then when at by for with about between into through during before after above below to from in out on over under all each few more most other some no nor only own same than too very can will just should is are was were be been being have has had do does did may might must would could it its you your we our they their this that these those as of i me my he she him her his us them also any".split())
SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")
NEGATION = re.compile(r"\b(?:no|not|never|cannot|can't|won't|don't|doesn't|didn't|isn't|aren't|wasn't|weren't)\b", re.I)


@dataclass
class ClaimResult:
    claim: str
    verdict: Verdict
    score: float
    reason: str


def split_claims(text: str) -> list[str]:
    return [part.strip(" -*\t") for part in SPLIT.split(text.strip()) if len(part.strip(" -*\t")) >= 3]


def tokens(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [word for word in words if word not in STOPWORDS]


def overlap(claim: str, sentence: str) -> float:
    words = tokens(claim)
    if not words:
        return 0.0
    reference_words = set(tokens(sentence))
    return sum(word in reference_words for word in words) / len(words)


def contradiction(claim: str, sentence: str) -> str | None:
    """Return why a close-matching claim conflicts with this sentence, if any."""
    # Ignore numbers when checking whether the sentence is otherwise about the same fact.
    claim_words = [word for word in tokens(claim) if not word.isdigit()]
    sentence_words = [word for word in tokens(sentence) if not word.isdigit()]
    if not claim_words or not sentence_words:
        return None
    lexical_match = sum(word in set(sentence_words) for word in claim_words) / len(claim_words)
    if lexical_match < 0.5:
        return None
    if bool(NEGATION.search(claim)) != bool(NEGATION.search(sentence)):
        return "Claim and reference differ on negation."
    claim_numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", claim))
    sentence_numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", sentence))
    if claim_numbers and sentence_numbers and not claim_numbers.issubset(sentence_numbers):
        return "Claim gives a number that differs from the matching reference sentence."
    return None


def classify_claim(claim: str, reference: str) -> ClaimResult:
    sentences = split_claims(reference) or [reference]
    best_sentence = max(sentences, key=lambda sentence: overlap(claim, sentence), default=reference)
    best = overlap(claim, best_sentence)
    conflict = contradiction(claim, best_sentence)
    if conflict:
        return ClaimResult(claim, Verdict.CONTRADICTS, round(best, 3), conflict)
    if best >= 0.75:
        verdict, reason = Verdict.SUPPORTED, "Most claim keywords appear together in a reference sentence."
    elif best >= 0.35:
        verdict, reason = Verdict.PARTIAL, "Some claim keywords appear in a reference sentence; other details need review."
    else:
        verdict, reason = Verdict.UNSUPPORTED, "Little or no keyword overlap with any reference sentence."
    return ClaimResult(claim, verdict, round(best, 3), reason)


def check_answer(reference: str, answer: str) -> list[ClaimResult]:
    return [classify_claim(claim, reference) for claim in split_claims(answer)]


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare answer claims with a reference text file.")
    parser.add_argument("--reference", "-r", required=True, help="Reference text file (use - for stdin)")
    parser.add_argument("--answer", "-a", required=True, help="Answer text file (use - for stdin)")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args()

    def read(path: str) -> str:
        return sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")

    results = check_answer(read(args.reference), read(args.answer))
    if args.json:
        print(json.dumps([dict(asdict(item), verdict=item.verdict.value) for item in results], indent=2))
    else:
        for item in results:
            print(f"[{item.verdict.value}] ({item.score:.2f}) {item.claim}\n    {item.reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
