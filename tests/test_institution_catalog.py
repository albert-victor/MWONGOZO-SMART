from mwongozo_smart.core.models import ProgrammeCategory
from mwongozo_smart.data.guidebook_data import PROGRAMMES
from mwongozo_smart.data.guidebook_export_parser import load_parsed_programmes
from mwongozo_smart.data.institution_catalog import apply_institution_catalog_rules


def test_cuhas_has_no_law_or_arts_programmes():
    cuhas = [p for p in PROGRAMMES if p.institution_code == "CUHAS"]
    assert cuhas
    assert all(p.category == ProgrammeCategory.HEALTH for p in cuhas)
    names = " ".join(p.name.lower() for p in cuhas)
    assert "laws" not in names
    assert "social work" not in names


def test_cm_codes_map_to_cuom_not_cuhas():
    parsed = {p.code: p for p in load_parsed_programmes()}
    assert parsed["CM003"].institution_code == "CUOM"
    assert parsed["CM003"].category == ProgrammeCategory.LAW
    fixed = apply_institution_catalog_rules(parsed["CM003"])
    assert fixed is not None
    assert fixed.institution_code == "CUOM"


def test_law_at_cuhas_is_dropped():
    from mwongozo_smart.core.models import Programme, ProgrammeAwardLevel
    from mwongozo_smart.data.institutions import institution_index

    cuhas = institution_index()["CUHAS"]
    rogue = Programme(
        code="BAD01",
        name="Bachelor of Laws",
        institution_code="CUHAS",
        institution_name=cuhas.name,
        city=cuhas.city,
        region=cuhas.region,
        category=ProgrammeCategory.LAW,
        award_level=ProgrammeAwardLevel.BACHELOR,
    )
    assert apply_institution_catalog_rules(rogue) is None


def test_muce_has_only_bachelor_education_programmes():
    muce = [p for p in PROGRAMMES if p.institution_code == "MUCE"]
    assert muce
    assert all(p.category == ProgrammeCategory.EDUCATION for p in muce)
    assert all(p.award_level.value == "bachelor" for p in muce)
    names = " ".join(p.name.lower() for p in muce)
    assert "business" not in names
    assert "diploma" not in names


def test_muce_drops_business_diploma_and_non_education_bachelor():
    from mwongozo_smart.core.models import Programme, ProgrammeAwardLevel
    from mwongozo_smart.data.institutions import institution_index

    muce = institution_index()["MUCE"]
    business_diploma = Programme(
        code="MUCCD01",
        name="Ordinary Diploma in Business Administration",
        institution_code="MUCE",
        institution_name=muce.name,
        city=muce.city,
        region=muce.region,
        category=ProgrammeCategory.BUSINESS,
        award_level=ProgrammeAwardLevel.DIPLOMA,
    )
    science_bachelor = Programme(
        code="UDM05",
        name="Bachelor of Science in Chemistry",
        institution_code="MUCE",
        institution_name=muce.name,
        city=muce.city,
        region=muce.region,
        category=ProgrammeCategory.SCIENCE,
        award_level=ProgrammeAwardLevel.BACHELOR,
    )
    assert apply_institution_catalog_rules(business_diploma) is None
    assert apply_institution_catalog_rules(science_bachelor) is None


def test_saut_mwanza_has_no_health_programmes():
    saut = [p for p in PROGRAMMES if p.institution_code == "SAUT"]
    assert saut
    assert not any(p.category == ProgrammeCategory.HEALTH for p in saut)
    names = " ".join(p.name.lower() for p in saut)
    assert "medicine" not in names
    assert "medical laboratory" not in names
    assert "public health" not in names


def test_saut_health_programme_is_dropped():
    from mwongozo_smart.core.models import Programme, ProgrammeAwardLevel
    from mwongozo_smart.data.institutions import institution_index

    saut = institution_index()["SAUT"]
    rogue = Programme(
        code="SAUH99",
        name="Bachelor of Science in Nursing",
        institution_code="SAUT",
        institution_name=saut.name,
        city=saut.city,
        region=saut.region,
        category=ProgrammeCategory.HEALTH,
        award_level=ProgrammeAwardLevel.BACHELOR,
    )
    assert apply_institution_catalog_rules(rogue) is None
