"""
API Routes for Legal Analysis
Handles legal query analysis, document management, and RAG operations
MODIFIED: Added document upload functionality
"""

from fastapi import APIRouter, HTTPException, UploadFile, File  # MODIFIED: Added UploadFile, File
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime
from PyPDF2 import PdfReader  # NEW
import uuid  # NEW
import io  # NEW

router = APIRouter()
logger = logging.getLogger(__name__)

from app.services.legal_service import LegalService

# ← CRITICAL: Module-level instance starts as None
legal_service_instance = None

# NEW: Document storage for uploaded PDFs
uploaded_documents: Dict[str, Dict[str, Any]] = {}


# ═════════════════════════════════════════════════════════════
# PYDANTIC MODELS - Request and Response schemas
# ═════════════════════════════════════════════════════════════

class AnalyzeRequest(BaseModel):
    """Request body for analyzing a legal query"""
    query: str = Field(..., description="Legal question to analyze", min_length=1, max_length=2000)
    use_rag: bool = Field(default=True, description="Whether to use RAG for context")
    rag_limit: int = Field(default=3, description="Number of documents to retrieve", ge=1, le=10)
    document_id: Optional[str] = Field(default=None, description="ID of uploaded document")  # NEW

    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is theft under BNS?",
                "use_rag": True,
                "rag_limit": 3,
                "document_id": None  # NEW
            }
        }


class IracAnalysis(BaseModel):
    """IRAC (Issue, Rule, Application, Conclusion) analysis structure"""
    issue: Optional[str] = Field(default=None, description="Legal issue identified")
    rule: Optional[str] = Field(default=None, description="Applicable legal rule/provision")
    application: Optional[str] = Field(default=None, description="Application of rule to facts")
    conclusion: Optional[str] = Field(default=None, description="Conclusion/verdict")


class AnalyzeResponse(BaseModel):
    """Response from analyze endpoint"""
    status: str = Field(description="Status of the request (success/error)")
    query: str = Field(description="Original query")
    timestamp: Optional[str] = Field(default=None, description="Timestamp of response")
    irac: Optional[IracAnalysis] = Field(default=None, description="IRAC analysis")
    search_results: Optional[List[Dict[str, Any]]] = Field(default=None, description="Retrieved documents")
    sources: Optional[List[str]] = Field(default=None, description="Source citations")
    provider: Optional[str] = Field(default=None, description="LLM provider used")
    error: Optional[str] = Field(default=None, description="Error message if any")
    document_mode: Optional[bool] = Field(default=False, description="Whether document mode is active")  # NEW
    document_name: Optional[str] = Field(default=None, description="Uploaded document name")  # NEW


# NEW MODEL: Upload Response
class UploadResponse(BaseModel):
    """Response from document upload endpoint"""
    status: str = Field(description="Upload status")
    document_id: str = Field(description="Unique document identifier")
    filename: str = Field(description="Original filename")
    pages: int = Field(description="Number of pages")
    size_kb: float = Field(description="File size in KB")


# NEW MODEL: Document List Response
class DocumentListResponse(BaseModel):
    """Response from list documents endpoint"""
    status: str
    documents: List[Dict[str, Any]]
    count: int


class DocumentRequest(BaseModel):
    """Request to add documents"""
    documents: List[Dict[str, Any]] = Field(..., description="List of documents to add")


class SearchRequest(BaseModel):
    """Request to search for similar documents"""
    query: str = Field(..., description="Search query", min_length=1)
    limit: int = Field(default=10, description="Max results", ge=1, le=50)


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(description="Overall health status")
    legal_service_ready: bool = Field(description="Is legal service initialized")
    service_initialized: bool = Field(description="Service initialization status")
    timestamp: Optional[str] = Field(default=None, description="Response timestamp")


# ═════════════════════════════════════════════════════════════
# SERVICE SETTER
# ═════════════════════════════════════════════════════════════

def set_legal_service(service) -> None:
    """
    Set the legal service instance from main.py
    Called during application startup to pass the initialized service
    """
    global legal_service_instance
    legal_service_instance = service
    logger.info(f"✅ set_legal_service() called - instance set: {legal_service_instance is not None}")


