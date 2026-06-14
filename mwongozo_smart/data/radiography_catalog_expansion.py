"""NACTVET Diagnostic Radiography certificate routes (NTA Level 5).

Curated from NACTVET All-NTA Guidebook 2025/2026 and NACTVET institute registers.
O-Level only — does not change A-Level / bachelor TCU rule checks.
"""

from __future__ import annotations

from mwongozo_smart.core.models import (
    AdmissionRequirement,
    Programme,
    ProgrammeAwardLevel,
    ProgrammeCategory,
)
from mwongozo_smart.data.college_catalog_expansion import _o_level_req
from mwongozo_smart.data.institutions import institution_index

_CERT_NAME = "Technician Certificate in Diagnostic Radiography"
_SOURCE = "NACTVET NTA guidebook 2025/2026"


def _radiography_cert_req() -> AdmissionRequirement:
    return _o_level_req(
        passes=4,
        subjects={
            "Chemistry": "D",
            "Biology": "D",
            "Physics": "D",
            "Basic Mathematics": "D",
            "English Language": "D",
        },
        notes=["CSEE with D in Chemistry, Biology, Physics, Basic Mathematics and English Language."],
    )


# (code, institution_code)
_RAD_CERT_ROWS: list[tuple[str, str]] = [
    # Dar es Salaam
    ("CCOHASRC01", "CCOHAS"),
    ("CCOHSTKRC01", "CCOHAS_TK"),
    ("CIHASRC01", "CIHAS"),
    ("KIGAMBRC01", "KIGAMBONI_CCOHAS"),
    ("NOBORC01", "NOBO"),
    ("NYAISRC01", "NYAISHOZI"),
    ("VISTRC01", "VIST"),
    ("PCOHASRC01", "PCOHAS"),
    # Dodoma
    ("BMIHASRC01", "BMIHAS"),
    ("MVUMIRC01", "MVUMI_IHS"),
    ("TRACDIRC01", "TRACDI_DOD"),
    # Iringa
    ("TIHASRC01", "TIHAS"),
    # Kagera
    ("RUBYARC01", "RUBYA_HTI"),
    # Kigoma
    ("COTCKMRC01", "COTC_KGM"),
    # Kilimanjaro
    ("KIBIRC01", "KIBIHAS"),
    # Manyara (curated row also in guidebook_data; this wins on merge)
    ("HIHS04", "HIHS"),
    # Mbeya
    ("MBALIRC01", "MBALIZI_IHS"),
    ("MCHASRC01", "MCHAS"),
    # Mwanza
    ("BWIMARC01", "BWIMA"),
    ("CCOHMWRC01", "CCOHAS_MWZ"),
    ("MACWRC01", "MACWISH"),
    ("SENGRC01", "SENGEREMA_HTI"),
    ("TIMTRC01", "TIMT"),
    # Njombe
    ("LUHETIRC01", "LUHETI"),
    ("MGAORC01", "MGAO_HTI"),
    # Shinyanga
    ("KOLARC01", "KOLANDOTO"),
    # Singida
    ("GASPARC01", "ST_GASPAR"),
    # Tabora
    ("NKINGARC01", "NKINGA_IHS"),
    # Arusha
    ("CCOHARRC01", "CCOHAS_ARU"),
]


def _build_programmes() -> list[Programme]:
    req = _radiography_cert_req()
    inst_map = institution_index()
    output: list[Programme] = []
    for code, inst_code in _RAD_CERT_ROWS:
        base = inst_map.get(inst_code)
        if base is None:
            continue
        output.append(
            Programme(
                code=code,
                name=_CERT_NAME,
                institution_code=inst_code,
                institution_name=base.name,
                city=base.city,
                region=base.region,
                category=ProgrammeCategory.HEALTH,
                award_level=ProgrammeAwardLevel.CERTIFICATE,
                duration_years=2,
                competition_tier=2,
                admission_requirement=req,
                tags=["health", "radiography", "certificate"],
                source_reference=_SOURCE,
            )
        )
    return output


RADIOGRAPHY_CATALOG_PROGRAMMES: list[Programme] = _build_programmes()
