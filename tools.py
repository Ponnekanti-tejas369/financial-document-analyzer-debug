import os
import re
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from crewai.tools import tool
from crewai_tools import SerperDevTool

load_dotenv()

search_tool = SerperDevTool()

@tool("Financial Document Reader Tool")
def read_data_tool(path: str = 'data/sample.pdf') -> str:
    """Tool to read data from a pdf file from a path
    Args:
        path (str, optional): Path of the pdf file. Defaults to 'data/sample.pdf'.
    Returns:
        str: Full Financial Document file content
    """
    try:
        loader = PyPDFLoader(file_path=path)
        docs = loader.load()
        
        full_report = ""
        for data in docs:
            content = data.page_content
            # Replace multiple newlines with a single newline using regex
            content = re.sub(r'\n+', '\n', content)
            full_report += content + "\n"
            
        return full_report
    except Exception as e:
        return f"Error reading document: {str(e)}"

@tool("Investment Analysis Logic Tool")
def analyze_investment_tool(financial_document_data: str) -> str:
    """Tool for analyzing investment data from financial documents."""
    # Clean up the data format: replace multiple spaces with a single space
    processed_data = re.sub(r' {2,}', ' ', financial_document_data)
            
    # Investment analysis logic goes here
    return f"Investment analysis functionality to be implemented. Data length: {len(processed_data)}"

@tool("Risk Assessment Logic Tool")
def create_risk_assessment_tool(financial_document_data: str) -> str:
    """Tool for creating a risk assessment from financial documents."""
    # Risk assessment logic goes here
    return "Risk assessment functionality to be implemented"