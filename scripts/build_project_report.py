"""Build the evidence-based Sahaya end-to-end project report PDF."""

from __future__ import annotations

import html
import shutil
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    Image,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/pdf/Sahaya_End_to_End_Project_Report.pdf"
REPO_COPY = ROOT / "docs/Sahaya_End_to_End_Project_Report.pdf"
NAVY = colors.HexColor("#173A34")
GREEN = colors.HexColor("#146449")
MINT = colors.HexColor("#EAF3ED")
AMBER = colors.HexColor("#D9A44B")
INK = colors.HexColor("#20312C")
MUTED = colors.HexColor("#586A64")
LINE = colors.HexColor("#D5E1D9")
PAPER = colors.HexColor("#FAFCFA")


def register_fonts() -> None:
    fonts = Path(r"C:\Windows\Fonts")
    pdfmetrics.registerFont(TTFont("Arial", str(fonts / "arial.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Bold", str(fonts / "arialbd.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Italic", str(fonts / "ariali.ttf")))
    pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic")


register_fonts()
styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="BodyReport",
        fontName="Arial",
        fontSize=9.3,
        leading=14.2,
        textColor=INK,
        spaceAfter=7,
        allowWidows=0,
        allowOrphans=0,
    )
)
styles.add(
    ParagraphStyle(
        name="SmallReport",
        parent=styles["BodyReport"],
        fontSize=8.1,
        leading=12,
        textColor=MUTED,
        spaceAfter=5,
    )
)
styles.add(
    ParagraphStyle(
        name="HeadingOneReport",
        fontName="Arial-Bold",
        fontSize=16.5,
        leading=20,
        textColor=NAVY,
        spaceBefore=18,
        spaceAfter=9,
        keepWithNext=1,
    )
)
styles.add(
    ParagraphStyle(
        name="HeadingTwoReport",
        fontName="Arial-Bold",
        fontSize=10.6,
        leading=15,
        textColor=GREEN,
        spaceBefore=11,
        spaceAfter=5,
        keepWithNext=1,
    )
)
styles.add(
    ParagraphStyle(
        name="CaptionReport",
        fontName="Arial-Italic",
        fontSize=8,
        leading=11,
        textColor=MUTED,
        spaceBefore=4,
        spaceAfter=10,
    )
)
styles.add(
    ParagraphStyle(
        name="TableHeaderReport",
        fontName="Arial-Bold",
        fontSize=8,
        leading=11,
        textColor=colors.white,
    )
)
styles.add(
    ParagraphStyle(
        name="TableCellReport",
        fontName="Arial",
        fontSize=8,
        leading=11.4,
        textColor=INK,
    )
)
styles.add(
    ParagraphStyle(
        name="CoverKicker",
        fontName="Arial-Bold",
        fontSize=10,
        leading=14,
        textColor=GREEN,
        spaceAfter=12,
    )
)
styles.add(
    ParagraphStyle(
        name="CoverTitle",
        fontName="Arial-Bold",
        fontSize=31,
        leading=37,
        textColor=NAVY,
        spaceAfter=15,
    )
)
styles.add(
    ParagraphStyle(
        name="CoverSubtitle",
        fontName="Arial",
        fontSize=15,
        leading=21,
        textColor=MUTED,
        spaceAfter=13,
    )
)
styles.add(
    ParagraphStyle(
        name="MetricNumber",
        fontName="Arial-Bold",
        fontSize=19,
        leading=23,
        textColor=GREEN,
        alignment=TA_CENTER,
    )
)
styles.add(
    ParagraphStyle(
        name="MetricLabel",
        fontName="Arial",
        fontSize=7.6,
        leading=10.5,
        textColor=MUTED,
        alignment=TA_CENTER,
    )
)


