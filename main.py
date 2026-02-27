from fastapi import FastAPI, File, UploadFile, Form, HTTPException, BackgroundTasks
import os
import uuid

from crewai import Crew, Process
from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from task import analyze_financial_document, investment_analysis, risk_assessment, verification

app = FastAPI(title="Financial Document Analyzer")

def run_crew(query: str, file_path: str="data/sample.pdf"):
    """To run the whole crew"""
    financial_crew = Crew(
        agents=[verifier, financial_analyst, investment_advisor, risk_assessor],
        tasks=[verification, analyze_financial_document, investment_analysis, risk_assessment],
        process=Process.sequential,
        verbose=True
    )
    
    result = financial_crew.kickoff(inputs={'query': query, 'file_path': file_path})
    return result

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running"}

@app.post("/analyze")
async def analyze_document_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights")
):
    """Analyze financial document and provide comprehensive investment recommendations"""
    
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"
    
    try:
        os.makedirs("data", exist_ok=True)
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        if query=="" or query is None:
            query = "Analyze this financial document for investment insights"
            
        # Synchronous execution
        response = run_crew(query=query.strip(), file_path=file_path)
        
        return {
            "status": "success",
            "query": query,
            "analysis": str(response),
            "file_processed": file.filename
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing financial document: {str(e)}")
    
    finally:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass

# Phase 3: Bonus Implementations
# Concurrency & Database Persistence Outline
# We use a memory dict as a mock database. In production, we'd persist this state mapping job_id to a Database row (e.g., PostgreSQL).
job_results = {}

def background_analysis_task(job_id: str, query: str, file_path: str):
    try:
        response = run_crew(query=query, file_path=file_path)
        # In an actual DB, this would be an UPDATE query using SQLAlchemy
        job_results[job_id] = {"status": "completed", "result": str(response)}
    except Exception as e:
        job_results[job_id] = {"status": "failed", "error": str(e)}
    finally:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass

@app.post("/analyze/async")
async def analyze_document_async_endpoint(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights")
):
    """Queue financial document for background analysis"""
    job_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{job_id}.pdf"
    
    os.makedirs("data", exist_ok=True)
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
        
    # In an actual database, this would be an INSERT query
    job_results[job_id] = {"status": "processing"}
    background_tasks.add_task(background_analysis_task, job_id, query, file_path)
    
    return {"job_id": job_id, "status": "processing", "message": "Check /analyze/status/{job_id} for results"}

@app.get("/analyze/status/{job_id}")
async def get_analysis_status(job_id: str):
    """Query the SQLite/PostgreSQL Database or memory dict for the processing outcome."""
    if job_id not in job_results:
        raise HTTPException(status_code=404, detail="Job not found")
    return job_results[job_id]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000)