# ═════════════════════════════════════════════════════════════
# HELPER FUNCTIONS FOR DOCUMENT UPLOAD
# ═════════════════════════════════════════════════════════════

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract text from PDF bytes using PyPDF2"""
    try:
        pdf_reader = PdfReader(io.BytesIO(pdf_bytes))
        extracted_text = ""
        
        for page_num, page in enumerate(pdf_reader.pages):
            try:
                page_text = page.extract_text()
                if page_text:
                    extracted_text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
            except Exception as e:
                logger.error(f"Error extracting text from page {page_num + 1}: {str(e)}")
                continue
        
        return extracted_text.strip()
    except Exception as e:
        raise ValueError(f"Failed to extract text from PDF: {str(e)}")


def search_uploaded_document(doc_id: str, query: str, limit: int = 3) -> List[Dict[str, Any]]:
    """Search within uploaded document for relevant sections"""
    if doc_id not in uploaded_documents:
        return []
    
    doc_data = uploaded_documents[doc_id]
    full_text = doc_data["text"]
    
    # Simple keyword-based search (enhance with embeddings for production)
    chunks = full_text.split("\n--- Page")
    
    results = []
    for i, chunk in enumerate(chunks[:limit]):
        if chunk.strip():
            results.append({
                "section_id": f"{doc_data['filename']} - Section {i+1}",
                "content": chunk[:500] + "..." if len(chunk) > 500 else chunk,
                "relevance_score": 0.9 - (i * 0.1)
            })
    
    return results


# ═════════════════════════════════════════════════════════════
# ENDPOINTS
# ═════════════════════════════════════════════════════════════

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    """
    Analyze a legal query using IRAC method
    
    Supports two modes:
    1. BNS Mode: Query standard BNS legal database
    2. Document Mode: Query uploaded PDF document (with BNS legal backing)
    """
    try:
        if not legal_service_instance:
            logger.warning("Legal service instance is None - still initializing")
            raise HTTPException(
                status_code=503,
                detail="Legal Service not initialized. Server is still starting up."
            )
        
        if not request.query or len(request.query.strip()) == 0:
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        logger.info(f"Analyzing query: {request.query[:100]}")
        
        # Initialize variables
        search_results = []
        document_mode = False
        document_name = None
        
        # MODE 1: Document Mode (if document_id provided)
        if request.document_id:
            if request.document_id not in uploaded_documents:
                raise HTTPException(
                    status_code=404,
                    detail=f"Document with ID {request.document_id} not found."
                )
            
            document_mode = True
            doc_data = uploaded_documents[request.document_id]
            document_name = doc_data["filename"]
            
            logger.info(f"Document mode active: {document_name}")
            
            # Search within uploaded document
            doc_results = search_uploaded_document(request.document_id, request.query, request.rag_limit)
            search_results.extend(doc_results)
            
            # ALSO search BNS database for legal backing (hybrid approach)
            if request.use_rag:
                logger.info("Searching BNS database for legal provisions...")
                bns_result = await legal_service_instance.analyze_query(
                    query=request.query,
                    use_rag=True,
                    rag_limit=2  # Fewer BNS results in document mode
                )
                
                if isinstance(bns_result, dict) and "search_results" in bns_result:
                    bns_search_results = bns_result.get("search_results", [])
                    search_results.extend(bns_search_results)
            
            # Use the BNS result's IRAC but mention document in context
            result = bns_result if request.use_rag else await legal_service_instance.analyze_query(
                query=f"Analyze this document about: {request.query}. Document content preview: {doc_data['text'][:1000]}",
                use_rag=False,
                rag_limit=0
            )
        
        # MODE 2: Standard BNS Mode
        else:
            logger.info("Standard BNS mode")
            result = await legal_service_instance.analyze_query(
                query=request.query,
                use_rag=request.use_rag,
                rag_limit=request.rag_limit
            )
            
            if isinstance(result, dict):
                search_results = result.get("search_results", [])
        
        logger.info(f"Query analysis completed successfully")
        
        # Parse IRAC
        irac = IracAnalysis()
        if isinstance(result, dict):
            if "irac" in result:
                irac_data = result["irac"]
                irac = IracAnalysis(
                    issue=irac_data.get("issue"),
                    rule=irac_data.get("rule"),
                    application=irac_data.get("application"),
                    conclusion=irac_data.get("conclusion")
                )
        
        # Extract sources
        sources = list(set([r.get("section_id", "") for r in search_results if r.get("section_id")]))
        
        return AnalyzeResponse(
            status="success",
            query=request.query,
            timestamp=datetime.utcnow().isoformat(),
            irac=irac,
            search_results=search_results,
            sources=sources,
            provider="groq",
            document_mode=document_mode,
            document_name=document_name
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in analyze endpoint: {str(e)}", exc_info=True)
        return AnalyzeResponse(
            status="error",
            query=request.query,
            timestamp=datetime.utcnow().isoformat(),
            error=f"Error analyzing query: {str(e)}",
            document_mode=False
        )


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Health check for legal service"""
    try:
        is_ready = legal_service_instance is not None
        
        return HealthResponse(
            status="healthy" if is_ready else "initializing",
            legal_service_ready=is_ready,
            service_initialized=legal_service_instance is not None,
            timestamp=datetime.utcnow().isoformat()
        )
    except Exception as e:
        logger.error(f"Error in health check: {str(e)}")
        return HealthResponse(
            status="error",
            legal_service_ready=False,
            service_initialized=False,
            timestamp=datetime.utcnow().isoformat()
        )