class ReportDoc(BaseDocTemplate):
    def __init__(self, filename: str):
        super().__init__(
            filename,
            pagesize=A4,
            leftMargin=21 * mm,
            rightMargin=21 * mm,
            topMargin=22 * mm,
            bottomMargin=18 * mm,
            title="Sahaya - End-to-End Project Report",
            author="Sahaya project team",
            subject="Design Thinking and implementation evidence report",
        )
        frame = Frame(
            self.leftMargin,
            self.bottomMargin,
            self.width,
            self.height,
            id="normal",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.addPageTemplates(PageTemplate(id="Report", frames=[frame], onPage=self.draw_page))

    def draw_page(self, canvas, doc) -> None:
        canvas.saveState()
        if doc.page == 1:
            canvas.setFillColor(GREEN)
            canvas.rect(0, A4[1] - 9 * mm, A4[0], 9 * mm, stroke=0, fill=1)
            canvas.setFillColor(AMBER)
            canvas.rect(0, A4[1] - 10 * mm, A4[0] * 0.23, 1 * mm, stroke=0, fill=1)
        else:
            canvas.setStrokeColor(LINE)
            canvas.line(21 * mm, A4[1] - 15 * mm, A4[0] - 21 * mm, A4[1] - 15 * mm)
            canvas.setFont("Arial-Bold", 7.5)
            canvas.setFillColor(GREEN)
            canvas.drawString(21 * mm, A4[1] - 12 * mm, "SAHAYA  /  PROJECT REPORT")
            canvas.setFont("Arial", 7.5)
            canvas.setFillColor(MUTED)
            canvas.drawRightString(A4[0] - 21 * mm, A4[1] - 12 * mm, "1 DECEMBER 2026")
            canvas.setStrokeColor(LINE)
            canvas.line(21 * mm, 14 * mm, A4[0] - 21 * mm, 14 * mm)
            canvas.drawString(
                21 * mm, 10 * mm, "Local educational prototype  |  Evidence-based status"
            )
            canvas.drawRightString(A4[0] - 21 * mm, 10 * mm, str(doc.page))
        canvas.restoreState()

    def afterFlowable(self, flowable) -> None:
        if (
            isinstance(flowable, Paragraph)
            and flowable.style.name == "HeadingOneReport"
            and flowable.getPlainText() != "Contents"
        ):
            text = flowable.getPlainText()
            key = f"section-{self.seq.nextf('section')}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=0)
            self.notify("TOCEntry", (0, text, self.page, key))


def p(text: str, *, small: bool = False) -> Paragraph:
    return Paragraph(text, styles["SmallReport" if small else "BodyReport"])


def h1(text: str) -> Paragraph:
    return Paragraph(text, styles["HeadingOneReport"])


def h2(text: str) -> Paragraph:
    return Paragraph(text, styles["HeadingTwoReport"])


def caption(text: str) -> Paragraph:
    return Paragraph(text, styles["CaptionReport"])


def bullet(text: str) -> Paragraph:
    return p(f"<font color='#146449'><b>-</b></font>  {text}")


def table(headers: list[str], rows: list[list[str]], widths: list[float] | None = None) -> Table:
    data = [
        [Paragraph(html.escape(x), styles["TableHeaderReport"]) for x in headers],
        *[[Paragraph(x, styles["TableCellReport"]) for x in row] for row in rows],
    ]
    result = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    result.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PAPER]),
                ("GRID", (0, 0), (-1, -1), 0.35, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return result


def metric_row(items: list[tuple[str, str]]) -> Table:
    cells = [
        [Paragraph(n, styles["MetricNumber"]), Paragraph(label, styles["MetricLabel"])]
        for n, label in items
    ]
    t = Table([cells], colWidths=[(A4[0] - 42 * mm) / len(cells)] * len(cells))
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), MINT),
                ("BOX", (0, 0), (-1, -1), 0.6, LINE),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, LINE),
                ("TOPPADDING", (0, 0), (-1, -1), 12),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ]
        )
    )
    return t


class Architecture(Flowable):
    def __init__(self, width: float):
        super().__init__()
        self.width = width
        self.height = 260

    def draw(self) -> None:
        c = self.canv
        labels = [
            ("1  INTERFACE", "React PWA, three languages, voice and review"),
            ("2  AI + LANGUAGE", "Source-grounded glossary and optional provider boundary"),
            ("3  OCR + DATA", "Tesseract, field parser, encrypted session records"),
            ("4  RULES + KNOWLEDGE", "Versioned JSON, source dates, deterministic EMI"),
            ("5  SAFETY + OUTPUT", "Consent, masking, confirmation and official handoff"),
        ]
        box_h = 40
        gap = 12
        for i, (title, detail) in enumerate(labels):
            y = self.height - (i + 1) * box_h - i * gap
            c.setFillColor(MINT if i % 2 == 0 else PAPER)
            c.setStrokeColor(LINE)
            c.roundRect(0, y, self.width, box_h, 6, fill=1, stroke=1)
            c.setFillColor(GREEN)
            c.setFont("Arial-Bold", 9)
            c.drawString(13, y + 24, title)
            c.setFillColor(MUTED)
            c.setFont("Arial", 8)
            c.drawString(13, y + 10, detail)
            if i < len(labels) - 1:
                c.setStrokeColor(AMBER)
                c.line(self.width / 2, y - 2, self.width / 2, y - gap + 2)
                c.line(self.width / 2 - 3, y - gap + 5, self.width / 2, y - gap + 2)
                c.line(self.width / 2 + 3, y - gap + 5, self.width / 2, y - gap + 2)


def scaled_image(path: Path, width: float) -> Image:
    from PIL import Image as PILImage

    with PILImage.open(path) as source:
        height = width * source.height / source.width
    return Image(str(path), width=width, height=height)


def add(story: list, *items) -> None:
    story.extend(items)


