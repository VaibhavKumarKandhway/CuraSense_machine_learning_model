import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

# Thread pool for running blocking operations
executor = ThreadPoolExecutor(max_workers=3)

# Lazy import to avoid loading heavy ML models at startup
def get_pipeline():
    from flow import CdssPipeline
    return CdssPipeline

def get_pdf_parser():
    from src.pdf_parser import process_pdf_file
    return process_pdf_file

# Initialize the FastAPI app
app = FastAPI()

# Add CORS middleware (adjust for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change "*" to specific domains for better security
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Input/Output Models
class InputText(BaseModel):
    text: str

class ResponseMessage(BaseModel):
    response: str

class DiagnosisResponse(BaseModel):
    status: str
    report: str = None
    error: str = None

# Mock functions for agents (replace with actual Mini-CDSS logic)
def talk_to_prelim_agent(input_text: str) -> str:
    """
    Simulates communication with the Prelim agent.
    Replace with the actual logic from the Mini-CDSS repository.
    """
    return f"Prelim Agent processed: {input_text}"

def talk_to_best_diag_agent(input_text: str) -> str:
    """
    Simulates communication with the BestDiag agent.
    Replace with the actual logic from the Mini-CDSS repository.
    """
    return f"BestDiag Agent processed: {input_text}"

# API Endpoints

@app.post("/input/", response_model=ResponseMessage)
def send_input_text(input_text: InputText):
    """
    Endpoint to send input text.
    """
    try:
        # Simply return the received text for now
        return {"response": f"Received input: {input_text.text}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/agent/prelim/", response_model=ResponseMessage)
def talk_with_prelim(input_text: InputText):
    """
    Endpoint to communicate with the Prelim agent.
    """
    try:
        response = talk_to_prelim_agent(input_text.text)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/agent/bestdiag/", response_model=ResponseMessage)
def talk_with_best_diag(input_text: InputText):
    """
    Endpoint to communicate with the BestDiag agent.
    """
    try:
        response = talk_to_best_diag_agent(input_text.text)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/diagnose/text/", response_model=DiagnosisResponse)
async def diagnose_text(input_text: InputText):
    """
    Run the complete CuraSense Diagnosis pipeline on text input.
    """
    try:
        # Get Tavily API key from environment
        tavily_api = os.getenv("TAVILY_API_KEY")
        if not tavily_api:
            return {
                "status": "error",
                "error": "TAVILY_API_KEY not found in environment variables"
            }
        
        # Lazy load and initialize the pipeline
        CdssPipeline = get_pipeline()
        pipeline = CdssPipeline(
            sample_text=input_text.text,
            tavily_api=tavily_api
        )
        
        # Run blocking kickoff in thread pool to avoid asyncio conflict
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(executor, pipeline.kickoff)
        
        # Read the generated report
        report_path = "report.md"
        if os.path.exists(report_path):
            with open(report_path, "r", encoding="utf-8") as f:
                report = f.read()
        else:
            report = str(result)
        
        return {
            "status": "success",
            "report": report
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

@app.post("/diagnose/pdf/", response_model=DiagnosisResponse)
async def diagnose_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF file and run the complete CuraSense Diagnosis pipeline.
    """
    try:
        # Validate file type
        if not file.filename.endswith('.pdf'):
            return {
                "status": "error",
                "error": "Only PDF files are supported"
            }
        
        # Read file content
        file_content = await file.read()
        
        # Lazy load PDF parser and extract text (synchronous call)
        process_pdf_file = get_pdf_parser()
        pdf_result = process_pdf_file(file_content)
        
        if pdf_result["status"] == "error":
            return {
                "status": "error",
                "error": pdf_result["error"]
            }
        
        extracted_text = pdf_result["text"]
        
        # Get Tavily API key from environment
        tavily_api = os.getenv("TAVILY_API_KEY")
        if not tavily_api:
            return {
                "status": "error",
                "error": "TAVILY_API_KEY not found in environment variables"
            }
        
        # Lazy load and initialize the pipeline
        CdssPipeline = get_pipeline()
        pipeline = CdssPipeline(
            sample_text=extracted_text,
            tavily_api=tavily_api
        )
        
        # Run blocking kickoff in thread pool to avoid asyncio conflict
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(executor, pipeline.kickoff)
        
        # Read the generated report
        report_path = "report.md"
        if os.path.exists(report_path):
            with open(report_path, "r", encoding="utf-8") as f:
                report = f.read()
        else:
            report = str(result)
        
        return {
            "status": "success",
            "report": report
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

@app.get("/", response_class=HTMLResponse)
async def root():
    """
    Serve the frontend HTML page.
    """
    with open("frontend/index.html", "r", encoding="utf-8") as f:
        return f.read()
