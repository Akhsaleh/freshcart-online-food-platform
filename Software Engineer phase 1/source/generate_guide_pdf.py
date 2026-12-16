import os, sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

# Output Path
PDF_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "Software_Engineering_Diagrams_and_SRS_Guide.pdf"
)

# ----------------------------------------------------------------------
# Numbered Canvas for "Page X of Y" and Running Header/Footer
# ----------------------------------------------------------------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        if self._pageNumber == 1:
            # Suppress running header/footer on cover page
            return

        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#4A5568"))

        # Running Header
        header_text = "Software Engineering I – Guide to SRS & UML Diagrams"
        self.drawString(54, 11 * inch - 36, header_text)
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.6)
        self.line(54, 11 * inch - 42, 8.5 * inch - 54, 11 * inch - 42)

        # Running Footer
        footer_text = f"Page {self._pageNumber} of {total_pages}"
        self.drawRightString(8.5 * inch - 54, 36, footer_text)
        dept_text = "Software Engineering Phase 1 Study & Practical Blueprint"
        self.drawString(54, 36, dept_text)
        self.line(54, 46, 8.5 * inch - 54, 46)

        self.restoreState()


# ----------------------------------------------------------------------
# PDF Builder Function
# ----------------------------------------------------------------------
def build_pdf():
    doc = SimpleDocTemplate(
        PDF_PATH,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom Color Palette
    PRIMARY = colors.HexColor("#1A365D")    # Deep Navy
    SECONDARY = colors.HexColor("#2B6CB0")  # Slate Blue
    ACCENT = colors.HexColor("#C53030")     # Deep Red (Alerts)
    DARK_TEXT = colors.HexColor("#2D3748")  # Charcoal body
    MUTED_TEXT = colors.HexColor("#718096") # Muted gray
    BG_LIGHT = colors.HexColor("#F7FAFC")   # Light gray table/callout
    BG_CALLOUT = colors.HexColor("#EBF8FF") # Soft blue callout
    BG_WARN = colors.HexColor("#FFF5F5")    # Soft red callout

    # Typography Styles
    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=30,
        textColor=PRIMARY,
        alignment=1, # Center
        spaceAfter=12
    )

    subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=13,
        leading=18,
        textColor=SECONDARY,
        alignment=1,
        spaceAfter=24
    )

    meta_style = ParagraphStyle(
        "CoverMeta",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=MUTED_TEXT,
        alignment=1
    )

    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=21,
        textColor=PRIMARY,
        spaceBefore=18,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        "Heading2_Custom",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=SECONDARY,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    h3_style = ParagraphStyle(
        "Heading3_Custom",
        parent=styles["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=PRIMARY,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.2,
        leading=13.5,
        textColor=DARK_TEXT,
        spaceAfter=7
    )

    body_bold = ParagraphStyle(
        "Body_Bold",
        parent=body_style,
        fontName="Helvetica-Bold"
    )

    bullet_style = ParagraphStyle(
        "Bullet_Custom",
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )

    callout_style = ParagraphStyle(
        "Callout_Text",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.8,
        leading=13,
        textColor=PRIMARY
    )

    code_style = ParagraphStyle(
        "Code_Text",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=8.2,
        leading=11.5,
        textColor=colors.HexColor("#1A202C")
    )

    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=colors.white,
        alignment=1
    )

    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.2,
        leading=11,
        textColor=DARK_TEXT
    )

    table_cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=table_cell_style,
        fontName="Helvetica-Bold"
    )

    def callout_box(text, title="KEY TAKEAWAY FROM LECTURES", bg=BG_CALLOUT, border=SECONDARY):
        t_data = [[
            Paragraph(f"<b>{title}:</b> {text}", callout_style)
        ]]
        t = Table(t_data, colWidths=[7.0 * inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), bg),
            ('BOX', (0, 0), (-1, -1), 1, border),
            ('TOPPADDING', (0, 0), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]))
        return t

    story = []

    # =========================================================================
    # COVER / TITLE BLOCK
    # =========================================================================
    story.append(Spacer(1, 30))
    story.append(Paragraph("Software Engineering I", subtitle_style))
    story.append(Paragraph("Comprehensive Guide to the SRS Template & UML Diagrams", title_style))
    story.append(Paragraph("Why We Create Them, Theoretical Foundations from Lectures & Tutorials,<br/>and a Complete Step-by-Step Practical Blueprint to Build Them on Your Own", subtitle_style))
    story.append(HRFlowable(width="80%", thickness=1.5, color=SECONDARY, spaceBefore=10, spaceAfter=20))
    story.append(Paragraph("<b>Author / Reference:</b> Software Engineering Lecture Series (Lectures 1–6 & Tutorials 1–5)<br/>"
                           "<b>Case Study:</b> Online Food Shopping Platform (Phase 1 Deliverables)<br/>"
                           "<b>Standard Reference:</b> IEEE Std 830-1998 (Recommended Practice for SRS) & UML 2.5", meta_style))
    story.append(Spacer(1, 25))

    # Executive Overview
    overview_text = (
        "This guide is specifically designed for software engineering students. It answers two fundamental questions: "
        "<b>(1) Why did we create the SRS template and each diagram</b> (Use Case, Activity, Class, and Database specifications) "
        "based on the theoretical principles taught in lectures? and <b>(2) How can you create these diagrams on your own from scratch</b> "
        "for any future assignment, exam, or capstone project without getting confused by notations, arrow directions, or relationships."
    )
    story.append(callout_box(overview_text, title="EXECUTIVE PURPOSE OF THIS GUIDE"))
    story.append(Spacer(1, 15))

    # =========================================================================
    # CHAPTER 1: THE SRS TEMPLATE & IEEE 830
    # =========================================================================
    story.append(Paragraph("Chapter 1: The Software Requirements Specification (SRS) & IEEE 830", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.8, color=PRIMARY, spaceBefore=2, spaceAfter=8))

    story.append(Paragraph("1.1 Why Do We Create an SRS Document?", h2_style))
    story.append(Paragraph(
        "According to <b>Lecture 3 (Requirements Engineering)</b>, requirements engineering is the disciplined process of "
        "discovering, analyzing, documenting, and checking the services and constraints of a proposed software system. "
        "The SRS is the central output of this process and serves five vital functions in real-world software engineering:",
        body_style
    ))
    story.append(Paragraph("• <b>Contract Between Customer & Developer:</b> It establishes a formal, agreed-upon baseline of what the system will deliver, preventing scope creep and conflicting expectations.", bullet_style))
    story.append(Paragraph("• <b>Input to Architectural Design:</b> Designers and architects cannot create class diagrams or databases without knowing the functional boundaries and performance constraints.", bullet_style))
    story.append(Paragraph("• <b>Baseline for Validation & Testing:</b> Testers write system test cases directly from functional requirements (FRs). If a feature is not in the SRS, it cannot be formally tested.", bullet_style))
    story.append(Paragraph("• <b>Project Planning & Cost Estimation:</b> Project managers estimate timelines, resource needs, and iteration milestones based on the size and complexity of requirements.", bullet_style))
    story.append(Paragraph("• <b>System Maintenance & Evolution:</b> Future developers consult the SRS to understand system intent when fixing bugs or introducing new features.", bullet_style))

    story.append(Paragraph("1.2 Why the IEEE Std 830-1998 Template?", h2_style))
    story.append(Paragraph(
        "The <b>IEEE Std 830</b> structure was created by international software engineering bodies to solve a common problem: "
        "unstructured requirements documents that omit critical technical interfaces or mix high-level business goals with low-level implementation details. "
        "The template enforces a proven three-part hierarchical structure:",
        body_style
    ))

    # Table: IEEE 830 Structure
    srs_table_data = [
        [Paragraph("IEEE 830 Section", table_header_style), Paragraph("Core Contents", table_header_style), Paragraph("Purpose / Why It Is Needed", table_header_style)],
        [
            Paragraph("<b>Section 1:<br/>Introduction</b>", table_cell_bold),
            Paragraph("1.1 Purpose<br/>1.2 Scope<br/>1.3 Definitions & Acronyms<br/>1.4 References<br/>1.5 Overview", table_cell_style),
            Paragraph("Defines the document's intended audience, system boundaries (what the product <i>will</i> and <i>will not</i> do), and establishes a common vocabulary.", table_cell_style)
        ],
        [
            Paragraph("<b>Section 2:<br/>Overall Description</b>", table_cell_bold),
            Paragraph("2.1 Product Perspective<br/>2.2 Product Functions<br/>2.3 User Characteristics<br/>2.4 Constraints<br/>2.5 Assumptions & Dependencies", table_cell_style),
            Paragraph("Gives a high-level conceptual view. Identifies target user types (Customer, Vendor, Courier, Admin) and environmental constraints without low-level details.", table_cell_style)
        ],
        [
            Paragraph("<b>Section 3:<br/>Specific Requirements</b>", table_cell_bold),
            Paragraph("3.1 External Interfaces (UI, HW, SW, Comm)<br/>3.2 Functional Requirements (FRs)<br/>3.3 Non-Functional Requirements (NFRs)<br/>3.4 Design Constraints", table_cell_style),
            Paragraph("The core technical specification. Lists every single feature (FR) and quality metric (NFR). Used directly by coders and testers.", table_cell_style)
        ]
    ]
    t_srs = Table(srs_table_data, colWidths=[1.5 * inch, 2.7 * inch, 2.8 * inch])
    t_srs.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_srs)
    story.append(Spacer(1, 10))

    story.append(Paragraph("1.3 Functional (FR) vs. Non-Functional (NFR) Requirements", h2_style))
    story.append(Paragraph(
        "As taught in <b>Lecture 3</b>, requirements are strictly divided into two complementary categories:",
        body_style
    ))
    story.append(Paragraph("• <b>Functional Requirements (FRs):</b> Define <i>what the system must do</i>. They specify functions, user interactions, business workflows, calculations, data transformations, and system responses to inputs. Example: <i>FR-1: The system shall allow users to register using email and password.</i>", bullet_style))
    story.append(Paragraph("• <b>Non-Functional Requirements (NFRs):</b> Define <i>how well the system must perform</i> its functions. They are quality attributes and constraints such as performance (response time < 2s), security (bcrypt password hashing, no plain card storage), availability (99.5% uptime), usability (bilingual Arabic RTL), and regulatory compliance (Egypt Data Protection Law 151/2020).", bullet_style))

    story.append(Paragraph("1.4 How to Write Quality Requirements on Your Own", h2_style))
    story.append(Paragraph("When writing requirements for your project, follow the standard university guideline:", body_style))
    story.append(Paragraph("1. <b>Use the Standard Modal Verb:</b> Always write: <code>\"The system shall [action verb] [object/condition]\"</code>. Avoid vague words like <i>\"should\"</i>, <i>\"might\"</i>, <i>\"can\"</i>, or <i>\"preferably\"</i>.", bullet_style))
    story.append(Paragraph("2. <b>Make Each Requirement Verifiable (Testable):</b> A tester must be able to design a pass/fail test. Instead of writing <i>\"The search should be fast\"</i>, write <i>\"NFR-2: The system shall return search results within 2 seconds under normal network conditions.\"</i>", bullet_style))
    story.append(Paragraph("3. <b>Assign Unique Identifiers:</b> Use prefixes like <code>FR-1</code>, <code>FR-2</code> and <code>NFR-1</code>, <code>NFR-2</code>. This allows complete traceability from code and tests back to the SRS.", bullet_style))
    story.append(Spacer(1, 15))

    # =========================================================================
    # CHAPTER 2: USE CASE DIAGRAMS
    # =========================================================================
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=1.5, color=PRIMARY, spaceBefore=6, spaceAfter=14))
    story.append(Paragraph("Chapter 2: Use Case Diagrams (Lecture 4 & Tutorial 3)", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.8, color=PRIMARY, spaceBefore=2, spaceAfter=8))

    story.append(Paragraph("2.1 Why Do We Create Use Case Diagrams?", h2_style))
    story.append(Paragraph(
        "According to <b>Lecture 4 (Slide 26–28)</b>, use cases introduce a means of defining what a proposed system should do "
        "<b>from an external user's perspective</b> without getting bogged down in internal programming or database details. "
        "Key advantages highlighted in the lecture include:",
        body_style
    ))
    story.append(Paragraph("• <b>Defining System Scope:</b> The rectangular system boundary clearly separates what is inside the software system from external users and external services.", bullet_style))
    story.append(Paragraph("• <b>Contractual Agreement:</b> Provides a common visual language between technical developers and non-technical business clients.", bullet_style))
    story.append(Paragraph("• <b>Planning Development Iterations:</b> Project managers assign individual use cases to development sprints based on complexity and risk.", bullet_style))
    story.append(Paragraph("• <b>Validation & Walkthrough Testing:</b> Testers execute walkthroughs for each use case scenario to verify that user requirements are fulfilled.", bullet_style))

    story.append(Paragraph("2.2 Core UML Elements & Course Symbols", h2_style))
    story.append(Paragraph(
        "Lecture 4 and Tutorial 3 define four foundational building blocks for every use case diagram:",
        body_style
    ))

    uc_elements_data = [
        [Paragraph("Element", table_header_style), Paragraph("UML Notation", table_header_style), Paragraph("Definition & Course Rules", table_header_style)],
        [
            Paragraph("<b>Actor</b>", table_cell_bold),
            Paragraph("Stick figure (Human)<br/>or labeled box (System)", table_cell_style),
            Paragraph("Represents an external role interacting with the system. Not a specific person (e.g. 'Customer', not 'Ahmed'). Placed <b>outside</b> the system boundary.", table_cell_style)
        ],
        [
            Paragraph("<b>Use Case</b>", table_cell_bold),
            Paragraph("Horizontal Oval with verb-noun text", table_cell_style),
            Paragraph("A complete task, service, or goal that produces observable value for an actor (e.g., 'Place Order', 'Log In'). Placed <b>inside</b> the system boundary.", table_cell_style)
        ],
        [
            Paragraph("<b>System Boundary</b>", table_cell_bold),
            Paragraph("Solid rectangle around all use cases", table_cell_style),
            Paragraph("Defines the scope of the system or subsystem. Actors must be placed outside; use cases must be placed inside.", table_cell_style)
        ],
        [
            Paragraph("<b>Association Line</b>", table_cell_bold),
            Paragraph("Solid line (no arrows)", table_cell_style),
            Paragraph("Connects an actor to a usecase, indicating that the actor initiates or participates in the use case interaction.", table_cell_style)
        ]
    ]
    t_uc = Table(uc_elements_data, colWidths=[1.4 * inch, 1.8 * inch, 3.8 * inch])
    t_uc.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_uc)
    story.append(Spacer(1, 10))

    story.append(Paragraph("2.3 The Critical Relationship Distinction: «include» vs. «extend»", h2_style))
    story.append(Paragraph(
        "This is the most heavily examined concept in university tests and projects. "
        "As taught in <b>Lecture 4 (Slides 39–48)</b>:",
        body_style
    ))

    inc_ext_data = [
        [Paragraph("Feature", table_header_style), Paragraph("«include» (Inclusion)", table_header_style), Paragraph("«extend» (Extension)", table_header_style)],
        [
            Paragraph("<b>Purpose</b>", table_cell_bold),
            Paragraph("<b>Sharing common behavior</b> across multiple use cases to avoid duplication.", table_cell_style),
            Paragraph("<b>Adding optional or conditional behavior</b> to a base use case.", table_cell_style)
        ],
        [
            Paragraph("<b>Conditionality</b>", table_cell_bold),
            Paragraph("<b>Unconditional (Mandatory):</b> The included use case MUST always execute whenever the base use case runs.", table_cell_style),
            Paragraph("<b>Conditional (Optional):</b> The extending use case executes ONLY IF a specific condition holds.", table_cell_style)
        ],
        [
            Paragraph("<b>Arrow Direction</b>", table_cell_bold),
            Paragraph("Dashed arrow points <b>FROM Base TO Included</b><br/><code>[Base] ---«include»---> [Included]</code>", table_cell_style),
            Paragraph("Dashed arrow points <b>FROM Extension TO Base</b><br/><code>[Extension] ---«extend»---> [Base]</code>", table_cell_style)
        ],
        [
            Paragraph("<b>Course Example</b>", table_cell_bold),
            Paragraph("<code>Place Order ---«include»---> Make Payment</code><br/>(You cannot place an order without making a payment).", table_cell_style),
            Paragraph("<code>Apply Promo Code ---«extend»---> Place Order</code><br/>[Condition: Customer has a valid promo code].", table_cell_style)
        ]
    ]
    t_ie = Table(inc_ext_data, colWidths=[1.4 * inch, 2.8 * inch, 2.8 * inch])
    t_ie.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), SECONDARY),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_ie)
    story.append(Spacer(1, 8))

    story.append(Paragraph("2.4 Managing Diagram Complexity: The Package Technique", h2_style))
    story.append(Paragraph(
        "In <b>Lecture 4 (Slide 49–50)</b>, the lecturer notes: <i>\"Reduce the complexity of your use-case diagram by: "
        "1. redrawing it at a higher level of abstraction, and 2. splitting it up into smaller modules (packages).\"</i> "
        "In a real platform with 40+ requirements, drawing everything on one canvas creates a visual mess. "
        "Therefore, we create an <b>Overview Package Diagram (UC0)</b> showing major subsystems (Authentication, Browsing, Orders, Delivery, Admin), "
        "and then draw a clean dedicated diagram for each package (UC1 through UC7).",
        body_style
    ))

    story.append(Paragraph("2.5 Step-by-Step Guide: How to Create a Use Case Diagram on Your Own", h2_style))
    story.append(Paragraph("Follow this exact 6-step checklist whenever given an SRS description:", body_style))
    story.append(Paragraph("1. <b>Identify Actors:</b> Scan the SRS nouns for people or systems that trigger or receive actions (e.g., Customer, Vendor, Delivery Courier, Admin, Payment Gateway). Place human actors on the left and external systems on the right.", bullet_style))
    story.append(Paragraph("2. <b>Identify Use Cases:</b> Scan the functional requirements (FRs) for user-facing actions starting with a verb (e.g., \"Register\", \"Search Products\", \"Place Order\", \"Update Stock\"). Draw them as ovals.", bullet_style))
    story.append(Paragraph("3. <b>Draw System Boundary:</b> Draw a rectangle enclosing all use cases. Put your system name at the top. Ensure all actors remain outside.", bullet_style))
    story.append(Paragraph("4. <b>Connect Actors with Solid Lines:</b> Draw a plain solid line between each actor and the use cases they directly interact with. Never draw lines between two human actors!", bullet_style))
    story.append(Paragraph("5. <b>Factor Out Common Steps with «include»:</b> Look for steps that appear in multiple use cases (e.g., \"Verify Account via OTP\" used in both Register and Reset Password). Draw a dashed arrow pointing from base to included.", bullet_style))
    story.append(Paragraph("6. <b>Isolate Optional Steps with «extend»:</b> Look for conditional exceptions or optional bonuses (e.g., \"Apply Promo Code\" or \"Lock Account after 5 failures\"). Draw a dashed arrow pointing from the extension back to the base, with a condition in brackets <code>[condition]</code>.", bullet_style))
    story.append(Spacer(1, 15))

    # =========================================================================
    # CHAPTER 3: ACTIVITY DIAGRAMS
    # =========================================================================
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=1.5, color=PRIMARY, spaceBefore=6, spaceAfter=14))
    story.append(Paragraph("Chapter 3: Activity Diagrams (Lecture 4 & Tutorial 3)", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.8, color=PRIMARY, spaceBefore=2, spaceAfter=8))

    story.append(Paragraph("3.1 Why Do We Create Activity Diagrams?", h2_style))
    story.append(Paragraph(
        "While a Use Case Diagram shows <i>what</i> functions exist, it has a major limitation: <b>it cannot show order, time sequence, or algorithms</b> "
        "(Lecture 4 Slide 48: <i>\"There is no implication of ordering: time ordering is not shown in use-case diagrams\"</i>). "
        "We create Activity Diagrams because they model the <b>dynamic flow of control</b>—showing step-by-step sequential workflows, branching logic, "
        "and concurrent activities.",
        body_style
    ))

    story.append(Paragraph("3.2 Business Processes vs. Business Rules: The Essential Theory", h2_style))
    story.append(Paragraph(
        "<b>Lecture 4 (Slides 2–5)</b> emphasizes this core distinction:",
        body_style
    ))
    story.append(Paragraph("• <b>Business Process:</b> Defines <i>what is done</i> in a business, by <i>whom</i>, in <i>what order</i>, needing which resources, and with what consequences (e.g., placing an order, dispatching a courier, restocking shelves). Represented using UML Activity Diagrams.", bullet_style))
    story.append(Paragraph("• <b>Business Rule:</b> <i>Constrains how a business is run</i> and provides the basis for decision-making (e.g., \"lock account after 5 failed login attempts\", \"an order cannot be cancelled after dispatch\", \"loan duration is 2 weeks\"). In Activity Diagrams, business rules become the <b>guards on decision diamonds</b>.", bullet_style))

    story.append(Paragraph("3.3 Core UML Elements & Notations", h2_style))
    act_elements_data = [
        [Paragraph("Symbol", table_header_style), Paragraph("Visual Shape", table_header_style), Paragraph("Meaning & Rules from Course", table_header_style)],
        [
            Paragraph("<b>Initial Node</b>", table_cell_bold),
            Paragraph("Filled black circle (&bull;)", table_cell_style),
            Paragraph("Starting point of the workflow. Exactly one initial state per activity.", table_cell_style)
        ],
        [
            Paragraph("<b>Action State</b>", table_cell_bold),
            Paragraph("Rectangle with rounded corners", table_cell_style),
            Paragraph("An individual step or task performed by a user or computer (e.g., 'Validate Input').", table_cell_style)
        ],
        [
            Paragraph("<b>Control Flow</b>", table_cell_bold),
            Paragraph("Solid line with open arrowhead", table_cell_style),
            Paragraph("Shows transition from completion of one action to the commencement of the next.", table_cell_style)
        ],
        [
            Paragraph("<b>Decision Node</b>", table_cell_bold),
            Paragraph("Diamond shape (1 input, &ge; 2 outputs)", table_cell_style),
            Paragraph("Branches the flow based on a condition. Each outgoing line MUST have a Boolean guard in square brackets: <code>[yes]</code>, <code>[no]</code>.", table_cell_style)
        ],
        [
            Paragraph("<b>Merge Node</b>", table_cell_bold),
            Paragraph("Diamond shape (&ge; 2 inputs, 1 output)", table_cell_style),
            Paragraph("Brings mutually exclusive alternative paths back together into a single flow.", table_cell_style)
        ],
        [
            Paragraph("<b>Fork Bar</b>", table_cell_bold),
            Paragraph("Thick solid bar (1 input, &ge; 2 outputs)", table_cell_style),
            Paragraph("Splits control into two or more <b>concurrent (parallel)</b> activities executing at the same time.", table_cell_style)
        ],
        [
            Paragraph("<b>Join Bar</b>", table_cell_bold),
            Paragraph("Thick solid bar (&ge; 2 inputs, 1 output)", table_cell_style),
            Paragraph("Synchronizes concurrent flows. Control does not proceed until ALL parallel branches finish.", table_cell_style)
        ],
        [
            Paragraph("<b>Final Node</b>", table_cell_bold),
            Paragraph("Circle around filled circle (&odot;)", table_cell_style),
            Paragraph("Marks the termination point of the workflow. Multiple final states are allowed.", table_cell_style)
        ]
    ]
    t_act = Table(act_elements_data, colWidths=[1.3 * inch, 1.8 * inch, 3.9 * inch])
    t_act.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(t_act)
    story.append(Spacer(1, 8))

    story.append(Paragraph("3.4 Swimlanes (Partitions): Why Roles Matter", h2_style))
    story.append(Paragraph(
        "As taught in <b>Tutorial 3 (Slide 31–32)</b> and <b>Lecture 4 (Slide 19–22)</b>, when a workflow involves more than one role, "
        "we organize the diagram into vertical columnar <b>swimlanes</b>. "
        "Each column represents an actor or subsystem (e.g., <code>Customer</code>, <code>System</code>, <code>Vendor</code>, <code>Delivery Agent</code>). "
        "Placing an action inside a swimlane immediately clarifies <i>who is responsible for performing that specific task</i> and identifies "
        "where user interface screens will be required before prototyping (Lecture 4 Slide 23–25).",
        body_style
    ))

    story.append(Paragraph("3.5 Step-by-Step Guide: How to Create an Activity Diagram on Your Own", h2_style))
    story.append(Paragraph("1. <b>Pick One Significant Use Case:</b> Choose a core process (e.g., <i>Place Order & Checkout</i> or <i>Order Fulfilment</i>).", bullet_style))
    story.append(Paragraph("2. <b>Draw Swimlanes:</b> Draw vertical columns for each participant (e.g., User on the left, System in the center, External Service on the right).", bullet_style))
    story.append(Paragraph("3. <b>Place Initial Node:</b> Draw a black filled circle in the swimlane of the actor who initiates the action.", bullet_style))
    story.append(Paragraph("4. <b>Add Action States Chronologically:</b> Draw rounded rectangles for each step. As responsibility shifts, draw arrows crossing into the appropriate swimlane.", bullet_style))
    story.append(Paragraph("5. <b>Insert Decision Diamonds:</b> Wherever a choice or check occurs (e.g., \"Payment successful?\"), insert a diamond. Label every outgoing path with clear square-bracket guards: <code>[yes]</code> and <code>[no]</code>.", bullet_style))
    story.append(Paragraph("6. <b>Model Parallel Work with Fork/Join:</b> If two tasks happen concurrently (e.g., sending customer SMS notification while alerting the vendor store), draw a thick horizontal bar (Fork) splitting into two arrows, and reunite them with a Join bar.", bullet_style))
    story.append(Paragraph("7. <b>Terminate with Final State:</b> Place a bullseye circle at all process completion points.", bullet_style))
    story.append(Spacer(1, 15))

    # =========================================================================
    # CHAPTER 4: CLASS DIAGRAMS
    # =========================================================================
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=1.5, color=PRIMARY, spaceBefore=6, spaceAfter=14))
    story.append(Paragraph("Chapter 4: Class Diagrams (Lecture 5–6 & Tutorial 4–5)", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.8, color=PRIMARY, spaceBefore=2, spaceAfter=8))

    story.append(Paragraph("4.1 Why Do We Create Class Diagrams?", h2_style))
    story.append(Paragraph(
        "According to <b>Tutorial 4 & 5 (Slide 2–7)</b> and <b>Lecture 5–6</b>, a Class Diagram is the foundation of the <b>static structural view</b> "
        "in object-oriented software engineering. While use cases show goals and activity diagrams show workflows, the Class Diagram models "
        "<b>the actual software objects</b> that will exist in memory during runtime: their internal data (attributes), their executable code (methods), "
        "and their relationships.",
        body_style
    ))

    story.append(Paragraph("4.2 The Three Perspectives of a Class Diagram", h2_style))
    story.append(Paragraph("Tutorial 4/5 Slide 7 explains that class diagrams are created from three different viewpoints depending on project stage:", body_style))
    story.append(Paragraph("• <b>Conceptual Perspective:</b> Models real-world concepts and business vocabulary (early requirements phase).", bullet_style))
    story.append(Paragraph("• <b>Specification Perspective:</b> Models software types, contracts, public interfaces, and encapsulation without binding to specific programming syntax. <b>(This is the phase 1 university standard!)</b>", bullet_style))
    story.append(Paragraph("• <b>Implementation Perspective:</b> Models concrete programming classes ready to be compiled in Java, C#, or Python.", bullet_style))

    story.append(Paragraph("4.3 Class Box Anatomy & Visibility Rules", h2_style))
    story.append(Paragraph(
        "Every UML class box is divided into three stacked compartments (Tutorial 4/5 Slide 4–5):",
        body_style
    ))
    story.append(Paragraph("1. <b>Top Compartment (Class Name):</b> Centered, bold. Abstract classes are written in <i>italics</i>. Interfaces use <code>«interface»</code>.", bullet_style))
    story.append(Paragraph("2. <b>Middle Compartment (Attributes):</b> Syntax: <code>visibility name : type</code> (e.g., <code>- email : String</code>).", bullet_style))
    story.append(Paragraph("3. <b>Bottom Compartment (Operations / Methods):</b> Syntax: <code>visibility name(parameter : type) : returnType</code> (e.g., <code>+ calculateTotal() : double</code>).", bullet_style))
    story.append(Paragraph("• <b>Visibility Modifiers:</b> <code>+</code> Public (accessible anywhere), <code>-</code> Private (encapsulated within class), <code>#</code> Protected (accessible to subclasses).", bullet_style))

    story.append(Paragraph("4.4 Relationships Between Classes (The Complete Reference)", h2_style))
    story.append(Paragraph(
        "Tutorial 4/5 (Slides 8–14) defines six relationships. Understanding their visual arrows is essential for exams:",
        body_style
    ))

    rel_data = [
        [Paragraph("Relationship", table_header_style), Paragraph("Line & Arrowhead Notation", table_header_style), Paragraph("Meaning & Concrete Example", table_header_style)],
        [
            Paragraph("<b>Generalization /<br/>Inheritance</b>", table_cell_bold),
            Paragraph("Solid line with <b>hollow triangular arrowhead</b> pointing to parent", table_cell_style),
            Paragraph("<b>\"is-a\" relationship:</b> Child class inherits all attributes and methods of parent class.<br/><i>Example:</i> <code>Customer ---|> User</code>", table_cell_style)
        ],
        [
            Paragraph("<b>Composition</b>", table_cell_bold),
            Paragraph("Solid line with <b>filled black diamond</b> at whole end", table_cell_style),
            Paragraph("<b>Strong whole-part ownership:</b> Parts CANNOT exist without the whole. If the whole is destroyed, the parts are destroyed.<br/><i>Example:</i> <code>Order *---1 OrderItem</code> (If order is deleted, line items vanish).", table_cell_style)
        ],
        [
            Paragraph("<b>Aggregation</b>", table_cell_bold),
            Paragraph("Solid line with <b>hollow white diamond</b> at whole end", table_cell_style),
            Paragraph("<b>Weak whole-part relationship:</b> Parts CAN exist independently outside the whole.<br/><i>Example:</i> <code>Department <>--- Professor</code> (Professors still exist if department closes).", table_cell_style)
        ],
        [
            Paragraph("<b>Association</b>", table_cell_bold),
            Paragraph("Solid line with multiplicities (e.g. <code>1</code>, <code>0..*</code>)", table_cell_style),
            Paragraph("<b>Structural link:</b> Objects reference or communicate with each other.<br/><i>Example:</i> <code>Customer (1) --- places ---> (0..*) Order</code>", table_cell_style)
        ],
        [
            Paragraph("<b>Dependency</b>", table_cell_bold),
            Paragraph("<b>Dashed line</b> with open arrowhead", table_cell_style),
            Paragraph("<b>Temporary usage:</b> Class A depends on Class B as a method parameter or temporary service.<br/><i>Example:</i> <code>Payment ---> PaymentGateway</code>", table_cell_style)
        ],
        [
            Paragraph("<b>Realization</b>", table_cell_bold),
            Paragraph("<b>Dashed line with hollow triangle</b> pointing to interface", table_cell_style),
            Paragraph("<b>Interface implementation:</b> Class implements the contract defined by an interface.<br/><i>Example:</i> <code>PaymentService ---|> «interface» PaymentGateway</code>", table_cell_style)
        ]
    ]
    t_rel = Table(rel_data, colWidths=[1.4 * inch, 2.1 * inch, 3.5 * inch])
    t_rel.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), SECONDARY),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(t_rel)
    story.append(Spacer(1, 8))

    story.append(Paragraph("4.5 Step-by-Step Guide: How to Create a Class Diagram on Your Own", h2_style))
    story.append(Paragraph("1. <b>Noun Extraction (Lecture 5/6):</b> Read the SRS text. Highlight all nouns (e.g., User, Customer, Product, Category, Cart, Order, Payment). These are candidate classes.", bullet_style))
    story.append(Paragraph("2. <b>Filter Candidate Classes:</b> Discard nouns that are simple attributes (e.g., \"email\" is an attribute of User, not a separate class) or out-of-scope concepts.", bullet_style))
    story.append(Paragraph("3. <b>Define Attributes and Operations:</b> For each class, list private attributes (<code>-</code>) with types, and public methods (<code>+</code>) with return types.", bullet_style))
    story.append(Paragraph("4. <b>Identify Inheritance (is-a):</b> If multiple classes share identical attributes (e.g., Customer, Vendor, and Courier all have name, email, phone, and login), extract a superclass <code>User</code>.", bullet_style))
    story.append(Paragraph("5. <b>Identify Composition vs. Association:</b> Ask: <i>\"If the parent object is deleted, can the child object still exist?\"</i> If NO $\to$ Composition (filled diamond). If YES $\to$ Association.", bullet_style))
    story.append(Paragraph("6. <b>Add Multiplicities:</b> For every association, write the cardinality at each end: <code>1</code> (exactly one), <code>0..1</code> (zero or one), <code>0..*</code> or <code>*</code> (zero to many), <code>1..*</code> (one to many).", bullet_style))
    story.append(Spacer(1, 15))

    # =========================================================================
    # CHAPTER 5: DATABASE SPECIFICATIONS & ERD
    # =========================================================================
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=1.5, color=PRIMARY, spaceBefore=6, spaceAfter=14))
    story.append(Paragraph("Chapter 5: Database Specifications & Relational Modeling", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.8, color=PRIMARY, spaceBefore=2, spaceAfter=8))

    story.append(Paragraph("5.1 Why Do We Create Database Specifications?", h2_style))
    story.append(Paragraph(
        "Classes in a Class Diagram only exist while the application is running in computer memory (RAM). "
        "When the server restarts or the user logs off, that data would vanish! "
        "We create <b>Database Specifications and Relational Schemas (ERDs)</b> to provide a permanent, persistent, and crash-resilient "
        "storage layer that satisfies non-functional requirements such as ACID transactions, zero data loss (NFR-15), and sub-second query performance.",
        body_style
    ))

    story.append(Paragraph("5.2 How to Map Classes to Database Tables", h2_style))
    story.append(Paragraph(
        "Mapping from Object-Oriented design to a Relational Database follows direct rules:",
        body_style
    ))
    story.append(Paragraph("• <b>Class $\to$ Table:</b> Each concrete business class becomes a database table (e.g., class <code>Product</code> $\to$ table <code>products</code>).", bullet_style))
    story.append(Paragraph("• <b>Attribute $\to$ Column:</b> Class attributes become table columns with SQL data types (e.g., <code>String</code> $\to$ <code>VARCHAR</code>, <code>double</code> $\to$ <code>DECIMAL(10,2)</code>, <code>boolean</code> $\to$ <code>BOOLEAN</code>).", bullet_style))
    story.append(Paragraph("• <b>Primary Key (PK):</b> Every table must have a unique identifier column, typically an auto-incrementing integer (e.g., <code>user_id SERIAL PRIMARY KEY</code>).", bullet_style))
    story.append(Paragraph("• <b>1-to-Many Association $\to$ Foreign Key (FK):</b> The Foreign Key always goes on the <b>\"Many\"</b> side table referencing the Primary Key of the \"One\" side. Example: One Category has Many Products $\to$ <code>category_id</code> is placed inside the <code>products</code> table as an FK.", bullet_style))
    story.append(Paragraph("• <b>Many-to-Many Association $\to$ Junction / Linking Table:</b> In relational databases, a direct many-to-many relationship cannot exist cleanly. You must create an intermediary linking table with two Foreign Keys (e.g., <code>cart_items</code> linking <code>shopping_carts</code> and <code>products</code>).", bullet_style))

    story.append(Paragraph("5.3 Database Normalization: 1NF, 2NF, and 3NF Explained Simply", h2_style))
    norm_data = [
        [Paragraph("Normal Form", table_header_style), Paragraph("Rule to Satisfy", table_header_style), Paragraph("Why It Matters / Common Mistake", table_header_style)],
        [
            Paragraph("<b>First Normal Form<br/>(1NF)</b>", table_cell_bold),
            Paragraph("Every column must contain <b>atomic (indivisible) values</b>. No repeating groups or comma-separated lists.", table_cell_style),
            Paragraph("<i>Mistake:</i> Storing multiple items in one cell like <code>\"Apple, Milk, Bread\"</code>. <i>Fix:</i> Create an <code>order_items</code> table with one row per item.", table_cell_style)
        ],
        [
            Paragraph("<b>Second Normal Form<br/>(2NF)</b>", table_cell_bold),
            Paragraph("Must be in 1NF, and all non-key columns must depend on the <b>entire primary key</b> (no partial key dependencies).", table_cell_style),
            Paragraph("Relevant when a table has a composite key (two PK columns). Every column must describe the combination, not just half of it.", table_cell_style)
        ],
        [
            Paragraph("<b>Third Normal Form<br/>(3NF)</b>", table_cell_bold),
            Paragraph("Must be in 2NF, and there must be <b>no transitive dependencies</b> (non-key columns cannot depend on other non-key columns).", table_cell_style),
            Paragraph("<i>Mistake:</i> Putting customer address details directly inside the <code>orders</code> table. <i>Fix:</i> Move addresses to an <code>addresses</code> table and store only <code>address_id</code> in orders.", table_cell_style)
        ]
    ]
    t_norm = Table(norm_data, colWidths=[1.5 * inch, 2.5 * inch, 3.0 * inch])
    t_norm.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_norm)
    story.append(Spacer(1, 10))

    story.append(Paragraph("5.4 Step-by-Step Guide: How to Create Database Specifications on Your Own", h2_style))
    story.append(Paragraph("1. <b>Map Domain Classes:</b> Take the classes from your Class Diagram and create one table per class.", bullet_style))
    story.append(Paragraph("2. <b>Assign PKs:</b> Add a synthetic integer primary key (<code>[entity]_id</code>) to every table.", bullet_style))
    story.append(Paragraph("3. <b>Place Foreign Keys:</b> For every 1-to-many relationship, add the parent's PK as an FK column in the child table. For many-to-many, create a junction table.", bullet_style))
    story.append(Paragraph("4. <b>Define Constraints:</b> Mark columns as <code>NOT NULL</code>, <code>UNIQUE</code> (e.g. email, phone, promo code), and add <code>CHECK</code> constraints (e.g. <code>price >= 0</code>, <code>rating BETWEEN 1 AND 5</code>).", bullet_style))
    story.append(Paragraph("5. <b>Apply Security Rules (NFRs):</b> Store password hashes (<code>password_hash VARCHAR(255)</code>), never plain text. Never store credit card numbers (PCI DSS compliance).", bullet_style))
    story.append(Paragraph("6. <b>Add Performance Indexes:</b> Create B-Tree indexes on columns used frequently in <code>WHERE</code> clauses, searches, and foreign key joins to ensure response time < 2s (NFR-2).", bullet_style))
    story.append(Spacer(1, 15))

    # =========================================================================
    # CHAPTER 6: COMMON PITFALLS & EVALUATION CHECKLIST
    # =========================================================================
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=1.5, color=PRIMARY, spaceBefore=6, spaceAfter=14))
    story.append(Paragraph("Chapter 6: Common Pitfalls & University Evaluation Checklist", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.8, color=PRIMARY, spaceBefore=2, spaceAfter=8))

    story.append(Paragraph("6.1 Top 10 Student Mistakes to Avoid in Exams and Projects", h2_style))
    story.append(Paragraph("When professors and teaching assistants grade Phase 1 submissions, they look specifically for these common errors:", body_style))

    mistakes_data = [
        [Paragraph("#", table_header_style), Paragraph("Common Mistake", table_header_style), Paragraph("Correct Course Rule & Explanation", table_header_style)],
        [
            Paragraph("1", table_cell_bold),
            Paragraph("Reversing <code>«include»</code> arrow direction", table_cell_style),
            Paragraph("<b>Rule:</b> The arrow MUST point FROM base TO included (<code>Base ---> Included</code>), because the base depends on the included functionality.", table_cell_style)
        ],
        [
            Paragraph("2", table_cell_bold),
            Paragraph("Reversing <code>«extend»</code> arrow direction", table_cell_style),
            Paragraph("<b>Rule:</b> The arrow MUST point FROM extension TO base (<code>Extension ---> Base</code>), because the extension is an addition to the base.", table_cell_style)
        ],
        [
            Paragraph("3", table_cell_bold),
            Paragraph("Missing guards on decision diamonds in Activity Diagrams", table_cell_style),
            Paragraph("<b>Rule:</b> Every arrow exiting a decision diamond MUST have a mutually exclusive Boolean condition in square brackets (e.g., <code>[valid]</code>, <code>[invalid]</code>).", table_cell_style)
        ],
        [
            Paragraph("4", table_cell_bold),
            Paragraph("Drawing arrows between two human actors", table_cell_style),
            Paragraph("<b>Rule:</b> Actors never interact directly in a Use Case Diagram. They only connect to use cases inside the system boundary.", table_cell_style)
        ],
        [
            Paragraph("5", table_cell_bold),
            Paragraph("Confusing Composition and Aggregation", table_cell_style),
            Paragraph("<b>Rule:</b> Use filled diamond (Composition) ONLY when the part cannot survive without the whole (e.g. Order and OrderItem). Otherwise use association or aggregation.", table_cell_style)
        ],
        [
            Paragraph("6", table_cell_bold),
            Paragraph("Arrowhead on Composition/Aggregation pointing wrong way", table_cell_style),
            Paragraph("<b>Rule:</b> The diamond MUST always sit at the <b>WHOLE</b> end (container), never at the part end.", table_cell_style)
        ],
        [
            Paragraph("7", table_cell_bold),
            Paragraph("Trying to show time sequence in a Use Case Diagram", table_cell_style),
            Paragraph("<b>Rule:</b> Use Case Diagrams have NO time ordering. To show chronological sequence, use an <b>Activity Diagram</b>.", table_cell_style)
        ],
        [
            Paragraph("8", table_cell_bold),
            Paragraph("Missing multiplicities on Class Diagram associations", table_cell_style),
            Paragraph("<b>Rule:</b> Every association line should have cardinality numbers at both ends (e.g., <code>1</code> and <code>0..*</code>).", table_cell_style)
        ],
        [
            Paragraph("9", table_cell_bold),
            Paragraph("Mixing up Fork and Decision diamonds", table_cell_style),
            Paragraph("<b>Rule:</b> A Decision diamond chooses <b>ONE</b> path. A Fork bar executes <b>ALL</b> parallel paths simultaneously.", table_cell_style)
        ],
        [
            Paragraph("10", table_cell_bold),
            Paragraph("Storing plain text passwords or raw card CVVs in DB", table_cell_style),
            Paragraph("<b>Rule:</b> Violates NFR-6 and PCI DSS (NFR-7). Always store bcrypt password hashes and payment gateway transaction tokens.", table_cell_style)
        ]
    ]
    t_mistakes = Table(mistakes_data, colWidths=[0.4 * inch, 2.5 * inch, 4.1 * inch])
    t_mistakes.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ACCENT),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_WARN]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(t_mistakes)
    story.append(Spacer(1, 12))

    story.append(Paragraph("6.2 Self-Evaluation Checklist for Phase 1 Submissions", h2_style))
    story.append(Paragraph("Before submitting your project or sitting for your software engineering oral exam, verify each item:", body_style))
    story.append(Paragraph("[ ] <b>SRS Document:</b> Does it follow IEEE 830 with unambiguous FRs (\"The system shall...\") and measurable NFRs?", bullet_style))
    story.append(Paragraph("[ ] <b>Use Case Diagrams:</b> Is there an overview package diagram? Are actors outside and use cases inside the system boundary? Are include/extend arrows facing the correct way?", bullet_style))
    story.append(Paragraph("[ ] <b>Use Case Descriptions:</b> Are there formal written descriptions for main use cases with Preconditions, Postconditions, and numbered step flows?", bullet_style))
    story.append(Paragraph("[ ] <b>Activity Diagrams:</b> Do they feature clear swimlanes for each role? Does every decision diamond have bracketed guards <code>[condition]</code>? Are Fork/Join bars used for concurrency?", bullet_style))
    story.append(Paragraph("[ ] <b>Class Diagram:</b> Do classes show all 3 compartments (Name, Attributes with types, Operations with return types)? Are visibility signs (<code>+</code>, <code>-</code>, <code>#</code>) present? Are multiplicities defined?", bullet_style))
    story.append(Paragraph("[ ] <b>Database Specifications:</b> Is the schema in 3NF? Are Primary Keys and Foreign Keys designated? Is there an executable SQL script with indexes?", bullet_style))

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    print("PDF generated successfully at:", PDF_PATH)


if __name__ == "__main__":
    build_pdf()