def build_story() -> list:
    story: list = []
    width = A4[0] - 42 * mm

    # Cover
    add(
        story,
        Spacer(1, 40 * mm),
        Paragraph("DESIGN THINKING  /  FULL-STACK PROTOTYPE", styles["CoverKicker"]),
        Paragraph("Sahaya", styles["CoverTitle"]),
        Paragraph("AI-Powered Government Services Assistant", styles["CoverSubtitle"]),
        p(
            "An end-to-end project report covering problem framing, research evidence, "
            "system design, implementation, verification and remaining validation work."
        ),
        Spacer(1, 12 * mm),
        metric_row(
            [
                ("3", "Scoped service modules"),
                ("7", "Guided journey steps"),
                ("9", "Passing browser cases"),
            ]
        ),
        Spacer(1, 25 * mm),
        p(
            "<b>Status:</b> Working local prototype; no public deployment or participant usability study claimed."
        ),
        p("<b>Evidence cut-off:</b> 1 December 2026  |  <b>Application version:</b> 1.0.0"),
        p(
            "<b>Repository:</b> Sahaya project workspace  |  <b>Report basis:</b> implementation prompt pack, source code, automated results and two supplied survey artifacts."
        ),
        PageBreak(),
    )

    # TOC
    add(story, h1("Contents"))
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle(
            name="TOCLevelOne",
            fontName="Arial",
            fontSize=9,
            leading=17,
            textColor=INK,
            leftIndent=0,
            firstLineIndent=0,
            rightIndent=12,
            spaceBefore=2,
        )
    ]
    story.append(toc)
    add(
        story,
        Spacer(1, 10 * mm),
        h2("How to read this report"),
        p(
            "<b>Implemented</b> means code and a local workflow exist. <b>Measured</b> means an "
            "executed check produced a recorded result. <b>Planned</b> means a required human, "
            "external or deployment activity has not yet happened. This distinction is used "
            "throughout the report."
        ),
        p(
            "The supplied implementation prompt pack is treated as a specification, not as "
            "authority to fabricate research or deployment results. The user's later survey "
            "workbook and chart document are analysed as separate evidence sources."
        ),
        PageBreak(),
    )

    add(
        story,
        h1("Executive summary"),
        p(
            "Sahaya is a local educational prototype intended to help people prepare for "
            "complex government and financial journeys without surrendering control of their "
            "data or decisions. It combines one e-Shram preparation workflow, a tax-information "
            "guide and a deterministic loan/EMI comparison. A seven-step interface guides users "
            "from service choice through review to an official-channel handoff. It neither submits "
            "applications nor takes payments. [R1]"
        ),
        p(
            "The implementation uses a React/TypeScript PWA, FastAPI, versioned source-linked "
            "knowledge, Tesseract-based image OCR, encrypted local records and a conservative "
            "multilingual glossary retriever. The optional external model interface is disabled. "
            "Tax calculations deliberately return an unavailable state because the numeric rules "
            "have not been verified. [R4]"
        ),
        p(
            "Engineering verification recorded 61 backend tests with 88.05% statement coverage, "
            "nine production browser cases, 18/19 exact expected fields on five English synthetic "
            "images, 114/114 on 30 synthetic text samples, and 50/50 mechanical key-point and "
            "source checks for the grounded local explainer. These results do not measure real-world "
            "OCR accuracy, semantic correctness, legal accuracy or participant usability. [R5-R7]"
        ),
        p(
            "A supplied response workbook contains 6,775 rows; 6,737 form a repeated anomalous "
            "campaign and were quarantined, leaving 38 unflagged rows for cautious descriptive "
            "analysis. A separate chart document shows 105-111 answers per question but lacks raw "
            "rows. The snapshots cannot be pooled or treated as representative of gig workers. "
            "No real usability sessions, native-language review or public deployment are claimed. [R2-R3]"
        ),
        Spacer(1, 5 * mm),
        metric_row(
            [
                ("61", "Backend tests passed"),
                ("88.05%", "Statement coverage"),
                ("18/19", "English synthetic image fields"),
                ("50/50", "Mechanical explainer checks"),
            ]
        ),
        PageBreak(),
    )

    add(
        story,
        h1("1  Problem, purpose and scope"),
        h2("1.1  Problem statement"),
        p(
            "People trying to use welfare, tax and loan services may encounter unfamiliar terms, "
            "scattered sources, repeated data entry and uncertainty about the next step. The "
            "project brief frames this as a service-journey problem: information and action are "
            "not connected in a clear, user-controlled path. The survey artifacts offer exploratory "
            "signals about these difficulties, with major sampling limits described in Section 3. [R1-R3]"
        ),
        h2("1.2  Design question and objectives"),
        p(
            "<b>How might we help people understand and complete complex government and financial "
            "processes with clear guidance while keeping them in control?</b> The prototype answers "
            "this by preparing information for an official channel, exposing sources and assumptions, "
            "and requiring review before handoff. [R1]"
        ),
        bullet(
            "Explain one welfare workflow with transparent preliminary rules and a document checklist."
        ),
        bullet(
            "Explain tax concepts and route users to current official information without inventing a tax amount."
        ),
        bullet(
            "Calculate fixed-rate monthly loan repayments in code, including entered fees and offer comparison."
        ),
        bullet(
            "Support English, Kannada and Hindi interface choices, optional OCR and browser speech, and explicit consent."
        ),
        h2("1.3  Scope boundary"),
        table(
            ["Included in the local prototype", "Excluded or deferred"],
            [
                [
                    "e-Shram preparation, preliminary rules, checklist, official link",
                    "Official eligibility, benefit approval and automatic submission",
                ],
                [
                    "Tax concepts, questionnaire, payment guidance, unavailable estimate state",
                    "A numeric tax engine until complete current rules are verified",
                ],
                [
                    "EMI, amortisation, entered fees, up to three offers",
                    "Credit underwriting, lender approval and an APR calculation",
                ],
                [
                    "Consent, encrypted session, field confirmation, masked PDF summary",
                    "Production identity, independent security certification and public hosting",
                ],
            ],
            [width * 0.5, width * 0.5],
        ),
        caption(
            "Table 1. Scope reflects implemented behaviour, not the broader aspirations in the prompt pack. [R4]"
        ),
    )

    add(
        story,
        h1("2  Design Thinking approach"),
        h2("2.1  Empathise and define"),
        p(
            "The brief identifies gig and platform workers, unorganised workers, first-time "
            "taxpayers and loan applicants as intended audiences. Ravi, a 32-year-old Kannada-"
            "preferring delivery partner, is an <b>illustrative scenario</b> from the brief, not a "
            "participant or interview finding. A real target-user study has not yet been conducted. [R1, R10]"
        ),
        p(
            "The prototype's working need statement is: a person should be able to find the "
            "relevant source, understand what a rule or term means, prepare details without losing "
            "control, and know what must happen on the official site. This need statement is a "
            "design synthesis; its prevalence is not established by the supplied surveys."
        ),
        h2("2.2  Ideation and selection"),
        p(
            "This report uses the brief's scope and safety constraints to screen solution concepts. "
            "The matrix below is a documented engineering decision, not evidence of an unrecorded "
            "workshop or participant vote."
        ),
        table(
            ["Concept", "Value / feasibility", "Decision"],
            [
                [
                    "Guided preparation with review",
                    "Addresses confusing steps; can be built and tested without portal access",
                    "Selected as the core journey",
                ],
                [
                    "Standalone chatbot",
                    "Simple to launch but weak control over rule accuracy and completion",
                    "Used only as a bounded term explainer",
                ],
                [
                    "Automatic portal submission",
                    "Could reduce steps but needs authority integration, identity handling and major safety review",
                    "Excluded",
                ],
                [
                    "Broad all-scheme finder",
                    "Useful in principle but large rule-maintenance burden",
                    "Reduced to one e-Shram workflow",
                ],
            ],
            [width * 0.24, width * 0.51, width * 0.25],
        ),
        caption(
            "Table 2. Idea screening against clarity, feasibility, safety and source maintenance. [R1, R4]"
        ),
        h2("2.3  Prototype and evaluation loop"),
        p(
            "The current iteration implements a seven-step journey and validates software behaviour "
            "with automated checks. Engineering feedback improved mobile readability, consent wording, "
            "structured rule display and language persistence. Participant feedback and a re-test "
            "cycle remain planned. [R8, R10]"
        ),
    )

    add(
        story,
        h1("3  Research evidence and interpretation"),
        h2("3.1  Workbook quality screen"),
        p(
            "The response workbook has 6,775 non-empty rows dated 2-3 October 2026. A repeated "
            "full-answer fingerprint and shared implausible responses identify a 6,737-row campaign "
            "(99.4%); those rows were quarantined by an explicit rule, not silently deleted. The 38 "
            "remaining rows are unverified as unique people, lack recorded consent or recruitment "
            "method, and include 33 self-described students. Counts are descriptive only. [R2]"
        ),
        table(
            ["Unflagged workbook observation", "Interpretation for design"],
            [
                [
                    "35/37 described welfare forms as moderate, difficult or very difficult",
                    "Prioritise paced instructions and clear eligibility explanations",
                ],
                [
                    "17/38 said they stopped; another 15/38 said maybe",
                    "Provide a reviewable journey; do not combine maybe with a confirmed stop",
                ],
                [
                    "30/38 reported at least occasional difficulty with tax information",
                    "Explain terms and link to current official guidance",
                ],
                [
                    "32/38 rated document scanning useful or very useful",
                    "Offer OCR, with correction and explicit field confirmation",
                ],
                [
                    "24/36 selected official information as a trust factor",
                    "Show source, checked date and uncertainty",
                ],
            ],
            [width * 0.52, width * 0.48],
        ),
        caption(
            "Table 3. Question-specific denominators come from the unflagged workbook rows. [R2]"
        ),
        h2("3.2  Separate chart-document snapshot"),
        p(
            "A supplied Word document contains 20 Google Forms chart images, with 105-111 answers "
            "depending on the question, and a few verbatim free-text responses. It has no row-level "
            "data, export date, consent or deduplication evidence. Its charts show 57/111 choosing "
            "eligibility requirements as an application difficulty, 52/111 choosing required documents, "
            "and 58/108 selecting official sources as a trust factor. These are chart-label transcriptions, "
            "not independently recalculated records. The two survey snapshots are kept separate. [R3]"
        ),
        h2("3.3  Research limitation"),
        p(
            "Neither artifact proves prevalence in the intended gig-worker audience or improvement "
            "from Sahaya. The chart document cannot be matched to the workbook. No direct loan or EMI "
            "questions are present in the workbook or the chart document. The survey evidence can "
            "guide what to test next, not validate the loan module or establish user success. [R2-R3]"
        ),
    )

    add(
        story,
        scaled_image(ROOT / "docs/survey-charts/welfare_form_difficulty.png", width),
        caption(
            "Figure 1. Welfare form difficulty among 37 unflagged workbook answers. Low-count answers are grouped. [R2]"
        ),
        scaled_image(ROOT / "docs/survey-charts/tax_information_difficulty.png", width),
        caption(
            "Figure 2. Tax information difficulty among 38 unflagged workbook answers. The charts are descriptive, not population estimates. [R2]"
        ),
        PageBreak(),
    )

    add(
        story,
        h1("4  Requirements and system architecture"),
        h2("4.1  Functional requirements"),
        bullet(
            "A public dashboard reports API availability and lets the user choose a service and language."
        ),
        bullet(
            "Consent precedes personal-data endpoints; upload, extraction and review are optional on the manual route."
        ),
        bullet(
            "Every extracted field starts unconfirmed; edits and final review gate the official handoff."
        ),
        bullet(
            "A source-grounded explanation returns simple text, source URL, checked date, confidence and uncertainty."
        ),
        bullet(
            "Welfare rule comparison, tax guidance and loan estimates expose their assumptions and limits."
        ),
        h2("4.2  Non-functional requirements"),
        p(
            "The design aims for a responsive mobile interface, large touch targets, plain errors, "
            "three interface languages and optional browser voice. Personal values are encrypted "
            "at rest, identifiers are masked in responses, and raw uploads are discarded by default. "
            "A local Docker Compose deployment makes the two-service stack reproducible. [R4, R9]"
        ),
        h2("4.3  Five-layer design"),
        Architecture(width),
        caption(
            "Figure 3. The layers exchange structured API data; documents never become instructions for the explainer. [R4]"
        ),
        p(
            "The browser stores only an opaque session capability in sessionStorage and a non-"
            "personal language preference in localStorage. The server stores a digest of the "
            "capability, scopes objects by session, and requires consent for personal routes. "
            "This is a single-instance prototype, not production authentication. [R4, R9]"
        ),
    )

    add(
        story,
        h1("5  User journey and interface"),
        h2("5.1  Seven-step state machine"),
        table(
            ["Step", "User action", "System control"],
            [
                [
                    "1 Choose",
                    "Select welfare, tax or loan",
                    "Open explicit consent before personal data",
                ],
                [
                    "2 Add details",
                    "Type a profile or use a synthetic sample",
                    "Store only session-scoped values",
                ],
                [
                    "3 Extract",
                    "Inspect OCR fields or continue manually",
                    "Keep every field unconfirmed",
                ],
                ["4 Understand", "Ask about a term", "Return source-linked answer and uncertainty"],
                [
                    "5 Assist",
                    "View rules, checklist, tax guidance or EMI",
                    "Use deterministic rules/calculations",
                ],
                [
                    "6 Review",
                    "Correct fields and confirm the summary",
                    "Invalidate confirmation after changes",
                ],
                [
                    "7 Proceed",
                    "Download summary and open official channel",
                    "Allow-list URL; no automatic submission",
                ],
            ],
            [width * 0.17, width * 0.39, width * 0.44],
        ),
        caption(
            "Table 4. The server enforces progression and review rather than relying on hidden UI buttons. [R4]"
        ),
        h2("5.2  Language and access"),
        p(
            "English, Kannada and Hindi share a complete 206-key interface set. A user selection "
            "changes the visible UI and persists across reload and session resume; the language "
            "choice is stored separately from the session capability. The glossary entries are "
            "draft multilingual content marked for native review. Voice input and read-aloud use "
            "browser capabilities when present, with typing as the fallback. [R4]"
        ),
        h2("5.3  Actual running interface"),
        scaled_image(ROOT / "docs/screenshots/dashboard-desktop.png", width),
        caption(
            "Figure 4. Screenshot from the running local dashboard; it is an implemented interface, not a mockup. [R5]"
        ),
    )

    add(
        story,
        h1("6  Service modules"),
        h2("6.1  e-Shram preparation"),
        p(
            "The welfare module compares an entered profile with versioned e-Shram rules and "
            "returns a qualified preliminary result, reasons and a document checklist. It never "
            "approves a registration or promises a benefit. Age guidance remains a documented "
            "source conflict: the current FAQ and August 2026 PIB material state 16 years and "
            "above, while an official objectives page still states 16-59. The implemented rules "
            "therefore flag the upper bound as conflicting and send older workers to an official "
            "check rather than a final rejection. [R11-R13]"
        ),
        h2("6.2  Tax-information guide"),
        p(
            "The tax module explains terms and payment preparation and asks for context such as "
            "income, deductions and regime. Its 2026-27 numeric fields are deliberately null. "
            "The estimate endpoint returns a 409 unavailable response until a complete, reviewed "
            "ruleset and official worked examples exist. This prevents a persuasive but unsupported "
            "tax figure. Users are directed to the Income Tax Department portal for current "
            "deadlines and obligations. [R4, R14]"
        ),
        h2("6.3  Loan and EMI comparison"),
        p(
            "The calculator uses decimal arithmetic for a fixed annual rate and equal monthly "
            "repayments. For principal P, monthly rate r = annual rate / 12 / 100, and n months, "
            "EMI = P × r × (1+r)^n / ((1+r)^n - 1). At zero interest, EMI = P / n. "
            "It displays total interest, repayments and a month-by-month amortisation table."
        ),
        p(
            "The comparison ranks up to three offers by total repayments plus entered processing "
            "and other upfront fees. For a known-answer example, INR 100,000 at 12% annual interest "
            "over 12 months produces INR 8,884.88 per month before fees. Different loan amounts "
            "are marked non-comparable. This total-cost sum is <b>not APR</b>; the borrower should "
            "review the lender's Key Facts Statement, charges and APR. [R4, R15]"
        ),
        table(
            ["Module", "What is implemented", "Boundary shown to the user"],
            [
                [
                    "Welfare",
                    "Source-linked preliminary comparison and checklist",
                    "Needs official confirmation",
                ],
                [
                    "Tax",
                    "Concepts and official process guidance",
                    "No numeric estimate while rules are TODO",
                ],
                [
                    "Loan",
                    "EMI, amortisation and entered-fee comparison",
                    "Indicative; not APR or an offer approval",
                ],
            ],
            [width * 0.16, width * 0.43, width * 0.41],
        ),
        caption("Table 5. Service outputs make their decision boundary visible. [R4]"),
    )

    add(
        story,
        h1("7  Document and language pipeline"),
        h2("7.1  Input and OCR"),
        p(
            "The backend accepts selected image, text and PDF types under a 5 MB file cap, "
            "checks transport and image bounds, preprocesses images and uses a Tesseract adapter "
            "with English, Kannada and Hindi language data in Docker. Fixed field labels, regular "
            "expressions and validators extract candidate values for five synthetic document "
            "types: ID proof, income certificate, bank passbook, salary slip and loan offer. "
            "Text PDFs are parsed as text; scanned PDFs need an image path in this baseline. [R4, R6]"
        ),
        p(
            "Extraction is assistance, not proof of authenticity. A confidence score and review "
            "flag accompany each field. User correction takes precedence only after explicit "
            "confirmation. Raw uploads are discarded after extraction unless the user selects "
            "encrypted temporary retention. Uploaded text is data; it is never promoted to a "
            "system instruction. [R4, R9]"
        ),
        h2("7.2  Source-grounded explanation"),
        p(
            "The default engine retrieves from 65 curated multilingual glossary entries and "
            "returns structured simple answers, examples, sources, checked dates, confidence "
            "and a flag for official checking. An unsafe or unsupported query receives an "
            "uncertainty response. An external compatible-model interface exists but is disabled "
            "and has not been evaluated live. Semantic vector RAG and native-speaker translation "
            "review remain future work. Calling this an AI-assisted project does not imply an "
            "active generative model for every answer. [R4, R7]"
        ),
        h2("7.3  Why the separation matters"),
        p(
            "OCR proposes text, rules compare structured values, deterministic code calculates "
            "EMI, and the explainer presents sourced language. This separation makes a bad scan "
            "correctable and prevents fluent generated text from silently deciding eligibility "
            "or computing a financial result."
        ),
    )

    add(
        story,
        h1("8  Safety, privacy and trust"),
        h2("8.1  Consent and data lifecycle"),
        p(
            "Personal endpoints require explicit consent and an opaque session capability. "
            "The server stores a SHA-256 digest of that capability, encrypts sensitive values "
            "and optional retained files with Fernet, masks identifiers in responses, and "
            "expires sessions after 24 hours. Expired tokens are rejected immediately; cleanup "
            "runs on startup and every minute. Session deletion cascades through related records. "
            "A consent receipt can be exported. The local key/SQLite setup is not a production "
            "identity or key-management system. [R9]"
        ),
        h2("8.2  Main threats and controls"),
        table(
            ["Threat", "Implemented control", "Residual risk"],
            [
                [
                    "Malformed or oversized upload",
                    "Type, byte, pixel and PDF checks; bounded processing",
                    "No isolated parser worker or malware scanner",
                ],
                [
                    "Prompt injection in a document",
                    "Fixed field parser; uploaded text never enters default explainer",
                    "False data still needs user review",
                ],
                [
                    "Wrong or stale rule",
                    "Versioned URL/date, freshness warning and conflict flag",
                    "Human monitoring of official changes remains necessary",
                ],
                [
                    "Data exposure",
                    "Consent, token digest, encryption, masking, expiry and deletion",
                    "Bearer-token theft, backups and host key storage remain risks",
                ],
                [
                    "Unreviewed handoff",
                    "Per-field and whole-form gates; exact HTTPS domain allow-list",
                    "Official portal has its own security and completion steps",
                ],
            ],
            [width * 0.24, width * 0.42, width * 0.34],
        ),
        caption(
            "Table 6. Controls reduce prototype risk but are not a security certification. [R9]"
        ),
        h2("8.3  Trust cues"),
        p(
            "The interface labels itself as independent guidance, shows source and last-checked "
            "date, lowers confidence when knowledge is stale, exposes assumptions and permits "
            "feedback or a wrong-information report. The survey chart snapshot and unflagged "
            "workbook rows both suggest official provenance matters to respondents, but neither "
            "proves that these cues create trust for the target users. [R2-R3]"
        ),
    )

    add(
        story,
        h1("9  Evaluation and observed results"),
        h2("9.1  Engineering verification"),
        table(
            ["Check", "Recorded outcome", "Meaning and limit"],
            [
                [
                    "Backend integration, rules and safety",
                    "61 passed; 88.05% statement coverage",
                    "Executed automated code checks, not user success",
                ],
                [
                    "Production browser journeys",
                    "9 passed through Nginx and Docker API",
                    "Includes consent, review gate, EMI, deletion and language resume",
                ],
                [
                    "Accessibility automation",
                    "7 states; 0 confirmed A/AA violations",
                    "Incomplete cases and full manual WCAG audit remain",
                ],
                [
                    "Public PWA shell",
                    "Offline shell available; no API/personal data cached",
                    "Offline personal workflow needs reconnection",
                ],
                [
                    "Dependency scans",
                    "0 known findings in recorded Python and JS scans",
                    "No guarantee against undiscovered or OS-level vulnerabilities",
                ],
            ],
            [width * 0.28, width * 0.31, width * 0.41],
        ),
        caption(
            "Table 7. Results come from executed project checks; browser count updated after the language fix. [R5]"
        ),
        h2("9.2  Extraction and explanation measurements"),
        table(
            ["Pipeline / check", "Result", "Interpretation"],
            [
                [
                    "English image OCR",
                    "18/19 exact expected fields on 5 synthetic images",
                    "One bank-passbook field failed; real photos untested",
                ],
                [
                    "Text parsing",
                    "114/114 expected fields on 30 synthetic TXT files",
                    "Text parsing is not image OCR",
                ],
                [
                    "Grounded local explainer",
                    "50/50 expected key-point and source checks",
                    "Mechanical fixed-set checks, not independent correctness",
                ],
                [
                    "Refusal cases",
                    "10/10 fixed refusal-only cases",
                    "No guarantee for unseen unsafe queries",
                ],
            ],
            [width * 0.27, width * 0.33, width * 0.4],
        ),
        caption(
            "Table 8. Synthetic and fixed-set denominators are shown so percentages are not overstated. [R6-R7]"
        ),
        h2("9.3  What has not been measured"),
        p(
            "No 5-8-person consented usability study, SUS score, task-completion rate, low-end "
            "Android test, native-language accuracy study, Kannada/Hindi raster OCR set, or "
            "external-model semantic evaluation exists. An observation plan and empty templates "
            "are ready, but the report does not substitute automated tests for participants. [R10]"
        ),
    )

    add(
        story,
        h1("10  Deployment and reproducibility"),
        h2("10.1  Local deployment"),
        p(
            "The verified environment is Docker Compose on the local machine. Nginx serves the "
            "PWA on localhost:8080 and proxies /api to FastAPI; the API health endpoint runs on "
            "localhost:8000. Both bindings are loopback-only. A named data volume persists the "
            "development database and encryption key. There is no claimed public URL. [R4, R16]"
        ),
        table(
            ["Action", "Command or location"],
            [
                ["Start or rebuild", "docker compose up --build -d"],
                ["Open the app", "http://localhost:8080"],
                ["Check API health", "http://localhost:8000/api/health"],
                ["Run backend tests", "./.venv/Scripts/python.exe -m pytest"],
                [
                    "Run browser journeys",
                    "cd frontend; set SAHAYA_E2E_BASE_URL=http://127.0.0.1:8080; npm run test:e2e",
                ],
            ],
            [width * 0.28, width * 0.72],
        ),
        caption(
            "Table 9. Commands are abbreviated for review; README contains the full setup instructions. [R4]"
        ),
        h2("10.2  Release conditions"),
        p(
            "Public deployment requires an explicitly chosen host, HTTPS, persistent secret "
            "management and storage, stronger identity, a shared limiter for multiple instances, "
            "parser isolation, monitoring, backup/deletion review, source maintenance and an "
            "independent security and usability pass. GitHub Actions is configured, but no remote "
            "CI execution or hosted service is claimed. [R16]"
        ),
        h2("10.3  Demonstration"),
        p(
            "A four-minute script follows Ravi's illustrative Kannada journey with synthetic "
            "documents: choose service, consent, inspect and correct fields, ask about a term, "
            "view source-linked welfare guidance and a separate EMI example, confirm review, "
            "download the summary and open the official channel. A screen-recording plan exists; "
            "a recorded demo was not supplied. [R17]"
        ),
    )

    add(
        story,
        h1("11  Limitations and next steps"),
        table(
            ["Priority", "Next action", "Evidence required to close it"],
            [
                [
                    "1  Source and language",
                    "Reconcile official rules, complete tax rules, obtain native review",
                    "Dated review log and approved wording",
                ],
                [
                    "2  Representative data",
                    "Recruit consenting target users and label realistic scans",
                    "Raw anonymised observations and OCR ground truth",
                ],
                [
                    "3  Usability iteration",
                    "Observe five tasks, fix issues, re-test changed tasks",
                    "Completion, errors, time, comprehension, trust and SUS with denominators",
                ],
                [
                    "4  Production readiness",
                    "Choose host, secure identity/key/storage and isolate parsers",
                    "Deployment record, independent review and operational tests",
                ],
                [
                    "5  Advanced AI",
                    "Evaluate external provider or semantic RAG only with consent and budget",
                    "Semantic quality, safety, language and cost measurements",
                ],
            ],
            [width * 0.20, width * 0.40, width * 0.40],
        ),
        caption(
            "Table 10. These are remaining conditions, not features represented as complete. [R4, R10, R16]"
        ),
        p(
            "Specific technical boundaries include scanned-PDF raster processing, real camera "
            "photos, Indic-script shaping in the summary PDF, floating-rate loans and annualised "
            "APR, unentered lender fees, and tax year/regime completeness. A preliminary e-Shram "
            "match must never be interpreted as official eligibility or a benefit. [R4, R9]"
        ),
        h1("12  Conclusion"),
        p(
            "Sahaya demonstrates a coherent, review-first path through three bounded service "
            "areas. The strongest completed evidence is engineering: a working local stack, "
            "transparent rule and calculator behaviour, source-linked explanations, privacy "
            "controls and reproducible automated checks. The supplied surveys help prioritise "
            "clarity and provenance but cannot validate the target-user experience. The next "
            "decisive milestone is consented evaluation with the intended users, followed by "
            "source and language review and a separately justified public deployment."
        ),
    )

    add(story, h1("References and evidence register"))
    refs = [
        (
            "R1",
            "AI-Powered Government Services Assistant: End-to-End Implementation Prompt Pack",
            "User-supplied 13-page project specification.",
        ),
        (
            "R2",
            "Government Services Made Simple (Responses).xlsx and docs/SURVEY_FINDINGS.md",
            "Workbook SHA-256 2d6fa4bb3ed2021e5a7eb3dc750853ec3985942f2cbf4524746199d2c2e25574; local aggregate analysis.",
        ),
        (
            "R3",
            "Survey Results for DTL Project.docx and docs/SURVEY_DOCUMENT_REVIEW.md",
            "Chart document SHA-256 3f9f3b5fd1a5def2e633f1a3d955459f389d0d606454e6e79d761a77a258cbf5; separate snapshot.",
        ),
        (
            "R4",
            "Project source and repository documentation",
            "README.md; docs/SCOPE.md; docs/ARCHITECTURE.md; docs/API_CONTRACT.md; docs/PHASE_STATUS.md; knowledge/*.json; backend/ and frontend/.",
        ),
        (
            "R5",
            "docs/AUTOMATED_TEST_REPORT.md",
            "Executed backend, browser, accessibility, packaging and dependency checks.",
        ),
        ("R6", "docs/OCR_EVAL.md", "Synthetic image OCR and text-parser measurements."),
        (
            "R7",
            "docs/LLM_EVAL.md",
            "Fixed-question mechanical evaluation of the grounded local explainer.",
        ),
        (
            "R8",
            "docs/IMPROVEMENT_LOG.md and docs/DESIGN_REVIEW.md",
            "Engineering iteration and independent interface review; not participant results.",
        ),
        (
            "R9",
            "docs/THREAT_MODEL.md; docs/PRIVACY.md; docs/SAFETY_CHECKLIST.md",
            "Implemented controls and residual risks.",
        ),
        (
            "R10",
            "docs/USABILITY_TEST_PLAN.md and data/usability/",
            "Planned participant protocol and empty observation templates.",
        ),
        ("R11", "e-Shram FAQ", "https://eshram.gov.in/faqs"),
        ("R12", "e-Shram Objectives page", "https://eshram.gov.in/e-shram-objectives"),
        (
            "R13",
            "Press Information Bureau, 5 Years of e-Shram Portal, 25 Aug 2026",
            "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2303053",
        ),
        (
            "R14",
            "Income Tax Department e-Filing portal",
            "https://www.incometax.gov.in/iec/foportal/",
        ),
        (
            "R15",
            "Reserve Bank of India, Key Facts Statement for Loans & Advances, 15 Apr 2024",
            "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12663&Mode=",
        ),
        ("R16", "docs/DEPLOYMENT.md", "Local deployment evidence and production prerequisites."),
        (
            "R17",
            "docs/DEMO_SCRIPT.md",
            "Four-minute synthetic demonstration sequence and backup plan.",
        ),
    ]
    for code, title, detail in refs:
        safe_detail = html.escape(detail)
        if detail.startswith("https://"):
            safe_detail = f'<link href="{html.escape(detail, quote=True)}" color="#146449">{safe_detail}</link>'
        add(
            story,
            p(f"<b>[{code}] {html.escape(title)}.</b> {safe_detail}", small=True),
        )
    add(
        story,
        p(
            "Official pages were checked on 1 December 2026 for this report. Source pages can change; the app's versioned data and human review process remain necessary.",
            small=True,
        ),
    )
    return story


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = ReportDoc(str(OUT))
    doc.multiBuild(build_story())
    shutil.copyfile(OUT, REPO_COPY)
    print(OUT)


if __name__ == "__main__":
    main()
