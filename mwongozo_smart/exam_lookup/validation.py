"""Integrity checks before persisting scraped NECTA rows to cache."""

from __future__ import annotations

from mwongozo_smart.core.models import ALevelScheme
from mwongozo_smart.exam_lookup.models import NectaAcseeResult, NectaCseeResult
from mwongozo_smart.utils.grade_converter import (
    POST_2016_POINTS,
    PRE_2014_POINTS,
    Y2014_2015_POINTS,
    infer_a_level_scheme_for_exam_year,
    normalize_grade,
)


def _known_grades_for_scheme(scheme: ALevelScheme) -> frozenset[str]:
    if scheme == ALevelScheme.YEAR_2014_2015:
        return frozenset(Y2014_2015_POINTS) | frozenset({"F", "ABS", "X"})
    if scheme == ALevelScheme.PRE_2014:
        return frozenset(PRE_2014_POINTS) | frozenset({"F", "ABS", "X"})
    return frozenset(POST_2016_POINTS) | frozenset({"F", "ABS", "X"})


def _candidate_matches(result_cno: str, expected_norm: str) -> bool:
    got = result_cno.strip().upper().replace("-", "/")
    want = expected_norm.strip().upper().replace("-", "/")
    if got == want:
        return True
    got_serial = got.split("/")[-1].lstrip("0") or "0"
    want_serial = want.split("/")[-1].lstrip("0") or "0"
    return got_serial == want_serial and got.split("/")[0] == want.split("/")[0]


def validate_csee_result(result: NectaCseeResult, *, exam_year: int, candidate_norm: str) -> None:
    if result.exam_year != exam_year:
        raise ValueError(f"CSEE parse year mismatch: expected {exam_year}, got {result.exam_year}.")
    if not _candidate_matches(result.candidate_number, candidate_norm):
        raise ValueError(
            f"CSEE parse candidate mismatch: expected {candidate_norm}, got {result.candidate_number}."
        )
    if not result.subjects:
        raise ValueError("CSEE parse produced no subjects; refusing to cache incomplete row.")
    if not (result.division or "").strip():
        raise ValueError("CSEE parse missing division; refusing to cache incomplete row.")


def validate_acsee_result(result: NectaAcseeResult, *, exam_year: int, candidate_norm: str) -> None:
    if result.exam_year != exam_year:
        raise ValueError(f"ACSEE parse year mismatch: expected {exam_year}, got {result.exam_year}.")
    if not _candidate_matches(result.candidate_number, candidate_norm):
        raise ValueError(
            f"ACSEE parse candidate mismatch: expected {candidate_norm}, got {result.candidate_number}."
        )
    if not result.subjects:
        raise ValueError("ACSEE parse produced no subjects; refusing to cache incomplete row.")
    if not (result.division or "").strip():
        raise ValueError("ACSEE parse missing division/class; refusing to cache incomplete row.")
    scheme = infer_a_level_scheme_for_exam_year(exam_year)
    known = _known_grades_for_scheme(scheme)
    for item in result.subjects:
        grade = normalize_grade(item.grade)
        if grade and grade not in known:
            raise ValueError(
                f"ACSEE parse has unrecognized grade '{item.grade}' for subject {item.name} "
                f"(scheme {scheme.value}); refusing to cache."
            )


def csee_cache_quality(result: NectaCseeResult) -> int:
    score = len(result.subjects) * 10
    if result.school_name:
        score += 5
    if result.student_name:
        score += 3
    if result.region:
        score += 2
    return score


def acsee_cache_quality(result: NectaAcseeResult) -> int:
    score = len(result.subjects) * 10
    if result.school_name:
        score += 5
    if result.student_name:
        score += 3
    if result.inferred_combination:
        score += 2
    return score
