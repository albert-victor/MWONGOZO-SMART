"""Generate IJSRMS-ready Word document for MWONGOZO SMART figure guide."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    doc.add_heading(text, level=level)


def add_body(doc: Document, text: str, bold: bool = False) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(11)
    run.font.name = "Times New Roman"
    run.bold = bold


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text, style="List Bullet")
    for run in p.runs:
        run.font.size = Pt(11)
        run.font.name = "Times New Roman"


def add_numbered(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text, style="List Number")
    for run in p.runs:
        run.font.size = Pt(11)
        run.font.name = "Times New Roman"


def add_caption_block(doc: Document, figure_no: int, caption: str, location: str, steps: str) -> None:
    add_heading(doc, f"Figure {figure_no}", level=2)
    add_body(doc, "Screenshot location:", bold=True)
    add_body(doc, location)
    add_body(doc, "Capture procedure:", bold=True)
    for line in steps.strip().split("\n"):
        add_numbered(doc, line.strip())
    add_body(doc, "Figure caption (paste below the image in your manuscript):", bold=True)
    p = doc.add_paragraph()
    run = p.add_run(f"Figure {figure_no}. {caption}")
    run.italic = True
    run.font.size = Pt(11)
    run.font.name = "Times New Roman"
    doc.add_paragraph()


def build() -> Path:
    out = Path(__file__).resolve().parents[1] / "docs" / "IJSRMS_Mwongozo_Smart_Figure_Guide.docx"
    out.parent.mkdir(parents=True, exist_ok=True)

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("MWONGOZO SMART")
    run.bold = True
    run.font.size = Pt(16)
    run.font.name = "Times New Roman"
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = sub.add_run(
        "System Documentation, Workflow Description, and Figure Captions\n"
        "For IJSRMS Review Paper Submission (Copy-Paste Ready)"
    )
    r2.font.size = Pt(12)
    r2.font.name = "Times New Roman"
    doc.add_paragraph()

    add_heading(doc, "1. Document Purpose", level=1)
    add_body(
        doc,
        "This document provides publication-ready narrative text, a formal description of the "
        "MWONGOZO SMART system workflow, precise screenshot instructions for ten (10) figures, "
        "and standardized figure captions in formal academic English. All content may be copied "
        "directly into Microsoft Word for integration into a review paper submitted to the "
        "International Journal of Scientific Research in Management Sciences (IJSRMS) or a "
        "comparable venue.",
    )

    add_heading(doc, "2. System Overview (For Introduction or Literature Gap)", level=1)
    add_body(
        doc,
        "MWONGOZO SMART is a web-based intelligent university admission guidance system designed "
        "for Tanzanian secondary-school leavers pursuing higher education through A-Level (ACSEE) "
        "and O-Level (CSEE) pathways. The platform operationalizes Tanzania Commission for "
        "Universities (TCU) Guidebook admission rules through a deterministic rule engine, "
        "augments eligibility outcomes with a rule-boosted ranking model, integrates official "
        "and archival examination results from the National Examinations Council of Tanzania "
        "(NECTA) and TETEA sources, and extends the student journey with institutional discovery, "
        "Higher Education Students' Loans Board (HESLB) orientation modules, and a conversational "
        "assistant (SAM) for contextual support. The system is implemented as a FastAPI backend "
        "with a single-page progressive web interface served from the project root at "
        "http://127.0.0.1:8000/ during local deployment.",
    )

    add_heading(doc, "3. End-to-End Workflow", level=1)
    add_body(
        doc,
        "The operational workflow proceeds through seven coordinated stages: (i) user onboarding "
        "via the public landing interface; (ii) pathway selection distinguishing O-Level and "
        "A-Level admission channels; (iii) acquisition of examination data through NECTA/TETEA "
        "lookup or manual form entry; (iv) invocation of the recommendation engine, which "
        "normalizes subject grades, evaluates TCU eligibility rules per programme, scores "
        "eligible programmes, and identifies near-miss borderline candidates; (v) presentation "
        "of ranked outputs with filtering, programme detail modals, and combination suggestions; "
        "(vi) exploratory navigation of the national institution and programme directory; and "
        "(vii) ancillary support through HESLB loan guidance or demo tracking and SAM-assisted "
        "help. Authenticated users may persist recommendation runs for longitudinal analysis.",
    )

    add_heading(doc, "4. Core Software Modules", level=1)
    modules = [
        (
            "Recommendation Engine (mwongozo_smart.core.engine)",
            "Orchestrates normalization, TCU rule evaluation, scoring, ranking, review-candidate "
            "detection, and combination suggestions.",
        ),
        (
            "TCU Rule Engine (mwongozo_smart.core.rules)",
            "Encodes Guidebook minimum points, subject requirements, pathway constraints, and "
            "health or STEM gates for O-Level applicants.",
        ),
        (
            "Examination Lookup (mwongozo_smart.exam_lookup)",
            "Retrieves and parses CSEE/ACSEE results from NECTA and TETEA with caching and "
            "source routing.",
        ),
        (
            "Institution and Programme Catalogue (mwongozo_smart.data, mwongozo_smart.db)",
            "Maintains 400+ programmes across 60+ institutions with regional and ownership metadata.",
        ),
        (
            "Loan Guidance and Tracking (mwongozo_smart.loan_guidance, loan_tracking)",
            "Delivers OLAS-oriented procedural guidance and a demonstrative funding dashboard; "
            "not a live HESLB API integration.",
        ),
        (
            "SAM Assistant (backend.sam_routes, mwongozo_smart.services.sam_*)",
            "Provides structured and conversational support on NECTA, TCU, universities, and loans.",
        ),
        (
            "Authentication and Profiles (backend.auth_routes, profile_service)",
            "Supports student accounts and saved recommendation history.",
        ),
        (
            "Administrative Dashboard (backend.admin_routes)",
            "Aggregates catalogue statistics, user metrics, and system health indicators.",
        ),
    ]
    for name, desc in modules:
        add_body(doc, name, bold=True)
        add_body(doc, desc)

    add_heading(doc, "5. Suggested Methodology Paragraph (System Implementation)", level=1)
    add_body(
        doc,
        "The proposed system was implemented as a modular Python application exposing RESTful "
        "endpoints through FastAPI. Student inputs—whether retrieved automatically from NECTA/TETEA "
        "or entered manually—are transformed into a canonical StudentResult model. The "
        "RecommendationEngine applies the TCURuleEngine to each programme in the loaded TCU-aligned "
        "catalogue, retaining only eligible entries for primary recommendations while separately "
        "computing review candidates for programmes failing eligibility by a narrow margin. "
        "Rankings incorporate principal-subject summaries, regional preferences, and a rule-boosted "
        "machine-learning scoring layer. Results are serialized to JSON and rendered in the browser "
        "through a dashboard comprising input, results, directory, loan, and assistance panels. "
        "Figure 1 through Figure 10 document the principal user-visible stages of this pipeline.",
    )

    add_heading(doc, "6. Pre-Capture Protocol for Screenshots", level=1)
    for item in [
        "Launch the application with: uvicorn main:app --reload from the project root.",
        "Open http://127.0.0.1:8000/ in a desktop browser at 100% zoom and adequate window width.",
        "For reproducible recommendation output, navigate to Results (Matokeo), select Form 6 / A-Level, "
        "click Load Example (Pakia mfano), then submit Get Recommendations (Pata mapendekezo).",
        "Redact or avoid displaying real examination numbers, national IDs, or personal email addresses.",
        "Use consistent light or dark theme across all figures.",
        "Insert each image in Word immediately below its corresponding caption from Section 7.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "7. Figure Specifications and Captions", level=1)

    figures = [
        (
            1,
            "The MWONGOZO SMART landing page presenting the system's value proposition for Tanzanian "
            "university admission guidance, including aggregate statistics on institutions, "
            "programmes, TCU Guidebook alignment, and integration with NECTA and HESLB ecosystems.",
            "URL: http://127.0.0.1:8000/\n"
            "View: Public landing page (hero section, statistics row, and partner marquee visible).",
            "Do not enter the dashboard; capture the full above-the-fold hero and headline.\n"
            "Ensure the MWONGOZO SMART branding and primary call-to-action are visible.",
        ),
        (
            2,
            "The student pathway selection interface requiring explicit choice between O-Level (CSEE) "
            "and A-Level (ACSEE) admission routes prior to examination data capture.",
            "URL: http://127.0.0.1:8000/?app=1\n"
            "Navigation: Sidebar → Results (Matokeo) / Input panel.",
            "Display both Form 4 / O-Level and Form 6 / A-Level selection buttons.\n"
            "Include the instructional prompt indicating that a level must be chosen before proceeding.",
        ),
        (
            3,
            "The NECTA/TETEA examination results lookup module enabling retrieval of official grades "
            "by examination year and candidate number for automatic population of the recommendation form.",
            "URL: http://127.0.0.1:8000/?app=1 → Results → select Form 6 / A-Level.",
            "Expand the section titled Check NECTA Results (Angalia matokeo NECTA).\n"
            "Show examination year dropdown, candidate number field, and Fetch from NECTA button.\n"
            "If live lookup is unavailable, capture the interface in ready state; note this in the manuscript.",
        ),
        (
            4,
            "The A-Level examination input form with subject grades, combination selection, and submission "
            "control triggering the recommendation engine after manual or sample data entry.",
            "Navigation: Results → Form 6 → click Load Example (Pakia mfano).",
            "Capture the completed form showing combination (e.g., PCB) and principal subjects.\n"
            "Include the Get Recommendations (Pata mapendekezo) button in the frame.",
        ),
        (
            5,
            "The ranked programme recommendation output distinguishing TCU-eligible direct matches from "
            "borderline or parallel near-miss candidates, with confidence scores, regional filters, "
            "and sort controls.",
            "Submit the form from Figure 4; navigate to Recommendations (Mapendekezo) in the sidebar.",
            "Capture the results table showing both Direct and Borderline/parallel type labels.\n"
            "Include filter toolbar (region, category, confidence sort) and programme count summary.",
        ),
        (
            6,
            "The programme detail modal presenting institution metadata, admission requirements, and "
            "actionable links derived from the TCU-oriented programme catalogue.",
            "From the Figure 5 table, click any programme row to open the detail modal.",
            "Capture the modal overlay with programme name, institution, requirements, and apply link visible.",
        ),
        (
            7,
            "Alternative A-Level combination suggestions generated for students requiring pathway "
            "adjustments beyond their current subject configuration.",
            "On the Recommendations page, scroll below the main results table.",
            "Capture the combination suggestions panel if rendered; otherwise note zero suggestions in text.",
        ),
        (
            8,
            "The national higher-education directory for browsing Tanzanian institutions by region, "
            "ownership, and institutional type, independent of personalized examination results.",
            "Sidebar → Universities & Programmes (Vyuo & programme) → Institutions (Vyuo) tab.",
            "Apply at least one filter (e.g., region or public ownership) to demonstrate interactive search.\n"
            "Show the institution card grid and result count.",
        ),
        (
            9,
            "The programme catalogue browser with multi-criteria filters for region, category, award level, "
            "and institution, supporting exploratory search across TCU-aligned programmes.",
            "Same panel → Programmes tab.",
            "Capture the tabular listing with columns for institution, programme, category, region, and minimum points.",
        ),
        (
            10,
            "The HESLB loan guidance and demonstrative application-tracking dashboard illustrating OLAS "
            "workflow steps, funding-stage indicators, and educational simulation of loan status monitoring "
            "(not connected to the live HESLB production API).",
            "Sidebar → Loan & HESLB (Mkopo & HESLB); Guidance tab or Tracker tab.",
            "Option A: Capture the Guidance tab with procedural OLAS steps.\n"
            "Option B (preferred): Tracker tab → select a demo student → open the funding dashboard.\n"
            "Include timeline, completion metrics, or funding probability panel in the frame.",
        ),
    ]

    for fig_no, caption, location, steps in figures:
        add_caption_block(doc, fig_no, caption, location, steps)

    add_heading(doc, "8. Supplementary Figure (Optional): SAM Conversational Assistant", level=1)
    add_body(doc, "Screenshot location:", bold=True)
    add_body(doc, "Sidebar → Assistance (Msaada); or floating chat control Tupige story.")
    add_body(doc, "Capture procedure:", bold=True)
    add_numbered(doc, "Submit a representative query, e.g., What are the requirements for health sciences admission?")
    add_numbered(doc, "Display SAM's structured response within the help centre chat panel.")
    add_body(doc, "Figure caption:", bold=True)
    p = doc.add_paragraph()
    run = p.add_run(
        "Figure 11 (Optional). The SAM conversational assistant embedded in the help centre, "
        "delivering contextual guidance on NECTA examinations, TCU admissions criteria, institutional "
        "selection, and HESLB loan procedures."
    )
    run.italic = True
    run.font.size = Pt(11)
    run.font.name = "Times New Roman"

    add_heading(doc, "9. Quick Reference Matrix", level=1)
    table = doc.add_table(rows=11, cols=3)
    table.style = "Table Grid"
    hdr = ["Figure", "Interface Location", "Principal Content"]
    for i, h in enumerate(hdr):
        table.rows[0].cells[i].text = h
    rows = [
        ("1", "Landing (/)", "System introduction and statistics"),
        ("2", "Results → Input", "O-Level vs A-Level pathway"),
        ("3", "Results → NECTA block", "Automated results retrieval"),
        ("4", "Results → Form", "Sample A-Level input"),
        ("5", "Recommendations", "Direct and borderline rankings"),
        ("6", "Modal overlay", "Programme detail view"),
        ("7", "Recommendations (lower)", "Combination suggestions"),
        ("8", "Directory → Institutions", "University grid"),
        ("9", "Directory → Programmes", "Catalogue table"),
        ("10", "Loan & HESLB", "Guidance or demo tracker"),
    ]
    for r, (a, b, c) in enumerate(rows, start=1):
        table.rows[r].cells[0].text = a
        table.rows[r].cells[1].text = b
        table.rows[r].cells[2].text = c

    add_heading(doc, "10. Architectural Narrative (For Discussion Section)", level=1)
    add_body(
        doc,
        "Architecturally, MWONGOZO SMART adheres to a three-tier separation: presentation (HTML/CSS/JavaScript "
        "dashboard), application services (FastAPI routers for /recommend, /student/results/lookup, /loan/guidance, "
        "/assistant), and domain logic (RecommendationEngine, parsers, SQLite/MySQL catalogue repositories). "
        "This design ensures that TCU rule changes can be localized to the rules module without altering the user "
        "interface, while examination-source adapters can be extended independently of ranking logic. Such modularity "
        "supports maintainability and future integration with additional data providers.",
    )

    add_heading(doc, "11. Ethical and Limitation Statement (Recommended Disclosure)", level=1)
    add_body(
        doc,
        "Authors should explicitly state that HESLB tracking outputs constitute an educational demonstration "
        "and must be verified on the official OLAS portal (olas.heslb.go.tz) and heslb.go.tz. NECTA result retrieval "
        "depends on third-party source availability and caching policies. Recommendation outputs are advisory and do "
        "not replace official university admission decisions issued by TCU or individual institutions.",
    )

    doc.add_paragraph()
    foot = doc.add_paragraph()
    foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = foot.add_run("— End of Document —\nMwongozo Smart · IJSRMS Figure Guide · 2026")
    fr.font.size = Pt(10)
    fr.italic = True

    doc.save(out)
    return out


if __name__ == "__main__":
    path = build()
    print(f"Written: {path}")
