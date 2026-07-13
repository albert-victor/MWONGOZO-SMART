from __future__ import annotations

import pytest

from mwongozo_smart.exam_lookup.models import NectaCseeResult, NectaSubjectGrade
from mwongozo_smart.exam_lookup.sources.source_router import (
    NECTA_MATOKEO_BASE,
    NECTA_ONLINESYS_BASE,
    acsee_centre_page_url_candidates,
    acsee_year_index_url_candidates,
    csee_centre_page_url_candidates,
    necta_result_hosts,
)
from mwongozo_smart.exam_lookup.validation import csee_cache_quality, validate_csee_result


def test_necta_result_hosts_prefers_matokeo_for_2026() -> None:
    hosts = necta_result_hosts(2026)
    assert hosts[0] == NECTA_MATOKEO_BASE
    assert NECTA_ONLINESYS_BASE in hosts


def test_acsee_2026_centre_urls_include_matokeo() -> None:
    urls = acsee_centre_page_url_candidates(2026, "S0140")
    assert any("matokeo.necta.go.tz" in url for url in urls)
    assert any("onlinesys.necta.go.tz" in url for url in urls)
    assert urls[0].startswith(NECTA_MATOKEO_BASE)


def test_acsee_2025_centre_urls_use_onlinesys_only() -> None:
    urls = acsee_centre_page_url_candidates(2025, "S0140")
    assert all("onlinesys.necta.go.tz" in url for url in urls)
    assert not any("matokeo.necta.go.tz" in url for url in urls)


def test_acsee_2026_index_urls_include_matokeo() -> None:
    urls = acsee_year_index_url_candidates(2026)
    assert urls[0] == f"{NECTA_MATOKEO_BASE}/results/2026/acsee/index.htm"


def test_csee_2026_centre_urls_try_both_hosts() -> None:
    urls = csee_centre_page_url_candidates(2026, "S0140")
    assert any("matokeo.necta.go.tz" in url for url in urls)


def test_validate_csee_rejects_empty_subjects() -> None:
    row = NectaCseeResult(
        exam_year=2025,
        candidate_number="S0140/0012",
        center_number="S0140",
        division="II",
        subjects=[],
        source_url="https://example.invalid",
    )
    with pytest.raises(ValueError, match="no subjects"):
        validate_csee_result(row, exam_year=2025, candidate_norm="S0140/0012")


def test_csee_cache_quality_prefers_richer_rows() -> None:
    sparse = NectaCseeResult(
        exam_year=2025,
        candidate_number="S0140/0012",
        division="II",
        subjects=[NectaSubjectGrade(code="PHY", name="Physics", grade="B")],
        source_url="https://example.invalid",
    )
    rich = sparse.model_copy(
        update={
            "school_name": "Demo School",
            "student_name": "Student",
            "subjects": [
                NectaSubjectGrade(code="PHY", name="Physics", grade="B"),
                NectaSubjectGrade(code="CHEM", name="Chemistry", grade="A"),
            ],
        }
    )
    assert csee_cache_quality(rich) > csee_cache_quality(sparse)
