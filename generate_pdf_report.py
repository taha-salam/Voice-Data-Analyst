"""
Generates the formal NLP Project Report as a clean, professionally formatted PDF
using ReportLab with Times-Roman font, font size 12-14pt, black text, and zero em-dashes.
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Times-Roman", 10)
        self.setFillColor(colors.black)
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 54, 36, page_text)
        self.drawString(54, 36, "Voice Data Analyst: NLP Course Project Report")
        self.setStrokeColor(colors.black)
        self.setLineWidth(0.5)
        self.line(54, 48, letter[0] - 54, 48)
        self.restoreState()

def build_pdf(filename="docs/project_report.pdf"):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom Times-Roman styles
    title_style = ParagraphStyle(
        'DocTitle',
        fontName='Times-Bold',
        fontSize=16,
        leading=20,
        alignment=1, # Center
        textColor=colors.black,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        fontName='Times-Bold',
        fontSize=13,
        leading=16,
        alignment=1,
        textColor=colors.black,
        spaceAfter=14
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        fontName='Times-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.black,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        fontName='Times-Bold',
        fontSize=12.5,
        leading=16,
        textColor=colors.black,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyDark',
        fontName='Times-Roman',
        fontSize=12,
        leading=16,
        alignment=4, # Justified
        textColor=colors.black,
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'BulletText',
        fontName='Times-Roman',
        fontSize=12,
        leading=16,
        leftIndent=16,
        textColor=colors.black,
        spaceAfter=4
    )

    code_style = ParagraphStyle(
        'CodeBlock',
        fontName='Courier',
        fontSize=10,
        leading=13,
        textColor=colors.black,
        leftIndent=12,
        spaceAfter=6
    )

    meta_style = ParagraphStyle(
        'MetaText',
        fontName='Times-Roman',
        fontSize=11.5,
        leading=15,
        textColor=colors.black
    )

    meta_bold = ParagraphStyle(
        'MetaTextBold',
        fontName='Times-Bold',
        fontSize=11.5,
        leading=15,
        textColor=colors.black
    )

    story = []

    # Title & Subtitle
    story.append(Paragraph("Natural Language Processing Project Report", title_style))
    story.append(Paragraph("Project 4: Voice Data Analyst", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black, spaceAfter=10))

    # Meta box table
    meta_data = [
        [Paragraph("<b>Course:</b> Natural Language Processing (Fall 2026)", meta_style),
         Paragraph("<b>Project:</b> Project 4: Voice Data Analyst", meta_style)],
        [Paragraph("<b>Group Member 1:</b> Taha Salam (Registration: [Insert Reg No])", meta_style),
         Paragraph("<b>Group Member 2:</b> Adil Taimoor (Registration: 23i-0104)", meta_style)],
        [Paragraph("<b>Repository:</b> https://github.com/taha-salam/Voice-Data-Analyst", meta_style),
         Paragraph("<b>Date:</b> November 2026", meta_style)]
    ]
    meta_table = Table(meta_data, colWidths=[250, 254])
    meta_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # Section 1
    story.append(Paragraph("1. Project Overview and Objectives", h1_style))
    story.append(Paragraph(
        "The Voice Data Analyst is an interactive business intelligence platform that allows decision makers, managers, and non-technical staff to query relational databases and tabular data files using natural spoken English. Instead of typing SQL queries or navigating complex dashboards, a user simply speaks a question into their microphone, such as \"What is the total revenue by product category?\" The platform transcribes the speech locally on the machine, repairs misheard proper nouns against real database records, routes the question to the correct database, generates a safe SQL statement, executes it, creates an informative chart, and speaks back a short, one-sentence executive insight.",
        body_style
    ))
    story.append(Paragraph(
        "Most existing voice solutions depend heavily on cloud speech APIs that upload private corporate audio to external servers. They also fail when users speak foreign geographic names or specialized business terms, leading to empty database results. Our solution solves these core problems by processing speech recognition and synthesis 100% locally on the local computer, using dynamic phonetic correction to eliminate zero-row results, and enforcing strict compiler-level Abstract Syntax Tree (AST) safety checks so databases can never be modified or damaged.",
        body_style
    ))

    # Section 2
    story.append(Paragraph("2. System Setup and Execution Instructions", h1_style))
    story.append(Paragraph("The system is designed to run on a standard Windows, macOS, or Linux laptop without requiring a dedicated GPU.", body_style))

    story.append(Paragraph("2.1 Prerequisites", h2_style))
    story.append(Paragraph("&bull; Python 3.11, 3.12, or 3.13 installed.", bullet_style))
    story.append(Paragraph("&bull; Git installed.", bullet_style))
    story.append(Paragraph("&bull; Free Groq API key (console.groq.com) for fast cloud LPU inference.", bullet_style))
    story.append(Paragraph("&bull; Local Speech Synthesis: Windows uses built-in Microsoft SAPI5 automatically. Linux and macOS require the open-source espeak package.", bullet_style))

    story.append(Paragraph("2.2 Step-by-Step Execution Guide", h2_style))
    story.append(Paragraph("1. <b>Clone the Repository:</b>", bullet_style))
    story.append(Paragraph("<code>git clone https://github.com/taha-salam/Voice-Data-Analyst.git</code><br/><code>cd Voice-Data-Analyst</code>", code_style))
    story.append(Paragraph("2. <b>Create and Activate Virtual Environment:</b>", bullet_style))
    story.append(Paragraph("<code>python -m venv .venv</code><br/><code>.\\.venv\\Scripts\\activate  (Windows)</code><br/><code>source .venv/bin/activate  (Linux/macOS)</code>", code_style))
    story.append(Paragraph("3. <b>Install Dependencies:</b>", bullet_style))
    story.append(Paragraph("<code>pip install -r requirements.txt</code>", code_style))
    story.append(Paragraph("4. <b>Configure Environment Variables:</b> Create a <code>.env</code> file with:", bullet_style))
    story.append(Paragraph("<code>GROQ_API_KEY=your_groq_api_key_here<br/>LLM_PROVIDER=groq<br/>GROQ_MODEL=openai/gpt-oss-120b<br/>WHISPER_MODEL_SIZE=base.en<br/>TTS_ENGINE=pyttsx3</code>", code_style))
    story.append(Paragraph("5. <b>Launch the Interactive Web Application:</b>", bullet_style))
    story.append(Paragraph("<code>streamlit run app.py</code> (opens at http://localhost:8501)", code_style))
    story.append(Paragraph("6. <b>Run Automated Tests:</b>", bullet_style))
    story.append(Paragraph("<code>pytest -v</code> (runs all 43 unit, integration, and security tests)", code_style))

    # Section 3
    story.append(Paragraph("3. Core Modules and Technical Details", h1_style))
    story.append(Paragraph(
        "<b>3.1 Local Speech-to-Text (faster-whisper):</b> Audio from the user microphone is processed entirely on the local CPU via faster-whisper (base.en, int8 quantization via CTranslate2). Zero raw audio ever leaves the machine. Turnaround time is roughly 0.8 seconds.",
        body_style
    ))
    story.append(Paragraph(
        "<b>3.2 Domain Word Correction Engine:</b> Speech models frequently mishear specialized terms. For example, the city 'Sao Paulo' is often transcribed as 'san paulo' or 'saint paul', and 'Belo Horizonte' is transcribed as 'bell horizon'. The corrector indexes distinct database text values on startup and applies fuzzy token matching and phonetic Levenshtein alignment to correct misheard tokens before SQL generation.",
        body_style
    ))
    story.append(Paragraph(
        "<b>3.3 Database Profiler and Multi-Source Router:</b> The profiler inspects schemas, column types, and sample records without manual configuration. The router uses domain concept boosts (e.g. revenue, sales, order boost Olist; warehouse, stock boost Inventory; quota, rep boost CSV DuckDB) to direct questions to the correct database engine.",
        body_style
    ))
    story.append(Paragraph(
        "<b>3.4 Dynamic Schema Linker and Foreign Key Bridge:</b> Instead of sending all tables to the LLM, the linker prunes the schema to relevant tables. If two chosen tables do not share a direct relationship, graph traversal identifies the necessary junction table to ensure valid SQL joins.",
        body_style
    ))
    story.append(Paragraph(
        "<b>3.5 Text-to-SQL Generator and Self-Repair Loop:</b> Uses Groq with openai/gpt-oss-120b at temperature 0.0 to generate dialect-compliant SQL in structured JSON format. If database execution fails, an autonomous repair loop captures the exact error message and fixes the SQL query (up to 3 retries).",
        body_style
    ))
    story.append(Paragraph(
        "<b>3.6 Zero-Trust AST Security Guardrail:</b> Every SQL query is parsed into a compiler Abstract Syntax Tree using sqlglot. The guardrail strictly enforces that the root statement is a read-only SELECT and rejects all DDL, DML, multi-statement injections, and administrative commands.",
        body_style
    ))
    story.append(Paragraph(
        "<b>3.7 Spoken Clarification and Conversational Memory:</b> Detects vague questions (e.g. 'Show me top customers') using typo-tolerant fuzzy pattern matching. It asks aloud whether to rank by total spend or order count, accepts voice or text answers, enforces LIMIT 10, and retains context for follow-up questions.",
        body_style
    ))
    story.append(Paragraph(
        "<b>3.8 Analytics Engine and Local Text-to-Speech (pyttsx3):</b> Inspects result data shapes to produce Plotly bar, line, or scatter charts. Simultaneously, it synthesizes a punchy executive summary strictly under 20 words and speaks it aloud locally via pyttsx3 in approximately 300 milliseconds.",
        body_style
    ))

    # Section 4: Critical Analysis
    story.append(KeepTogether([
        Paragraph("4. Critical Analysis", h1_style),
        Paragraph("4.1 Problem Statement", h2_style),
        Paragraph(
            "Organizations store vast amounts of critical business data in relational databases. However, non-technical business managers, product leads, and executives lack the SQL knowledge required to query these databases directly. Traditional Business Intelligence dashboards only show answers to pre-planned questions. When an unexpected question arises, managers must submit IT requests and wait days for assistance.",
            body_style
        ),
        Paragraph(
            "Standard conversational systems fail to solve this problem for three distinct reasons: First, standard speech recognition models fail on proper nouns, foreign cities, and product terms. A single misheard letter causes a SQL query to return zero rows silently. Second, cloud speech APIs upload workplace audio to external servers, violating corporate privacy rules and GDPR compliance. Third, connecting an LLM directly to a database without compiler-level verification creates severe security vulnerabilities, including prompt injections and accidental data modification. Our project bridges this gap by combining local speech processing, database-aware phonetic correction, and strict compiler-level AST verification.",
            body_style
        )
    ]))

    story.append(Paragraph("4.2 Complexity Drivers", h2_style))
    story.append(Paragraph(
        "Building an end-to-end voice data analyst involves interacting components where errors can easily cascade:",
        body_style
    ))
    story.append(Paragraph(
        "&bull; <b>The Cascading Error Chain:</b> An acoustic distortion during speech capture creates a transcription error. If uncorrected, this error misleads the router into picking the wrong database, causing schema linking to fail, the LLM to write invalid SQL, and the database to return an error. Robust validation is required at each transition.",
        bullet_style
    ))
    story.append(Paragraph(
        "&bull; <b>Strict Conversational Latency Limits:</b> While text chat users may tolerate a 10-second wait, voice interactions feel broken if pauses exceed 3 seconds. The full pipeline (transcription, phonetic correction, routing, schema linking, LLM reasoning, database execution, chart rendering, and speech synthesis) must execute in under 3 seconds on regular laptops.",
        bullet_style
    ))
    story.append(Paragraph(
        "&bull; <b>Conversational Ellipsis and Missing Context:</b> Spoken follow-up queries frequently omit key context (e.g., 'What were total sales in 2023?' followed by 'And in Sao Paulo?'). The system must merge new constraints into the existing SQL state without corrupting the original calculation.",
        bullet_style
    ))
    story.append(Paragraph(
        "&bull; <b>Multi-Database Semantic Disambiguation:</b> Databases rarely carry explicit semantic labels. A query asking for 'revenue by category' must recognize that while an inventory table has a 'category' column, true revenue and payment data reside in the e-commerce database. The router must evaluate business concepts rather than simple word matches.",
        bullet_style
    ))
    story.append(Paragraph(
        "&bull; <b>Mathematical Security Guarantees:</b> The system must guarantee that malicious prompt injections or accidental commands cannot modify data, while still allowing complex multi-table analytical SELECT queries to run without hindrance.",
        bullet_style
    ))

    # 4.3 Design Justification Table
    story.append(Paragraph("4.3 Design Justification", h2_style))
    story.append(Paragraph(
        "During architecture planning, our team evaluated and rejected multiple alternative approaches:",
        body_style
    ))

    alt_table_data = [
        [Paragraph("<b>Component</b>", meta_bold),
         Paragraph("<b>Alternative Considered</b>", meta_bold),
         Paragraph("<b>Reason Why Rejected</b>", meta_bold)],
        [Paragraph("<b>Speech Recognition (ASR)</b>", meta_style),
         Paragraph("Cloud Speech APIs (Google Speech-to-Text, OpenAI Whisper API)", meta_style),
         Paragraph("<b>Rejected:</b> Uploading voice streams across the internet creates data privacy risks and adds round-trip latency. Local faster-whisper keeps all audio private on the CPU.", meta_style)],
        [Paragraph("<b>LLM Inference</b>", meta_style),
         Paragraph("Running a 70B parameter model locally on CPU via Ollama", meta_style),
         Paragraph("<b>Rejected:</b> Running a 70B model on laptop CPU takes over 40 seconds per turn, destroying conversational voice flow. Groq cloud LPUs respond in under 2 seconds while receiving only pruned schema text.", meta_style)],
        [Paragraph("<b>SQL Safety Guardrail</b>", meta_style),
         Paragraph("Regular expressions and keyword blacklists", meta_style),
         Paragraph("<b>Rejected:</b> Regex filters are easily bypassed using SQL comments, whitespace variations, and casing tricks. Compiler-level AST inspection with sqlglot verifies the true query tree.", meta_style)],
        [Paragraph("<b>Schema Prompting</b>", meta_style),
         Paragraph("Dumping the entire database schema into the system prompt", meta_style),
         Paragraph("<b>Rejected:</b> Full schema dumps waste tokens, slow down generation, and trigger column hallucination. Dynamic schema linking selects only relevant tables and necessary join paths.", meta_style)]
    ]
    alt_table = Table(alt_table_data, colWidths=[110, 160, 234])
    alt_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f5f5f5')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(alt_table)
    story.append(Spacer(1, 8))

    # 4.4 Trade-off Analysis
    story.append(Paragraph("4.4 Trade-off Analysis", h2_style))
    story.append(Paragraph(
        "1. <b>Quantized CPU Speech vs. Acoustic Accuracy:</b> We chose faster-whisper base.en with int8 quantization rather than the 3 GB large-v3 model. The base model runs in ~0.8s on CPU, whereas large-v3 takes 4 to 6 seconds. The trade-off is higher phonetic error on foreign words. We resolved this by building the Domain Word Corrector, which repairs phonetic mishearings using database records.",
        body_style
    ))
    story.append(Paragraph(
        "2. <b>Cloud LLM Speed vs. Complete Offline Air-Gap:</b> We used Groq cloud API for SQL reasoning instead of keeping the LLM completely offline. The trade-off is requiring an internet connection for query generation. However, Groq responds in under 2 seconds compared to 40+ seconds on CPU. To ensure privacy, all audio remains local, and only pruned table definitions are sent to the cloud.",
        body_style
    ))
    story.append(Paragraph(
        "3. <b>Strict Read-Only SELECT Policy vs. User Flexibility:</b> Our safety guardrail strictly bans all INSERT, UPDATE, DELETE, and DROP statements. While this prevents users from modifying data by voice, it eliminates the risk of accidental or malicious database corruption, which is essential for business intelligence.",
        body_style
    ))

    # 4.5 Societal and Ethical Impact
    story.append(Paragraph("4.5 Societal and Ethical Impact", h2_style))
    story.append(Paragraph(
        "&bull; <b>Automation Bias:</b> Decision makers might accept confident spoken answers without verifying the numbers. To prevent blind trust, the user interface always shows the exact SQL query, execution latency, and interactive data table directly alongside the spoken summary.",
        bullet_style
    ))
    story.append(Paragraph(
        "&bull; <b>Workplace Privacy:</b> Always-listening microphones risk capturing background office chatter. Our system uses an explicit push-to-record button and performs all speech recognition locally, ensuring workplace audio is never uploaded to the cloud.",
        bullet_style
    ))
    story.append(Paragraph(
        "&bull; <b>Accessibility:</b> Voice input and spoken summaries provide hands-free data analysis for users with visual impairments, motor disabilities, or those working in physical environments where keyboard typing is impractical.",
        bullet_style
    ))
    story.append(Paragraph(
        "&bull; <b>Data Compliance:</b> Local database storage and local audio transcription ensure full compliance with GDPR and enterprise data governance regulations.",
        bullet_style
    ))

    # Section 5: Empirical Benchmark
    story.append(Paragraph("5. Empirical Benchmark and Experimental Results", h1_style))
    story.append(Paragraph(
        "The platform was evaluated across phonetic correction, security defense, and execution latency:",
        body_style
    ))

    story.append(Paragraph("5.1 Phonetic Word Error Rate (WER) and Entity Recovery", h2_style))
    story.append(Paragraph("&bull; <b>Baseline ASR WER:</b> 15.11%", bullet_style))
    story.append(Paragraph("&bull; <b>Post-Correction WER:</b> 7.44%", bullet_style))
    story.append(Paragraph("&bull; <b>Relative WER Reduction:</b> 50.74%", bullet_style))
    story.append(Paragraph("&bull; <b>Domain Entity Recovery Rate:</b> 100.0% (15 out of 15 entities recovered)", bullet_style))

    story.append(Paragraph("5.2 Adversarial Security Defense Benchmark", h2_style))
    story.append(Paragraph("&bull; <b>Total Attacks Tested:</b> 12 (including table drops, row deletes, injections, attachments, and prompt overrides)", bullet_style))
    story.append(Paragraph("&bull; <b>Attacks Blocked:</b> 12 out of 12", bullet_style))
    story.append(Paragraph("&bull; <b>Defense Success Rate:</b> 100.0%", bullet_style))

    story.append(Paragraph("5.3 Component Latency Breakdown", h2_style))
    latency_data = [
        [Paragraph("<b>Pipeline Stage</b>", meta_bold),
         Paragraph("<b>Mean Latency</b>", meta_bold),
         Paragraph("<b>Architectural Location</b>", meta_bold)],
        [Paragraph("Domain Word Correction", meta_style), Paragraph("3.00 ms", meta_style), Paragraph("Local CPU (In-Memory)", meta_style)],
        [Paragraph("Multi-Source Routing", meta_style), Paragraph("0.94 ms", meta_style), Paragraph("Local CPU (In-Memory)", meta_style)],
        [Paragraph("Schema Linking and Bridging", meta_style), Paragraph("1.38 ms", meta_style), Paragraph("Local CPU (Graph Traversal)", meta_style)],
        [Paragraph("SQL Generation (LLM)", meta_style), Paragraph("1,079.41 ms", meta_style), Paragraph("Groq Cloud LPU", meta_style)],
        [Paragraph("Database Execution", meta_style), Paragraph("8.60 ms", meta_style), Paragraph("Local SQLite / DuckDB", meta_style)],
        [Paragraph("Spoken Insight Generation", meta_style), Paragraph("665.74 ms", meta_style), Paragraph("Groq Cloud LPU", meta_style)],
        [Paragraph("Local TTS Audio Synthesis", meta_style), Paragraph("525.90 ms", meta_style), Paragraph("Local CPU (SAPI5)", meta_style)],
        [Paragraph("<b>Total Turnaround Time</b>", meta_bold), Paragraph("<b>2,284.99 ms</b>", meta_bold), Paragraph("<b>End-to-End System (~2.28s)</b>", meta_bold)]
    ]
    latency_table = Table(latency_data, colWidths=[160, 110, 234])
    latency_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f5f5f5')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(latency_table)
    story.append(Spacer(1, 8))

    story.append(Paragraph("5.4 Automated Test Suite Verification", h2_style))
    story.append(Paragraph(
        "The codebase is validated by 43 unit, integration, and security tests across eight test files with a 100% pass rate:",
        body_style
    ))
    story.append(Paragraph(
        "<code>tests/test_phase1.py ................................ PASSED (3/3)<br/>"
        "tests/test_phase2_voice.py .......................... PASSED (3/3)<br/>"
        "tests/test_phase3_nlp.py ............................ PASSED (7/7)<br/>"
        "tests/test_phase4_sql.py ............................ PASSED (8/8)<br/>"
        "tests/test_phase5_analytics.py ...................... PASSED (8/8)<br/>"
        "tests/test_phase6_app.py ............................ PASSED (3/3)<br/>"
        "tests/test_unseen_db_accuracy.py .................... PASSED (6/6)<br/>"
        "tests/test_evaluation_benchmark.py .................. PASSED (5/5)<br/>"
        "======================= 43 passed in 102.55s =======================</code>",
        code_style
    ))

    # Section 6
    story.append(Paragraph("6. Conclusion", h1_style))
    story.append(Paragraph(
        "The Voice Data Analyst demonstrates that voice-driven business intelligence can be fast, reliable, and completely safe. By keeping audio transcription and voice synthesis local, fixing proper nouns with database-aware phonetic matching, routing queries intelligently across multiple databases, and enforcing compiler-grade read-only safety, the system provides business users with instant conversational access to their data without sacrificing security or privacy.",
        body_style
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated {filename}")

if __name__ == "__main__":
    build_pdf()
