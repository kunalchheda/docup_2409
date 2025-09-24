from fastapi import FastAPI, APIRouter, File, UploadFile, HTTPException, Form, Depends
from fastapi.responses import JSONResponse, HTMLResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import json
import shutil
import aiofiles
from tinydb import TinyDB, Query
import asyncio
import tempfile
import re

# Text extraction imports (mock implementations)
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None
    
try:
    import docx
except ImportError:
    docx = None
    
try:
    import pandas as pd
except ImportError:
    pd = None
    
try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Create data directory structure
DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# TinyDB setup
db_path = DATA_DIR / "metadata.json"
db = TinyDB(db_path)

# Create the main app
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Industries list
INDUSTRIES = [
    "Agriculture and Agribusiness",
    "Automotive and Transportation",
    "Aerospace and Defense",
    "Banking and Financial Services",
    "Biotechnology and Pharmaceuticals",
    "Chemical Industry",
    "Construction and Real Estate",
    "Consumer Goods",
    "Education",
    "Energy and Utilities",
    "Entertainment and Media",
    "Fashion and Apparel",
    "Healthcare and Wellness",
    "Hospitality and Tourism",
    "Industrial Manufacturing",
    "Information Technology and Software",
    "Legal and Professional Services",
    "Luxury Goods and Services",
    "Manufacturing and Industrial Equipment",
    "Media and Telecommunications",
    "Mining and Natural Resources",
    "Nonprofit and Social Enterprises",
    "Retail",
    "Science and Research",
    "Technology and Electronics",
    "Transportation and Logistics",
    "Retail and Consumer Services",
    "Sustainability and Green Energy",
    "Security and Safety",
    "Technology and Innovation"
]

SUPPORTED_EXTENSIONS = {
    '.pdf', '.txt', '.docx', '.pptx', '.msg', '.html', '.xlsx', '.csv'
}

