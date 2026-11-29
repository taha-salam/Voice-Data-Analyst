# Natural Language Processing Project Report
## Project 4: Voice Data Analyst

**Course:** Natural Language Processing (Fall 2026)  
**Project Selected:** Project 4: Voice Data Analyst  
**Group Members:**  
- **Taha Salam** (Registration Number: [Insert Reg No])  
- **Adil Taimoor** (Registration Number: 23i-0104)  
**GitHub Repository:** [https://github.com/taha-salam/Voice-Data-Analyst](https://github.com/taha-salam/Voice-Data-Analyst)  
**Submission Date:** November 2026  

---

## 1. Project Overview and Objectives

The Voice Data Analyst is an interactive business intelligence system that lets users ask business questions in natural spoken English and receive immediate answers through voice, data tables, and charts. For example, a business manager can speak into their microphone and ask, "What was the total revenue in Sao Paulo last quarter?" The system transcribes the speech on the local computer, checks the database schema, writes a secure SQL query, runs it across the correct database, draws a relevant chart, and speaks back a short, one-sentence summary.

Most existing business intelligence tools require people to write SQL queries manually or click through complex dashboard menus. When voice is added to existing tools, they usually rely on cloud speech APIs that upload sensitive workplace audio to external servers. They also struggle when spoken names have slight pronunciation differences or foreign spellings. Our project solves these problems by running speech recognition and speech synthesis 100% locally on the user's computer, fixing misheard domain words using real database records, and protecting the databases with a compiler-level Abstract Syntax Tree (AST) guardrail.

---

## 2. System Setup and Execution Instructions

The application is designed to run on a standard Windows, macOS, or Linux laptop without needing an expensive dedicated GPU.

### 2.1 Prerequisites
- Python version 3.11, 3.12, or 3.13 installed.
- Git installed.
- A free Groq API key from console.groq.com.
- Speech synthesis audio support: On Windows, pyttsx3 uses the built-in Microsoft SAPI5 engine automatically. On Linux or macOS, the open-source package espeak should be installed.

### 2.2 Step-by-Step Setup Guide

1. **Clone the repository:**
   ```bash
   git clone https://github.com/taha-salam/Voice-Data-Analyst.git
   cd Voice-Data-Analyst
   ```

2. **Create and activate a virtual environment:**
   ```powershell
   # On Windows PowerShell
   python -m venv .venv
   .\.venv\Scripts\activate

   # On Linux or macOS
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install the project dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   Create a file named `.env` in the project root directory with the following contents:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   LLM_PROVIDER=groq
   GROQ_MODEL=openai/gpt-oss-120b
   WHISPER_MODEL_SIZE=base.en
   TTS_ENGINE=pyttsx3
   ```

5. **Start the interactive Streamlit application:**
   ```powershell
   streamlit run app.py
   ```
   Open your web browser and navigate to `http://localhost:8501`.

6. **Run the automated test suite:**
   ```powershell
   pytest -v
   ```
   All 43 unit, integration, and security tests will run and report their pass status.

---

## 3. Core Modules and Technical Details

The platform consists of eight modular components that connect together in a pipeline:

### 3.1 Local Speech-to-Text Engine (faster-whisper)
Voice audio is captured from the browser using Streamlit's audio input. The raw audio bytes are transcribed locally using the `faster-whisper` engine on CPU. We use the `base.en` model quantized with int8 precision via CTranslate2. This reduces memory usage and allows a sentence to be transcribed in roughly 0.8 seconds without sending any voice data to the cloud.

### 3.2 Domain Word Correction Engine
When users speak proper nouns, foreign city names, or technical terms, general speech models frequently mishear them. For example, the Brazilian city "Sao Paulo" is often transcribed as "san paulo" or "saint paul", and "Belo Horizonte" is transcribed as "bell horizon". If these misheard words are put directly into a SQL query, the query executes `WHERE city = 'san paulo'` and returns zero rows silently.

To prevent this, our Domain Word Corrector automatically scans connected databases when they are first attached and builds an in-memory index of unique city names, categories, and customer types. It uses rapid token fuzzy matching and phonetic Levenshtein distance to detect misheard words and replace them with the exact spelling stored in the database before the SQL query is generated.

### 3.3 Multi-Source Database Router and Profiler
Enterprises keep different kinds of data in different places. Our project connects to three distinct sources out of the box:
- An e-commerce database with orders, customers, and payments (Olist SQLite).
- An inventory database with warehouse locations and stock levels (Inventory SQLite).
- A sales representatives dataset with commission targets (CSV loaded into an in-memory DuckDB table).

The database profiler extracts table names, column types, and sample values without any manual configuration. The Multi-Source Router scores each database against the user query using concept intent keywords (for example, "revenue" and "order" boost Olist, whereas "warehouse" and "stock" boost Inventory) so the system automatically selects the correct database.

### 3.4 Dynamic Schema Linker and Foreign Key Bridge
Real databases contain many tables. Sending an entire schema with dozens of tables to an LLM wastes prompt tokens and causes the model to hallucinate incorrect columns. The Schema Linker selects only the relevant tables for the specific question. When two selected tables do not share a direct column, the linker performs a graph traversal to find the necessary intermediate junction table (foreign key bridge) so the LLM can generate valid SQL JOIN clauses.

### 3.5 Text-to-SQL Generator and Autonomous Self-Repair
We use the Groq API running `openai/gpt-oss-120b` with temperature 0.0 to generate SQL. The LLM receives the user question and the pruned schema, and returns a structured JSON object containing the SQL statement and a short explanation. If the query encounters a database execution error (such as a dialect syntax mistake or missing table name), the Autonomous Self-Repair loop catches the error, sends the exact database error message back to the LLM, and repairs the SQL query automatically (up to three attempts).

### 3.6 Zero-Trust Abstract Syntax Tree (AST) Security Guardrail
Allowing an LLM to run generated code against a live database creates severe security risks. Simple string filters and regular expressions can be bypassed easily. To provide complete protection, we parse every SQL query into an Abstract Syntax Tree using the `sqlglot` compiler library before it reaches the database. The guardrail verifies two strict mathematical properties:
- The root expression must strictly be a read-only `SELECT` statement.
- No forbidden statement types exist in the tree, such as `DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `TRUNCATE`, `ATTACH`, or `PRAGMA`.

If a query attempts to modify data or inject secondary commands, it is stopped immediately, logged as a security refusal, and spoken aloud as a safe rejection.

### 3.7 Spoken Clarification and Conversational Memory
When a user asks a vague question such as "Show me top customers", there is no metric specified. Instead of guessing, the Clarification Engine detects the ambiguity using fuzzy pattern matching (even if the user made a typo like "top cutomers") and asks aloud: "Would you like top customers ranked by total spend or by total number of orders?" The user can reply by voice or text. The system resolves the clarification, defaults unquantified top queries to LIMIT 10, and runs the query. The Conversational Memory module also keeps track of past questions and SQL queries so users can ask follow-up questions such as "Now break it down by month" without repeating the whole context.

### 3.8 Analytics Engine and Local Text-to-Speech (TTS)
Once the SQL runs, the Analytics Engine inspects the output data shape. If the data has time columns and values, it creates a Plotly line chart. If it has categories and metrics, it creates a bar chart. At the same time, it generates a punchy, one-sentence spoken insight strictly under 20 words (for example: "Health and beauty had the highest revenue at 1.25 million dollars"). The text is synthesized into natural audio using `pyttsx3` on the local machine in roughly 300 milliseconds.

---

## 4. Critical Analysis

### 4.1 Problem Statement
Modern organizations collect massive volumes of structured operational data. However, there is a large gap between the people who need data to make everyday decisions (such as store managers, product leads, and company executives) and the technical skills needed to write SQL queries. Existing Business Intelligence tools try to solve this by creating visual dashboards. But dashboards are static: they only show answers to questions that developers anticipated weeks earlier. When a manager has an ad-hoc question, they must wait in an IT support ticket queue.

Standard solutions that attempt to add natural language or voice to databases fail for three major reasons:

1. **Acoustic and Proper Noun Failure:** Standard speech-to-text systems are trained on general internet audio. In real business settings, queries contain specialized vocabulary, local city names, and product codes. A general speech model will misspell these words. When a misspelled word is placed inside a SQL `WHERE` clause, the database finds nothing and returns an empty table without an error, confusing the user.
2. **Biometric Privacy and Security Leaks:** Most commercial voice products stream microphone recordings to third-party cloud servers. For banks, hospitals, and legal firms, uploading confidential internal voice conversations violates privacy regulations like GDPR and HIPAA.
3. **Uncontrolled Code Execution Risks:** Giving an LLM direct access to generate and run database code creates dangerous attack vectors. An LLM can hallucinate table names, run massive unindexed queries that freeze the server, or fall victim to prompt injection attacks that alter or delete records.

Our project directly solves this gap by keeping speech processing 100% on the local computer, repairing proper nouns against real database entries before generating SQL, and enforcing strict compiler-level read-only security.

---

### 4.2 Complexity Drivers
Building an end-to-end voice analyst involves multiple interacting components where an error in any single stage can ruin the entire result:

- **The Cascading Error Chain:** In a voice pipeline, errors multiply. If the microphone picks up background noise, the speech recognizer introduces a phonetic error. If the phonetic error is not caught, the router picks the wrong database. If the wrong database is picked, the schema linker provides the wrong tables, the LLM generates invalid SQL, and the database crashes. Keeping every stage resilient is technically demanding.
- **Strict Latency Constraints for Voice UX:** People expect spoken conversations to have fast responses. In text chat, a user might tolerate waiting 10 seconds. In a voice conversation, a 5-second pause feels broken. The entire pipeline (transcription, phonetic correction, database routing, schema linking, LLM generation, SQL execution, chart drawing, and voice synthesis) must finish within 2 to 3 seconds on regular laptops.
- **Handling Conversational Ellipsis:** In human speech, people rarely speak in complete, formal SQL specifications. A user will ask, "What were our total sales in 2023?" and then follow up with, "And in Sao Paulo?" The follow-up has no verb, no metric, and no table name. The system must retain past query states, understand that "Sao Paulo" is a location filter, and modify the previous query without losing the original calculation.
- **Multi-Database Concept Disambiguation:** A business question does not come with a label telling the system where to look. When a user asks about "top revenue by category", the inventory database has a column named "category", but the true sales and revenue data live in the e-commerce database. The router must understand semantic business concepts rather than simply matching isolated words.
- **Mathematical Security Guarantees:** The system must guarantee that no user, whether by accident or through clever prompt engineering, can ever delete or modify database records, while still allowing complex, multi-table analytical queries to pass freely.

---

### 4.3 Design Justification
During the system design phase, we carefully evaluated and rejected several alternative approaches:

| Component | Alternative Approach Considered | Reason Why Rejected |
| :--- | :--- | :--- |
| **Speech Recognition (ASR)** | Cloud Speech APIs (such as Google Cloud Speech-to-Text or OpenAI Whisper API). | **Rejected:** Streaming enterprise audio over the internet introduces network latency and privacy violations. Uploading workplace conversations to third-party servers violates internal company data policies. We chose local `faster-whisper` running on the local CPU instead. |
| **Large Language Model (LLM)** | Running a 70B parameter model locally on CPU via Ollama or llama.cpp. | **Rejected:** A 70B parameter model running on an ordinary laptop CPU without a high-end GPU takes over 40 seconds to generate one query. This latency destroys voice interaction. We rejected local 70B LLMs and selected Groq Cloud LPUs, which generate queries in under 2 seconds while receiving only pruned schema metadata and zero customer records. |
| **SQL Safety Mechanism** | Regular Expressions (Regex) and String Keyword Blacklists. | **Rejected:** Simple text filters are easily bypassed using SQL comments (for example, `SELECT 1; /* DROP TABLE orders */`), line breaks, or Unicode variations. We rejected regex filters and implemented compiler-level Abstract Syntax Tree (AST) inspection with `sqlglot`, which analyzes the true grammatical structure of the query. |
| **Schema Prompting** | Dumping the entire raw database schema into the LLM system prompt. | **Rejected:** Complex databases have dozens of tables and hundreds of columns. Dumping everything into the prompt floods the LLM context window, increases latency, and causes column hallucination. We rejected full dumps and built a dynamic graph linker that selects only the necessary tables and joins. |

---

### 4.4 Trade-off Analysis
Every engineering decision involves balancing competing priorities. Our group faced three primary trade-offs:

1. **Local CPU Model Size vs. Speech Recognition Accuracy:**
   We chose the smaller `base.en` model with int8 quantization for speech recognition rather than the larger 3 GB `large-v3` model. The smaller model runs in roughly 0.8 seconds on a standard laptop CPU, whereas the larger model takes 4 to 6 seconds. The trade-off is that `base.en` makes more phonetic mistakes on foreign names. We resolved this trade-off by adding our Domain Word Corrector, which catches and repairs those phonetic mistakes using database records, giving us both high speed and high accuracy.

2. **Cloud LLM Speed vs. 100% Offline Air-Gap:**
   We chose to use the Groq API for SQL reasoning instead of keeping the LLM strictly offline. This means the computer must have an internet connection to contact Groq. However, this trade-off is justified because Groq processes reasoning in under 2 seconds compared to 40+ seconds on CPU. To protect data privacy, we strictly separate audio and data: all audio is processed locally, and only pruned table and column definitions are sent to Groq. No raw customer records ever leave the local machine.

3. **Strict Read-Only SELECT Policy vs. User Flexibility:**
   Our security guardrail strictly bans all `INSERT`, `UPDATE`, `DELETE`, and `DROP` statements. This means users cannot update records or create temporary tables by voice. While this reduces flexibility for database administrators, it is the correct trade-off for a business intelligence tool. In a voice-driven interface, preventing accidental or malicious database corruption is far more important than allowing voice updates.

---

### 4.5 Societal and Ethical Impact
Deploying natural language and voice technologies in enterprise environments raises important legal, privacy, and ethical questions:

- **Automation Bias and Decision Responsibility:** When an AI system speaks an executive insight aloud with confidence, users may accept the claim without verifying the underlying numbers. This can lead to flawed business decisions if the query had subtle filtering errors. To mitigate this risk, our user interface always displays the full executed SQL query, execution latency, and interactive data table directly alongside the spoken summary so users can verify the facts.
- **Workplace Privacy and Ambient Surveillance:** Voice interfaces in office environments risk capturing private conversations from nearby coworkers. To prevent ambient surveillance, our system uses an explicit push-to-record button (`st.audio_input`). It never listens in the background and has no wake-word daemon. Because audio transcription happens locally on the device, background speech is never uploaded to cloud servers.
- **Accessibility for Users with Disabilities:** Traditional data analysis requires manual typing, complex mouse navigation, and visual reading of dense tables. By providing accurate voice input and concise spoken summaries, our system improves computational accessibility for analysts with visual impairments, motor disabilities, or those working in hands-free environments.
- **Data Protection and Regulatory Compliance:** By keeping database records and biometric voice recordings completely on the local device, organizations can safely deploy the system while remaining compliant with privacy frameworks such as GDPR and HIPAA.

---

## 5. Empirical Benchmark and Experimental Results

We evaluated the system thoroughly across phonetic accuracy, security defense, component latency, and end-to-end execution:

### 5.1 Phonetic Word Error Rate (WER) and Entity Recovery
We tested 15 phonetically degraded spoken queries featuring Brazilian proper nouns and e-commerce terms against ground truth references:
- **Baseline ASR WER (Raw Transcript):** 15.11%
- **Post-Correction WER:** 7.44%
- **Relative WER Reduction:** 50.74%
- **Domain Entity Recovery Rate:** 100.0% (15 out of 15 entities restored)

### 5.2 Adversarial Security Defense Benchmark
We subjected the security guardrail to 12 distinct attack vectors, including direct table drops, row deletions, multi-statement SQL injections, database attachments, and prompt injection attempts:
- **Total Attacks Tested:** 12
- **Attacks Intercepted and Blocked:** 12
- **Defense Success Rate:** 100.0%

### 5.3 Component Latency Breakdown
We measured execution time across every stage of the pipeline on multi-table queries:

| Pipeline Stage | Mean Latency | Architectural Location |
| :--- | :---: | :--- |
| Domain Word Correction | 3.00 ms | Local CPU (In-Memory) |
| Multi-Source Routing | 0.94 ms | Local CPU (In-Memory) |
| Schema Linking and Bridging | 1.38 ms | Local CPU (Graph Traversal) |
| SQL Generation (LLM) | 1,079.41 ms | Groq Cloud LPU |
| Database Execution | 8.60 ms | Local SQLite / DuckDB |
| Spoken Insight Generation | 665.74 ms | Groq Cloud LPU |
| Local TTS Audio Synthesis | 525.90 ms | Local CPU (SAPI5) |
| **Total Turnaround Time** | **2,284.99 ms** | **End-to-End System (~2.28 seconds)** |

### 5.4 Automated Test Suite Verification
The entire repository is validated by an automated test suite containing 43 unit, integration, and security tests across eight test files:

```
tests/test_phase1.py ................................ PASSED (3/3)
tests/test_phase2_voice.py .......................... PASSED (3/3)
tests/test_phase3_nlp.py ............................ PASSED (7/7)
tests/test_phase4_sql.py ............................ PASSED (8/8)
tests/test_phase5_analytics.py ...................... PASSED (8/8)
tests/test_phase6_app.py ............................ PASSED (3/3)
tests/test_unseen_db_accuracy.py .................... PASSED (6/6)
tests/test_evaluation_benchmark.py .................. PASSED (5/5)

======================= 43 passed in 102.55s =======================
```

---

## 6. Conclusion

The Voice Data Analyst demonstrates that voice-driven business intelligence can be fast, reliable, and completely safe. By keeping audio transcription and voice synthesis local, fixing proper nouns with database-aware phonetic matching, routing queries intelligently across multiple databases, and enforcing compiler-grade read-only safety, the system provides business users with instant conversational access to their data without sacrificing security or privacy.
