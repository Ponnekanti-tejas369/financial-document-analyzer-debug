from crewai import Task

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import search_tool, read_data_tool

verification = Task(
    description="Carefully read the provided document ({file_path}) and determine if it is a genuine financial report.\n\
Look for indicators such as balance sheets, income statements, cash flow figures, or financial disclosures.\n\
Do not hallucinate or guess. Base your conclusion strictly on the text.",
    expected_output="A brief, professional confirmation stating whether the document is a financial report, with 1-2 sentences justifying the decision based on specific content found in the text.",
    agent=verifier,
    tools=[read_data_tool],
    async_execution=False
)

analyze_financial_document = Task(
    description="Analyze the verified financial document focusing strictly on the user's query: {query}. The document is located at: {file_path}.\n\
Extract key financial metrics, performance indicators, and factual statements.\n\
Do not include any fabricated data, speculative market risks, or fake URLs. Ensure tone is objective and professional.",
    expected_output="A structured, analytical report containing:\n\
- Executive Summary of the document\n\
- Key Financial Metrics (extracted directly from text)\n\
- Direct answers to the user's query based ONLY on facts in the document.",
    agent=financial_analyst,
    tools=[read_data_tool, search_tool],
    async_execution=False,
)

investment_analysis = Task(
    description="Review the objective financial analysis provided and formulate conservative, data-driven investment recommendations.\n\
Address the user's query: {query} if applicable based on the document at {file_path}, grounding all advice in the actual financial health of the analyzed entity.\n\
Avoid endorsing speculative assets or providing advice unsupported by the document.",
    expected_output="A professional investment advisory report detailing:\n\
- Realistic, data-backed investment strategies\n\
- Rationale based on the provided financial metrics\n\
- Appropriate caveats regarding market conditions.",
    agent=investment_advisor,
    async_execution=False,
)

risk_assessment = Task(
    description="Conduct a thorough risk assessment based strictly on the financial document at {file_path} and the formulated investment analysis.\n\
Identify specific financial, operational, or market risks explicitly mentioned or implied by the financial data.\n\
Address the user's query: {query} while maintaining a grounded, non-alarmist perspective.",
    expected_output="A comprehensive risk assessment outlining:\n\
- Identified risk factors from the document\n\
- Nuanced evaluation of potential downsides\n\
- Professional risk mitigation suggestions.",
    agent=risk_assessor,
    async_execution=False,
)