# Pydantic Models
class SIDInit(BaseModel):
    sid: str
    
    @validator('sid')
    def validate_sid(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('SID cannot be empty')
        if len(v) > 50:
            raise ValueError('SID cannot be longer than 50 characters')
        return v.strip()

class ClientCreate(BaseModel):
    eci: str
    client_name: str
    industry: str
    
    @validator('eci')
    def validate_eci(cls, v):
        if not v.isdigit() or len(v) != 10:
            raise ValueError('ECI must be a 10-digit numeric string')
        return v
    
    @validator('industry')
    def validate_industry(cls, v):
        if v not in INDUSTRIES:
            raise ValueError(f'Industry must be one of: {", ".join(INDUSTRIES)}')
        return v

class GenerateRequest(BaseModel):
    sources: List[str] = ['documents']  # ['documents', 'news', 'earnings_calls']
    types: List[str] = ['company', 'financial']  # ['company', 'financial']
    email_to: Optional[str] = None

class FeedbackSubmission(BaseModel):
    sid: str
    eci: str
    output_id: str
    feedback_text: str
    
    @validator('feedback_text')
    def validate_feedback(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Feedback text cannot be empty')
        if len(v) > 5000:
            raise ValueError('Feedback text cannot exceed 5000 characters')
        return v.strip()

class EmailSending(BaseModel):
    sid: str
    eci: str
    output_id: str
    recipient_email: str
    
    @validator('recipient_email')
    def validate_email(cls, v):
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, v):
            raise ValueError('Invalid email format')
        return v.lower()

class FeedbackRequest(BaseModel):
    feedback: str

class EmailRequest(BaseModel):
    to: str
    cc: Optional[List[str]] = []
    include_files: bool = True

# Helper functions
def get_sid_path(sid: str) -> Path:
    """Get the path for a SID directory"""
    return DATA_DIR / f"SID_{sid}"

def get_eci_path(sid: str, eci: str) -> Path:
    """Get the path for an ECI directory"""
    return get_sid_path(sid) / f"ECI_{eci}"

def create_directory_structure(sid: str, eci: str):
    """Create directory structure for SID/ECI"""
    eci_path = get_eci_path(sid, eci)
    (eci_path / "uploads").mkdir(parents=True, exist_ok=True)
    (eci_path / "outputs").mkdir(parents=True, exist_ok=True)
    (eci_path / "jobs").mkdir(parents=True, exist_ok=True)
    (eci_path / "datasources").mkdir(parents=True, exist_ok=True)
    return eci_path

async def extract_text_from_file(file_path: Path, original_name: str) -> str:
    """Extract text from various file formats - Mock implementation"""
    try:
        extension = Path(original_name).suffix.lower()
        
        if extension == '.txt':
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                return await f.read()
        elif extension == '.pdf':
            # Mock PDF extraction
            return f"[EXTRACTED TEXT FROM {original_name}]\n\nThis is mock extracted text from the PDF document. In a real implementation, this would contain the actual PDF content extracted using PyPDF2 or similar libraries. The document contains information about financial performance, company overview, market analysis, and strategic initiatives."
        elif extension == '.docx':
            # Mock DOCX extraction
            return f"[EXTRACTED TEXT FROM {original_name}]\n\nThis is mock extracted text from the DOCX document. The document contains detailed company information, financial statements, business strategies, and market positioning data."
        elif extension == '.html':
            # Mock HTML extraction
            return f"[EXTRACTED TEXT FROM {original_name}]\n\nThis is mock extracted text from the HTML document. The content includes web-based information about the company, its services, and financial data."
        elif extension == '.csv':
            # Mock CSV extraction
            return f"[EXTRACTED TEXT FROM {original_name}]\n\nThis is mock extracted structured data from the CSV file. The file contains tabular data with financial metrics, performance indicators, and analytical insights."
        else:
            return f"[EXTRACTED TEXT FROM {original_name}]\n\nMock extracted content from {extension} file. Contains relevant business and financial information."
    except Exception as e:
        logging.error(f"Error extracting text from {file_path}: {e}")
        return f"Error extracting text from {original_name}: {str(e)}"

def generate_mock_summary(client_name: str, industry: str, summary_type: str, extracted_texts: List[str]) -> str:
    """Generate mock company or financial overview"""
    if summary_type == 'company':
        return f"""**Company Overview: {client_name}**

**Industry:** {industry}

**Executive Summary:**
{client_name} is a leading organization in the {industry} sector, demonstrating strong market presence and strategic positioning. The company has established itself as an innovative player with a focus on sustainable growth and operational excellence.

**Key Business Areas:**
- Core Operations: Primary business activities centered around {industry.lower()} services and solutions
- Market Position: Strong competitive positioning with expanding market share
- Geographic Presence: Strategic locations enabling effective market coverage
- Innovation Focus: Continuous investment in research and development

**Strategic Initiatives:**
- Digital transformation initiatives to enhance operational efficiency
- Sustainability programs aligned with industry best practices
- Strategic partnerships and collaborations for market expansion
- Customer-centric approach driving service excellence

**Competitive Advantages:**
- Strong brand reputation and market recognition
- Experienced leadership team with deep industry expertise
- Robust operational infrastructure and technological capabilities
- Committed workforce focused on delivering value to stakeholders

**Future Outlook:**
The company is well-positioned for continued growth, with strategic plans focusing on market expansion, operational optimization, and innovation-driven development in the {industry.lower()} sector.

*[Generated from {len(extracted_texts)} uploaded document(s)]*"""
    
    else:  # financial
        return f"""**Financial Overview: {client_name}**

**Financial Highlights:**
Based on the analysis of uploaded documents, {client_name} demonstrates solid financial performance with key indicators showing positive trends across multiple metrics.

**Revenue Performance:**
- Strong revenue growth trajectory with diversified income streams
- Consistent performance across different business segments
- Market expansion contributing to revenue enhancement
- Strategic pricing initiatives supporting margin improvement

**Profitability Analysis:**
- Healthy profit margins indicating operational efficiency
- Cost management strategies yielding positive results
- Investment in growth initiatives balanced with profitability focus
- Strong return on investment across key business areas

**Financial Position:**
- Robust balance sheet with strong asset base
- Appropriate capital structure supporting business operations
- Adequate liquidity position for operational and strategic needs
- Sound financial management practices and controls

**Cash Flow Management:**
- Positive operating cash flow generation
- Strategic investment in growth opportunities
- Disciplined approach to capital allocation
- Strong working capital management

**Risk Management:**
- Comprehensive risk assessment and mitigation strategies
- Diversified revenue sources reducing concentration risk
- Appropriate financial reserves and contingency planning
- Regular monitoring of key financial metrics and indicators

**Financial Outlook:**
The financial position supports continued investment in growth opportunities while maintaining operational stability and shareholder value creation.

*[Generated from {len(extracted_texts)} uploaded document(s)]*"""

def generate_mock_datasource_html(client_name: str, industry: str, datasource_type: str) -> str:
    """Generate mock HTML content for datasources"""
    if datasource_type == 'news':
        return f"""
        <div class="datasource-content">
            <h2>News Sources for {client_name}</h2>
            <div class="news-items">
                <div class="news-item">
                    <h3>Financial Times - Market Update</h3>
                    <p class="source">Published: 2025-09-22 | Source: ft.com</p>
                    <p>{client_name} reports strong quarterly results, exceeding analyst expectations in the {industry} sector. The company's strategic initiatives have contributed to improved market positioning and operational efficiency.</p>
                </div>
                <div class="news-item">
                    <h3>Reuters - Industry Analysis</h3>
                    <p class="source">Published: 2025-09-20 | Source: reuters.com</p>
                    <p>Industry analysis highlights {client_name}'s innovative approach to digital transformation in the {industry} space. Market analysts note the company's commitment to sustainability and customer-centric strategies.</p>
                </div>
                <div class="news-item">
                    <h3>Bloomberg - Executive Interview</h3>
                    <p class="source">Published: 2025-09-18 | Source: bloomberg.com</p>
                    <p>CEO discusses {client_name}'s future growth plans and expansion strategies. The company aims to leverage technology and strategic partnerships to strengthen its position in the {industry} market.</p>
                </div>
                <div class="news-item">
                    <h3>Wall Street Journal - Market Trends</h3>
                    <p class="source">Published: 2025-09-15 | Source: wsj.com</p>
                    <p>Market trends favor companies like {client_name} that have invested heavily in innovation and operational excellence within the {industry} sector. Analysts predict continued growth potential.</p>
                </div>
            </div>
        </div>
        """
    else:  # earnings_calls
        return f"""
        <div class="datasource-content">
            <h2>Earnings Call Transcripts for {client_name}</h2>
            <div class="transcript-items">
                <div class="transcript-item">
                    <h3>Q3 2025 Earnings Call</h3>
                    <p class="source">Date: September 15, 2025 | Duration: 45 minutes</p>
                    <div class="transcript-excerpt">
                        <p><strong>CEO:</strong> "We are pleased to report another strong quarter for {client_name}. Our focus on digital innovation and operational excellence in the {industry} sector has yielded significant results."</p>
                        <p><strong>CFO:</strong> "Revenue growth of 12% year-over-year demonstrates the effectiveness of our strategic initiatives. Our balance sheet remains strong with improved liquidity position."</p>
                        <p><strong>Analyst Q1:</strong> "Can you elaborate on your expansion plans in the {industry} market?"</p>
                        <p><strong>CEO:</strong> "We're actively pursuing strategic partnerships and evaluating acquisition opportunities that align with our growth objectives and enhance shareholder value."</p>
                    </div>
                </div>
                <div class="transcript-item">
                    <h3>Q2 2025 Earnings Call</h3>
                    <p class="source">Date: June 18, 2025 | Duration: 38 minutes</p>
                    <div class="transcript-excerpt">
                        <p><strong>CEO:</strong> "Q2 performance exceeded our expectations across all key metrics. Our investment in technology and talent continues to drive competitive advantages."</p>
                        <p><strong>CFO:</strong> "Operational efficiency improvements have contributed to margin expansion while maintaining our commitment to sustainable growth in the {industry} space."</p>
                        <p><strong>Analyst Q2:</strong> "What are your thoughts on current market conditions?"</p>
                        <p><strong>CEO:</strong> "Despite market volatility, our diversified approach and strong fundamentals position us well for continued success in the {industry} sector."</p>
                    </div>
                </div>
            </div>
        </div>
        """

# API Routes
@api_router.post("/sid/init")
async def initialize_sid(request: SIDInit):
    """Initialize SID and return existing ECIs if any"""
    try:
        sid_path = get_sid_path(request.sid)
        sid_path.mkdir(exist_ok=True)
        
        # Get existing ECIs
        existing_ecis = []
        if sid_path.exists():
            for item in sid_path.iterdir():
                if item.is_dir() and item.name.startswith("ECI_"):
                    eci_number = item.name[4:]  # Remove "ECI_" prefix
                    
                    # Get client metadata
                    User = Query()
                    client_record = db.search((User.sid == request.sid) & (User.eci == eci_number))
                    client_name = client_record[0]['client_name'] if client_record else "Unknown Client"
                    industry = client_record[0]['industry'] if client_record else "Unknown Industry"
                    
                    # Check for latest output
                    outputs_path = item / "outputs"
                    latest_output = None
                    if outputs_path.exists():
                        output_files = list(outputs_path.glob("*_metadata.json"))
                        if output_files:
                            latest_file = max(output_files, key=lambda x: x.stat().st_mtime)
                            try:
                                with open(latest_file, 'r') as f:
                                    latest_output = json.load(f)
                            except:
                                pass
                    
                    existing_ecis.append({
                        "eci": eci_number,
                        "client_name": client_name,
                        "industry": industry,
                        "latest_output": latest_output
                    })
        
        return {
            "sid": request.sid,
            "existing_ecis": existing_ecis,
            "status": "initialized"
        }
    except Exception as e:
        logging.error(f"Error initializing SID {request.sid}: {e}")
        raise HTTPException(status_code=500, detail=f"Error initializing SID: {str(e)}")

@api_router.get("/sid/{sid}/ecis")
async def get_ecis(sid: str):
    """Get list of ECIs for a SID"""
    try:
        sid_path = get_sid_path(sid)
        if not sid_path.exists():
            return {"ecis": []}
        
        ecis = []
        for item in sid_path.iterdir():
            if item.is_dir() and item.name.startswith("ECI_"):
                eci_number = item.name[4:]
                User = Query()
                client_record = db.search((User.sid == sid) & (User.eci == eci_number))
                if client_record:
                    ecis.append({
                        "eci": eci_number,
                        "client_name": client_record[0]['client_name'],
                        "industry": client_record[0]['industry']
                    })
        
        return {"ecis": ecis}
    except Exception as e:
        logging.error(f"Error getting ECIs for SID {sid}: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving ECIs: {str(e)}")

@api_router.post("/sid/{sid}/eci")
async def create_eci(sid: str, request: ClientCreate):
    """Create new ECI for a SID"""
    try:
        # Check if ECI already exists
        User = Query()
        existing = db.search((User.sid == sid) & (User.eci == request.eci))
        if existing:
            raise HTTPException(status_code=400, detail="ECI already exists for this SID")
        
        # Create directory structure
        create_directory_structure(sid, request.eci)
        
        # Store in database
        client_data = {
            "sid": sid,
            "eci": request.eci,
            "client_name": request.client_name,
            "industry": request.industry,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "files": [],
            "outputs": []
        }
        db.insert(client_data)
        
        return {
            "eci": request.eci,
            "client_name": request.client_name,
            "industry": request.industry,
            "status": "created"
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error creating ECI {request.eci} for SID {sid}: {e}")
        raise HTTPException(status_code=500, detail=f"Error creating ECI: {str(e)}")

@api_router.post("/sid/{sid}/eci/{eci}/upload")
async def upload_files(
    sid: str,
    eci: str,
    files: List[UploadFile] = File(...),
    descriptions: Optional[List[str]] = Form(None)
):
    """Upload files for an ECI"""
    try:
        # Validate ECI exists
        User = Query()
        client_record = db.search((User.sid == sid) & (User.eci == eci))
        if not client_record:
            raise HTTPException(status_code=404, detail="ECI not found")
        
        eci_path = get_eci_path(sid, eci)
        uploads_path = eci_path / "uploads"
        uploads_path.mkdir(exist_ok=True)
        
        uploaded_files = []
        
        for i, file in enumerate(files):
            # Validate file extension
            file_extension = Path(file.filename).suffix.lower()
            if file_extension not in SUPPORTED_EXTENSIONS:
                continue
            
            # Generate unique filename
            file_id = str(uuid.uuid4())
            stored_filename = f"{file_id}_{file.filename}"
            file_path = uploads_path / stored_filename
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            # Extract text (mock)
            extracted_text = await extract_text_from_file(file_path, file.filename)
            
            # Save extracted text
            text_path = uploads_path / f"{file_id}_extracted.txt"
            async with aiofiles.open(text_path, 'w', encoding='utf-8') as f:
                await f.write(extracted_text)
            
            file_metadata = {
                "id": file_id,
                "original_name": file.filename,
                "stored_name": stored_filename,
                "size": len(content),
                "uploaded_at": datetime.now(timezone.utc).isoformat(),
                "description": descriptions[i] if descriptions and i < len(descriptions) else "",
                "extracted_text_path": f"{file_id}_extracted.txt"
            }
            
            uploaded_files.append(file_metadata)
        
        # Update database
        db.update(
            {"files": client_record[0]["files"] + uploaded_files},
            (User.sid == sid) & (User.eci == eci)
        )
        
        return {
            "uploaded_files": uploaded_files,
            "status": "success",
            "message": f"Uploaded {len(uploaded_files)} files"
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error uploading files for SID {sid}, ECI {eci}: {e}")
        raise HTTPException(status_code=500, detail=f"Error uploading files: {str(e)}")

@api_router.get("/sid/{sid}/eci/{eci}/files")
async def get_files(sid: str, eci: str):
    """Get uploaded files for an ECI"""
    try:
        User = Query()
        client_record = db.search((User.sid == sid) & (User.eci == eci))
        if not client_record:
            raise HTTPException(status_code=404, detail="ECI not found")
        
        return {"files": client_record[0].get("files", [])}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting files for SID {sid}, ECI {eci}: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving files: {str(e)}")

@api_router.post("/sid/{sid}/eci/{eci}/generate")
async def generate_summary(sid: str, eci: str, request: GenerateRequest):
    """Generate company and financial overviews"""
    try:
        User = Query()
        client_record = db.search((User.sid == sid) & (User.eci == eci))
        if not client_record:
            raise HTTPException(status_code=404, detail="ECI not found")
        
        client_data = client_record[0]
        
        # Get uploaded files and extract text
        eci_path = get_eci_path(sid, eci)
        uploads_path = eci_path / "uploads"
        datasources_path = eci_path / "datasources"
        datasources_path.mkdir(exist_ok=True)
        
        extracted_texts = []
        for file_meta in client_data.get("files", []):
            text_path = uploads_path / file_meta["extracted_text_path"]
            if text_path.exists():
                async with aiofiles.open(text_path, 'r', encoding='utf-8') as f:
                    content = await f.read()
                    extracted_texts.append(content)
        
        # Generate summaries (mock)
        timestamp = datetime.now(timezone.utc)
        timestamp_str = timestamp.strftime("%Y-%m-%d_%H-%M")
        
        outputs = {}
        
        if 'company' in request.types:
            company_summary = generate_mock_summary(
                client_data['client_name'], 
                client_data['industry'], 
                'company',
                extracted_texts
            )
            outputs['company'] = company_summary
        
        if 'financial' in request.types:
            financial_summary = generate_mock_summary(
                client_data['client_name'], 
                client_data['industry'], 
                'financial',
                extracted_texts
            )
            outputs['financial'] = financial_summary
        
        # Generate and save datasources if requested
        if 'news' in request.sources:
            news_html = generate_mock_datasource_html(
                client_data['client_name'], 
                client_data['industry'], 
                'news'
            )
            news_path = datasources_path / f"{timestamp_str}_news.html"
            async with aiofiles.open(news_path, 'w', encoding='utf-8') as f:
                await f.write(news_html)
        
        if 'earnings_calls' in request.sources:
            earnings_html = generate_mock_datasource_html(
                client_data['client_name'], 
                client_data['industry'], 
                'earnings_calls'
            )
            earnings_path = datasources_path / f"{timestamp_str}_earnings.html"
            async with aiofiles.open(earnings_path, 'w', encoding='utf-8') as f:
                await f.write(earnings_html)
        
        # Save outputs
        outputs_path = eci_path / "outputs"
        output_id = str(uuid.uuid4())
        
        # Save individual summaries
        for summary_type, content in outputs.items():
            file_path = outputs_path / f"{timestamp_str}_{summary_type}_overview.txt"
            async with aiofiles.open(file_path, 'w', encoding='utf-8') as f:
                await f.write(content)
        
        # Save metadata
        metadata = {
            "id": output_id,
            "timestamp": timestamp.isoformat(),
            "timestamp_str": timestamp_str,
            "types": request.types,
            "sources": request.sources,
            "client_name": client_data['client_name'],
            "industry": client_data['industry'],
            "files_processed": len(extracted_texts),
            "outputs": outputs,
            "feedback": {}
        }
        
        metadata_path = outputs_path / f"{timestamp_str}_metadata.json"
        async with aiofiles.open(metadata_path, 'w') as f:
            await f.write(json.dumps(metadata, indent=2))
        
        # Update database
        output_record = {
            "id": output_id,
            "timestamp": timestamp.isoformat(),
            "timestamp_str": timestamp_str,
            "types": request.types,
            "sources": request.sources,
            "metadata_path": f"{timestamp_str}_metadata.json"
        }
        
        current_outputs = client_data.get("outputs", [])
        current_outputs.append(output_record)
        
        db.update(
            {"outputs": current_outputs},
            (User.sid == sid) & (User.eci == eci)
        )
        
        # Mock email sending if requested
        if request.email_to:
            logging.info(f"Mock: Would send email to {request.email_to} with generated summaries")
        
        return {
            "output_id": output_id,
            "timestamp": timestamp.isoformat(),
            "outputs": outputs,
            "sources": request.sources,
            "status": "completed",
            "email_sent": bool(request.email_to)
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error generating summary for SID {sid}, ECI {eci}: {e}")
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")

@api_router.get("/sid/{sid}/eci/{eci}/outputs")
async def get_outputs(sid: str, eci: str):
    """Get list of outputs for an ECI"""
    try:
        User = Query()
        client_record = db.search((User.sid == sid) & (User.eci == eci))
        if not client_record:
            raise HTTPException(status_code=404, detail="ECI not found")
        
        return {"outputs": client_record[0].get("outputs", [])}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting outputs for SID {sid}, ECI {eci}: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving outputs: {str(e)}")

@api_router.get("/sid/{sid}/eci/{eci}/outputs/{output_id}")
async def get_output_detail(sid: str, eci: str, output_id: str):
    """Get detailed output by ID"""
    try:
        User = Query()
        client_record = db.search((User.sid == sid) & (User.eci == eci))
        if not client_record:
            raise HTTPException(status_code=404, detail="ECI not found")
        
        # Find the output
        outputs = client_record[0].get("outputs", [])
        output_record = next((o for o in outputs if o["id"] == output_id), None)
        if not output_record:
            raise HTTPException(status_code=404, detail="Output not found")
        
        # Load metadata
        eci_path = get_eci_path(sid, eci)
        metadata_path = eci_path / "outputs" / output_record["metadata_path"]
        
        if not metadata_path.exists():
            raise HTTPException(status_code=404, detail="Output metadata not found")
        
        async with aiofiles.open(metadata_path, 'r') as f:
            metadata = json.loads(await f.read())
        
        return metadata
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting output detail for SID {sid}, ECI {eci}, Output {output_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving output: {str(e)}")

@api_router.post("/submit_feedback")
async def submit_feedback(request: FeedbackSubmission):
    """Submit feedback for an output"""
    try:
        User = Query()
        client_record = db.search((User.sid == request.sid) & (User.eci == request.eci))
        if not client_record:
            raise HTTPException(status_code=404, detail="ECI not found")
        
        # Find the output
        outputs = client_record[0].get("outputs", [])
        output_record = next((o for o in outputs if o["id"] == request.output_id), None)
        if not output_record:
            raise HTTPException(status_code=404, detail="Output not found")
        
        # Load and update metadata
        eci_path = get_eci_path(request.sid, request.eci)
        metadata_path = eci_path / "outputs" / output_record["metadata_path"]
        
        if not metadata_path.exists():
            raise HTTPException(status_code=404, detail="Output metadata not found")
        
        async with aiofiles.open(metadata_path, 'r') as f:
            metadata = json.loads(await f.read())
        
        # Add feedback with timestamp
        feedback_timestamp = datetime.now(timezone.utc).isoformat()
        metadata["feedback"][feedback_timestamp] = request.feedback_text
        
        # Save updated metadata
        async with aiofiles.open(metadata_path, 'w') as f:
            await f.write(json.dumps(metadata, indent=2))
        
        return {
            "status": "success",
            "message": "Feedback submitted successfully",
            "timestamp": feedback_timestamp
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error submitting feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Error submitting feedback: {str(e)}")

@api_router.post("/send_email")
async def send_email_endpoint(request: EmailSending):
    """Send email with overview content (Mock implementation)"""
    try:
        User = Query()
        client_record = db.search((User.sid == request.sid) & (User.eci == request.eci))
        if not client_record:
            raise HTTPException(status_code=404, detail="ECI not found")
        
        # Find the output
        outputs = client_record[0].get("outputs", [])
        output_record = next((o for o in outputs if o["id"] == request.output_id), None)
        if not output_record:
            raise HTTPException(status_code=404, detail="Output not found")
        
        # Load metadata to get overview content
        eci_path = get_eci_path(request.sid, request.eci)
        metadata_path = eci_path / "outputs" / output_record["metadata_path"]
        
        if not metadata_path.exists():
            raise HTTPException(status_code=404, detail="Output metadata not found")
        
        async with aiofiles.open(metadata_path, 'r') as f:
            metadata = json.loads(await f.read())
        
        # Mock email sending - in real implementation, use SMTP
        client_name = metadata.get('client_name', 'Client')
        industry = metadata.get('industry', 'Industry')
        
        logging.info(f"Mock Email Sent:")
        logging.info(f"To: {request.recipient_email}")
        logging.info(f"Subject: {client_name} - Company and Financial Overview")
        logging.info(f"Content: Generated overview for {client_name} in {industry}")
        logging.info(f"Timestamp: {datetime.now(timezone.utc).isoformat()}")
        
        return {
            "status": "success",
            "message": f"Email sent successfully to {request.recipient_email} (mock implementation)",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "recipient": request.recipient_email
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error sending email: {e}")
        raise HTTPException(status_code=500, detail=f"Error sending email: {str(e)}")

@api_router.get("/get_datasources/{datasource_type}")
async def get_datasources(datasource_type: str, sid: str, eci: str, output_id: str):
    """Get datasource HTML content (news or earnings calls)"""
    try:
        if datasource_type not in ['news', 'earnings']:
            raise HTTPException(status_code=400, detail="Invalid datasource type. Must be 'news' or 'earnings'")
        
        User = Query()
        client_record = db.search((User.sid == sid) & (User.eci == eci))
        if not client_record:
            raise HTTPException(status_code=404, detail="ECI not found")
        
        # Find the output
        outputs = client_record[0].get("outputs", [])
        output_record = next((o for o in outputs if o["id"] == output_id), None)
        if not output_record:
            raise HTTPException(status_code=404, detail="Output not found")
        
        # Check if the datasource was generated for this output
        if datasource_type == 'news' and 'news' not in output_record.get('sources', []):
            raise HTTPException(status_code=404, detail="News datasource not available for this output")
        if datasource_type == 'earnings' and 'earnings_calls' not in output_record.get('sources', []):
            raise HTTPException(status_code=404, detail="Earnings call datasource not available for this output")
        
        # Load datasource HTML file
        eci_path = get_eci_path(sid, eci)
        datasources_path = eci_path / "datasources"
        
        if datasource_type == 'news':
            html_file = datasources_path / f"{output_record['timestamp_str']}_news.html"
        else:  # earnings
            html_file = datasources_path / f"{output_record['timestamp_str']}_earnings.html"
        
        if not html_file.exists():
            # Generate datasource HTML if it doesn't exist
            client_name = client_record[0]['client_name']
            industry = client_record[0]['industry']
            datasource_html = generate_mock_datasource_html(client_name, industry, datasource_type)
            
            async with aiofiles.open(html_file, 'w', encoding='utf-8') as f:
                await f.write(datasource_html)
        else:
            async with aiofiles.open(html_file, 'r', encoding='utf-8') as f:
                datasource_html = await f.read()
        
        return HTMLResponse(content=datasource_html)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting datasources: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving datasources: {str(e)}")

@api_router.post("/sid/{sid}/eci/{eci}/outputs/{output_id}/feedback")
async def add_feedback(sid: str, eci: str, output_id: str, request: FeedbackRequest):
    """Add feedback to an output (legacy endpoint)"""
    try:
        feedback_request = FeedbackSubmission(
            sid=sid,
            eci=eci,
            output_id=output_id,
            feedback_text=request.feedback
        )
        return await submit_feedback(feedback_request)
    except Exception as e:
        logging.error(f"Error in legacy feedback endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Error adding feedback: {str(e)}")

@api_router.post("/sid/{sid}/eci/{eci}/outputs/{output_id}/email")
async def email_output(sid: str, eci: str, output_id: str, request: EmailRequest):
    """Mock email sending for output (legacy endpoint)"""
    try:
        email_request = EmailSending(
            sid=sid,
            eci=eci,
            output_id=output_id,
            recipient_email=request.to
        )
        return await send_email_endpoint(email_request)
    except Exception as e:
        logging.error(f"Error in legacy email endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Error sending email: {str(e)}")

@api_router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

@api_router.get("/industries")
async def get_industries():
    """Get list of available industries"""
    return {"industries": INDUSTRIES}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)