# Financial Document Analyzer

A robust and reliable CrewAI-backed financial document analysis system powered by FastAPI.

## Setup and Usage Instructions

### 1. Prerequisites
- Python 3.9+
- pip (Python package manager)

### 2. Installation
Clone the repository and install the required dependencies:
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the root directory. To securely configure the app without leaking keys:
1. Ensure `.env` is listed in your `.gitignore` to prevent secret leakage.
2. Open the `.env` file and configure your API keys. Do not commit this file to version control.
```env
# Google Gemini API Key
GEMINI_API_KEY=your_gemini_api_key_here

# Serper API Key for search tools
SERPER_API_KEY=your_serper_key_here
```

### 4. Boot Up the Server
Run the FastAPI application locally using Uvicorn:
```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```
Once booted, the API documentation (Swagger UI) will be interactively available at `http://127.0.0.1:8000/docs`.

---

## API Documentation

The server exposes endpoints to analyze financial documents using our AI crew.

### `/analyze` - Synchronous Processing
**Method:** `POST`
**Description:** Analyzes a financial document (PDF) and provides comprehensive investment recommendations synchronously.

**Request Form Data:**
- `file` (File, required): The PDF document to analyze.
- `query` (String, optional): Custom instructions for the analysis. Defaults to "Analyze this financial document for investment insights".

**Example cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/analyze" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_document.pdf" \
  -F "query=Extract key financial metrics and provide a risk assessment."
```

**JSON Response (Success):**
```json
{
  "status": "success",
  "query": "Extract key financial metrics and provide a risk assessment.",
  "analysis": "... detailed analysis by the financial crew ...",
  "file_processed": "your_document.pdf"
}
```

### `/analyze/async` - Asynchronous Processing
**Method:** `POST`
**Description:** Queues financial document for background analysis. This prevents timeouts on large files by offloading the processing to a background task and immediately returning a `job_id`.

**Request Form Data:**
- `file` (File, required): The PDF document.
- `query` (String, optional): Instructions.

**JSON Response:**
```json
{
  "job_id": "uuid-string-here",
  "status": "processing",
  "message": "Check /analyze/status/{job_id} for results"
}
```

### `/analyze/status/{job_id}` - Polling Job Status
**Method:** `GET`
**Description:** Check the status of the background analysis task utilizing the `job_id`.

**JSON Response:**
```json
{
  "status": "completed",
  "result": "... detailed analysis ...",
  "error": null
}
```

---

## Bugs Found and How We Fixed Them

This section details the bugs found across the `CrewAI`-backed analysis pipeline during early development and how they were squashed to make the system production-ready.

### 1. Deterministic Code Fixes

- **Namespace Collisions**:
  * **Issue**: `main.py` imported `analyze_financial_document` from `task.py` and defined a FastAPI endpoint with the exact same name, overshadowing the task.
  * **Fix**: Renamed the FastAPI endpoint to `analyze_document_endpoint` to avoid shadowing the task import.

- **LLM Instantiation Issues**:
  * **Issue**: `llm = llm` in `agents.py` mapped to nothing and threw an error upon execution.
  * **Fix**: Imported and appropriately configured the llm via Langchain (e.g. `ChatOpenAI`). Added the environment loading logic with `python-dotenv` so that the model runs flawlessly.

- **Infinite Loops parsing content**:
  * **Issue**: Custom string-cleaning loops using `while "\n\n" in content:` were un-pythonic, causing CPU spikes and infinite loops on edge cases.
  * **Fix**: Replaced with explicit Regex pattern patching `re.sub(r'\n+', '\n', content)` and `re.sub(r' {2,}', ' ', content)`.

- **Missing Imports & Tool Decorator Errors**:
  * **Issue**: Encountered a missing `Pdf` module exception. Also, agent tools were not correctly instantiated using the required formatting.
  * **Fix**: Switched to `PyPDFLoader` from `langchain_community.document_loaders` for robust PDF ingestion and refactored the classes into functional functions wrapped neatly with the `@tool("Tool Name")` CrewAI decorator.

- **Crew Orchestration Malfunctions**:
  * **Issue**: Only the `financial_analyst` was processing just a single task, completely bypassing the other agents in our array.
  * **Fix**: Integrated `verifier`, `financial_analyst`, `investment_advisor`, and `risk_assessor` agents explicitly into the `main.py` crew scope. Defined a `Process.sequential` lineup relying on `verification`, `analyze_financial_document`, `investment_analysis`, and `risk_assessment` tasks dynamically.

### 2. Prompt Engineering and Agent Hallucinations

- **Grounded Analysis (Anti-Hallucination)**: 
  * **Flaw**: Agents were initially making up financial statements out of thin air if the data was not directly apparent.
  * **Fix**: Overhauled the task descriptions and agent behaviors in `agents.py` and `task.py`. Instructed all agents explicitly to rely **strictly** on the extracted PDF facts. Added instructions blocking the generation of fake URLs, imaginary numbers, and hallucinated metrics.
- **Professional Persona Prompting**: 
  * **Flaw**: The provided backstory resulted in overly chaotic agent output logic.
  * **Fix**: Imposed an analytical, precise, and Fiduciary mindset appropriate for a Senior Analyst and Compliance Verifier in their prompt configurations. This yielded professional, rigorous compliance outputs.