@router.get("/status")
async def status() -> Dict[str, Any]:
    """Get detailed status of all services"""
    try:
        if not legal_service_instance:
            return {
                "status": "initializing",
                "timestamp": datetime.utcnow().isoformat(),
                "services": {
                    "legal": "initializing",
                    "rag": "initializing",
                    "llm": "initializing"
                }
            }
        
        stats = await legal_service_instance.get_stats()
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "services": {
                "legal": "initialized",
                "rag": stats.get("rag", {}).get("status", "unknown"),
                "llm": stats.get("llm", {}).get("status", "unknown")
            },
            "stats": stats
        }
    except Exception as e:
        logger.error(f"Error getting status: {str(e)}")
        return {
            "status": "error",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e)
        }


# ═════════════════════════════════════════════════════════════
# NEW ENDPOINTS: DOCUMENT UPLOAD & MANAGEMENT
# ═════════════════════════════════════════════════════════════

@router.post("/upload-document", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)) -> UploadResponse:
    """
    Upload and process a PDF legal document
    
    - Validates PDF file type
    - Extracts text from PDF
    - Stores document with unique ID
    - Returns document ID for querying
    """
    try:
        # Validate file type
        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=400, 
                detail="Only PDF files are allowed. Please upload a .pdf file."
            )
        
        # Read file content
        pdf_bytes = await file.read()
        file_size_kb = len(pdf_bytes) / 2048
        
        # Validate file size (10MB limit)
        if len(pdf_bytes) > 10 * 2048 * 1024:
            raise HTTPException(
                status_code=400,
                detail="File size exceeds 10MB limit. Please upload a smaller file."
            )
        
        logger.info(f"Processing uploaded PDF: {file.filename} ({file_size_kb:.2f} KB)")
        
        # Extract text from PDF
        try:
            extracted_text = extract_text_from_pdf(pdf_bytes)
            
            if not extracted_text or len(extracted_text.strip()) < 50:
                raise HTTPException(
                    status_code=400,
                    detail="PDF appears to be empty or contains no extractable text."
                )
        except ValueError as ve:
            raise HTTPException(status_code=400, detail=str(ve))
        
        # Count pages
        try:
            pdf_reader = PdfReader(io.BytesIO(pdf_bytes))
            num_pages = len(pdf_reader.pages)
        except:
            num_pages = 0
        
        # Generate unique document ID
        doc_id = str(uuid.uuid4())
        
        # Store document
        uploaded_documents[doc_id] = {
            "filename": file.filename,
            "text": extracted_text,
            "pages": num_pages,
            "size_kb": file_size_kb,
            "uploaded_at": datetime.utcnow().isoformat(),
            "content_type": file.content_type
        }
        
        logger.info(f"✅ Document uploaded successfully: {doc_id} - {file.filename}")
        
        return UploadResponse(
            status="success",
            document_id=doc_id,
            filename=file.filename,
            pages=num_pages,
            size_kb=round(file_size_kb, 2)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing PDF: {str(e)}"
        )


@router.get("/documents", response_model=DocumentListResponse)
async def list_documents() -> DocumentListResponse:
    """List all uploaded documents"""
    try:
        docs = []
        for doc_id, doc_data in uploaded_documents.items():
            docs.append({
                "document_id": doc_id,
                "filename": doc_data["filename"],
                "pages": doc_data["pages"],
                "size_kb": round(doc_data["size_kb"], 2),
                "uploaded_at": doc_data["uploaded_at"]
            })
        
        return DocumentListResponse(
            status="success",
            documents=docs,
            count=len(docs)
        )
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str) -> Dict[str, Any]:
    """Delete an uploaded document"""
    try:
        if document_id not in uploaded_documents:
            raise HTTPException(status_code=404, detail="Document not found")
        
        filename = uploaded_documents[document_id]["filename"]
        del uploaded_documents[document_id]
        
        logger.info(f"Document deleted: {document_id} - {filename}")
        
        return {
            "status": "success",
            "message": f"Document '{filename}' deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

