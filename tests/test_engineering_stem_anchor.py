from __future__ import annotations

from mwongozo_smart.core.engine import RecommendationEngine
from mwongozo_smart.core.models import AdmissionPathway, ALevelScheme, StudentResult, SubjectGrade
from mwongozo_smart.data.guidebook_data import PROGRAMMES


def _a_level(subjects: list[tuple[str, str]], combination: str = "PCM") -> StudentResult:
    return StudentResult(
        pathway=AdmissionPathway.A_LEVEL,
        a_level_scheme=ALevelScheme.POST_2016,
        combination=combination,
        a_level_subjects=[
            SubjectGrade(subject=name, grade=grade, principal=True, model="core")
            for name, grade in subjects
        ],
    )


def test_a_level_mathematics_and_physics_d_yields_engineering() -> None:
    """UI label 'Mathematics' maps to Basic Mathematics but should still match engineering STEM."""
    student = _a_level(
        [
            ("Mathematics", "D"),
            ("Physics", "D"),
            ("General Studies", "E"),
        ]
    )
    engine = RecommendationEngine(PROGRAMMES)
    engineering = [
        r for r in engine.recommend(student, limit=200) if r.programme.category.value == "engineering"
    ]
    assert len(engineering) >= 1


def test_o_level_mathematics_and_physics_d_yields_engineering() -> None:
    """Form 4: CSEE Mathematics normalizes to Basic Mathematics; STEM gate should allow engineering."""
    from mwongozo_smart.core.models import AdmissionPathway

    student = StudentResult(
        pathway=AdmissionPathway.O_LEVEL,
        o_level_subjects=[
            SubjectGrade(subject="Mathematics", grade="D", principal=True, model="core"),
            SubjectGrade(subject="Physics", grade="D", principal=True, model="core"),
            SubjectGrade(subject="English Language", grade="C", principal=True, model="core"),
            SubjectGrade(subject="Chemistry", grade="D", principal=True, model="core"),
        ],
    )
    engine = RecommendationEngine(PROGRAMMES)
    engineering = [
        r for r in engine.recommend(student, limit=200) if r.programme.category.value == "engineering"
    ]
    assert len(engineering) >= 1


def test_a_level_tech_anchor_unchanged_without_chemistry() -> None:
    """Tech (non-engineering) bachelor anchor stays strict — no chemistry means no tech match."""
    student = _a_level(
        [
            ("Mathematics", "D"),
            ("Physics", "D"),
            ("General Studies", "E"),
        ]
    )
    engine = RecommendationEngine(PROGRAMMES)
    tech = [r for r in engine.recommend(student, limit=200) if r.programme.category.value == "tech"]
    assert tech == []
