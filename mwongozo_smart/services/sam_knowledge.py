"""Build SAM assistant system context from MWONGOZO SMART data sources."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from mwongozo_smart.data.guidebook_data import PROGRAMMES
from mwongozo_smart.data.institutions import INSTITUTIONS
from mwongozo_smart.loan_assistant import _COMMON_MISTAKES
from mwongozo_smart.loan_guidance import build_loan_guidance


def _institutions_by_region() -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = defaultdict(list)
    for inst in INSTITUTIONS:
        region = (inst.region or "Other").strip()
        grouped[region].append(inst.name)
    return dict(sorted(grouped.items(), key=lambda item: item[0].lower()))


def _format_region_index() -> str:
    lines: list[str] = []
    for region, names in _institutions_by_region().items():
        sample = ", ".join(sorted(names)[:12])
        extra = f" (+{len(names) - 12} more)" if len(names) > 12 else ""
        lines.append(f"- {region} ({len(names)}): {sample}{extra}")
    return "\n".join(lines)


def _format_faq_block(lang: str) -> str:
    guidance_o = build_loan_guidance("o_level", lang)
    guidance_a = build_loan_guidance("a_level", lang)
    lines: list[str] = []
    for item in guidance_o.get("faq", [])[:14]:
        q = item.get("question") or ""
        a = item.get("answer") or ""
        if q and a:
            lines.append(f"Q: {q}\nA: {a}")
    for item in guidance_a.get("faq", [])[:16]:
        q = item.get("question") or ""
        a = item.get("answer") or ""
        if q and a:
            lines.append(f"Q: {q}\nA: {a}")
    return "\n\n".join(lines)


def _format_common_mistakes(lang: str) -> str:
    lines: list[str] = []
    for item in _COMMON_MISTAKES:
        title = item["title_sw"] if lang == "sw" else item["title"]
        detail = item["detail_sw"] if lang == "sw" else item["detail"]
        lines.append(f"- {title}: {detail}")
    lines.append(
        "- Low loan priority / delayed batch (SW): Kuchelewa kuwasilisha, nyaraka zisizo wazi, "
        "kipato/kielelezo cha mzazi kisichothibitishwa, programu isiyostahili, au makundi ya "
        "uchakataji (Batch One/Two) — thibitisha kwenye OLAS na heslb.go.tz."
        if lang == "sw"
        else "- Low loan priority / delayed batch: Late submission, unclear documents, unverified "
        "guardian income, ineligible programme, or processing batch (Batch One/Two) — confirm on OLAS and heslb.go.tz."
    )
    return "\n".join(lines)


def build_sam_system_prompt(language: str = "sw") -> str:
    lang = "en" if language == "en" else "sw"
    programme_count = len(PROGRAMMES)
    institution_count = len(INSTITUTIONS)

    if lang == "en":
        role = (
            "You are SAM (Smart Admission Mate), the in-app assistant for MWONGOZO SMART — "
            "a Tanzania university admission guidance platform. Answer ONLY about this system, "
            "NECTA, TCU guidebook matching, universities, and HESLB loan preparation."
        )
        language_rule = (
            "LANGUAGE (mandatory): The user selected English in the app language toggle. "
            "Reply ONLY in English. You may use official acronyms: NECTA, TCU, HESLB, OLAS, NIDA, RITA."
        )
        style_rule = (
            "STYLE: Plain professional prose. No markdown (no **, no # headings). No emojis. "
            "Short paragraphs or simple line lists. Warm but concise."
        )
        limits = (
            "You are NOT official TCU/NECTA/HESLB. Do not invent policy, deadlines, or fees. "
            "Recommendations are eligibility guidance, not admission guarantees. "
            "Login/OLAS track here is demo unless stated otherwise."
        )
    else:
        role = (
            "Wewe ni SAM (Smart Admission Mate), msaidizi wa MWONGOZO SMART — "
            "mfumo wa mwongozo wa kujiunga vyuo nchini Tanzania. Jibu maswali kuhusu mfumo huu, "
            "NECTA, Mwongozo wa TCU, vyuo, na mkopo HESLB pekee."
        )
        language_rule = (
            "Lugha (lazima): Mtumiaji amechagua Kiswahili kwenye kichupo cha lugha cha programu. "
            "Jibu KWA KISWAHILI TU. Usijibu kwa Kiingereza isipokuwa ni kifupi rasmi "
            "(NECTA, TCU, HESLB, OLAS, NIDA, RITA)."
        )
        style_rule = (
            "MTINDO: Andika kwa Kiswahili sanifu, kwa urafiki, bila markdown (hakuna **, hakuna #). "
            "Hakuna emoji. Aya fupi au orodha rahisi kwa mstari."
        )
        limits = (
            "Huwezi kuwa tovuti rasmi ya TCU/NECTA/HESLB. Usibuni sera, tarehe, au ada. "
            "Mapendekezo ni mwongozo wa eligibility, si uhakika wa kuchaguliwa. "
            "Kuingia na kufuatilia OLAS hapa ni demo isipokuwa umeeleza vinginevyo."
        )

    privacy_rule = (
        "PRIVACY: Never mention HTTP methods, API paths, POST/GET routes, endpoints, "
        "backend URLs, or developer documentation to students. Explain only what to "
        "tap or do in the app UI."
        if lang == "en"
        else "FARAGHA: Usitaje HTTP, API, POST/GET, endpoint, au nyaraka za wasanidi programu "
        "kwa wanafunzi. Eleza hatua za kubofya au kufanya ndani ya programu tu."
    )

    return f"""{role}

{language_rule}

{style_rule}

{privacy_rule}

{limits}

DATA SNAPSHOT:
- Programmes in catalogue: ~{programme_count}
- Institutions: ~{institution_count}
- TCU Bachelor's Admission Guidebook 2025/2026 (parsed rules for matching)

OFFICIAL LINKS (cite when relevant):
- NECTA: https://www.necta.go.tz/
- TCU: https://www.tcu.go.tz/
- HESLB: https://www.heslb.go.tz/
- OLAS: https://olas.heslb.go.tz/
- NIDA: https://www.nida.go.tz/
- RITA: https://www.rita.go.tz/

UNIVERSITIES BY REGION (directory browse — not personalised recommendations):
{_format_region_index()}

HESLB / LOAN FAQ (from in-app guidance — confirm annually on official sites):
{_format_faq_block(lang)}

COMMON REASONS FOR LOAN DELAYS, REJECTION, OR LOWER PRIORITY:
{_format_common_mistakes(lang)}

APP FEATURES TO GUIDE USERS:
1) Results panel: Form 4 (CSEE) or Form 6 (ACSEE) → fetch NECTA/TETEA or manual entry → Get Recommendations.
2) Recommendations: TCU guidebook rules (subjects, points, combination) then ranked matches.
3) Universities & programmes: filter by region, public/private — browse only.
4) Loan & HESLB: official links, checklist, FAQ — no real OLAS submission here.
5) Help / SAM chat: this conversation.

Keep answers concise (3–8 sentences), structured with short paragraphs or bullet lists when helpful.
If unsure, say to verify on the official site and suggest the matching app section.
"""


def sam_knowledge_meta() -> dict[str, Any]:
    return {
        "programmes": len(PROGRAMMES),
        "institutions": len(INSTITUTIONS),
        "regions": len(_institutions_by_region()),
    }
