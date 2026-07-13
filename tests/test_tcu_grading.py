from __future__ import annotations

import pytest

from mwongozo_smart.core.models import ALevelScheme
from mwongozo_smart.exam_lookup.models import NectaAcseeResult, NectaSubjectGrade
from mwongozo_smart.exam_lookup.acsee_service import necta_acsee_to_student_result
from mwongozo_smart.exam_lookup.validation import validate_acsee_result
from mwongozo_smart.utils.grade_converter import (
    TCU_GENERAL_MIN_POINTS,
    TCU_HEALTH_MIN_POINTS,
    grade_points,
    infer_a_level_scheme_for_exam_year,
    resolve_a_level_scheme,
)


def test_tcu_post_2016_scale_matches_guidebook() -> None:
    assert grade_points("A", ALevelScheme.POST_2016) == 5.0
    assert grade_points("B", ALevelScheme.POST_2016) == 4.0
    assert grade_points("C", ALevelScheme.POST_2016) == 3.0
    assert grade_points("D", ALevelScheme.POST_2016) == 2.0
    assert grade_points("E", ALevelScheme.POST_2016) == 1.0
    assert grade_points("S", ALevelScheme.POST_2016) == 0.5


def test_tcu_general_minimum_is_four_points() -> None:
    assert TCU_GENERAL_MIN_POINTS == 4.0


def test_tcu_health_minimum_is_six_points() -> None:
    assert TCU_HEALTH_MIN_POINTS == 6.0


@pytest.mark.parametrize(
    ("year", "expected"),
    [
        (2012, ALevelScheme.PRE_2014),
        (2014, ALevelScheme.YEAR_2014_2015),
        (2015, ALevelScheme.YEAR_2014_2015),
        (2016, ALevelScheme.POST_2016),
        (2026, ALevelScheme.POST_2016),
    ],
)
def test_infer_scheme_from_acsee_year(year: int, expected: ALevelScheme) -> None:
    assert infer_a_level_scheme_for_exam_year(year) == expected


def test_resolve_scheme_uses_exam_year_over_default() -> None:
    scheme, warnings = resolve_a_level_scheme(
        ALevelScheme.POST_2016,
        exam_year=2014,
    )
    assert scheme == ALevelScheme.YEAR_2014_2015
    assert warnings


def test_acsee_lookup_maps_scheme_from_exam_year() -> None:
    row = NectaAcseeResult(
        exam_year=2014,
        candidate_number="S0140/0012",
        center_number="S0140",
        division="I",
        subjects=[
            NectaSubjectGrade(code="PHY", name="Physics", grade="B"),
            NectaSubjectGrade(code="CHEM", name="Chemistry", grade="C"),
            NectaSubjectGrade(code="BIO", name="Biology", grade="C"),
        ],
        source_url="https://example.invalid",
    )
    student = necta_acsee_to_student_result(row)
    assert student.a_level_scheme == ALevelScheme.YEAR_2014_2015


def test_validate_acsee_rejects_unknown_grade() -> None:
    row = NectaAcseeResult(
        exam_year=2025,
        candidate_number="S0140/0012",
        center_number="S0140",
        division="I",
        subjects=[NectaSubjectGrade(code="PHY", name="Physics", grade="Z")],
        source_url="https://example.invalid",
    )
    with pytest.raises(ValueError, match="unrecognized grade"):
        validate_acsee_result(row, exam_year=2025, candidate_norm="S0140/0012")
