"""
Legal Service - Orchestration Layer (UPDATED for Document Upload)
Combines RAG and LLM services for legal analysis
Now supports custom context for uploaded documents
"""

import json
import logging
import re
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class LegalService:
    """Legal analysis service combining RAG and LLM"""

    def __init__(self, rag_service, llm_service):
        """
        Initialize legal service
        
        Args:
            rag_service: RAG service instance
            llm_service: LLM service instance
        """
        self.rag_service = rag_service
        self.llm_service = llm_service
        self.initialized = False

    async def initialize(self) -> bool:
        """Initialize the legal service"""
        try:
            logger.info("Initializing Legal Service...")
            
            # Initialize RAG service
            rag_ready = await self.rag_service.initialize()
            if not rag_ready:
                logger.error("Failed to initialize RAG service")
                return False
            
            # Initialize LLM service
            llm_ready = await self.llm_service.initialize()
            if not llm_ready:
                logger.error("Failed to initialize LLM service")
                return False
            
            self.initialized = True
            logger.info("✅ Legal Service initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing Legal Service: {str(e)}")
            return False

    async def analyze_query(
        self,
        query: str,
        use_rag: bool = True,
        rag_limit: int = 3,
        history: Optional[List[Dict[str, str]]] = None,
        custom_context: Optional[str] = None  # NEW: Support for custom context
    ) -> Dict[str, Any]:
        """
        Analyze a legal query and return IRAC analysis
        
        Args:
            query: Legal question
            use_rag: Whether to use RAG for context
            rag_limit: Number of RAG results to retrieve
            history: Conversation history
            custom_context: Custom context (e.g., uploaded document text) - NEW
            
        Returns:
            Dictionary with IRAC analysis
        """
        try:
            # Validate service
            if not self.initialized:
                return {
                    "status": "error",
                    "query": query,
                    "error": "Service not initialized"
                }
            
            # Validate input
            if not query or not isinstance(query, str):
                return {
                    "status": "error",
                    "query": query,
                    "error": "Invalid query format"
                }
            
            logger.info(f"Analyzing query: {query[:100]}")
            
            # Step 1: Build context (RAG or custom)
            search_results = []
            rag_context = ""
            
            # NEW: If custom_context provided, use it instead of/with RAG
            if custom_context:
                logger.info("Using custom context (uploaded document)")
                rag_context = custom_context
                # Don't perform RAG search when custom context provided
                use_rag = False
            elif use_rag:
                # Original RAG search logic
                search_results = await self.rag_service.search(query, limit=rag_limit)
                rag_context = self._build_context(search_results)
                logger.info(f"Found {len(search_results)} RAG results")
            
            # Step 2: Build messages for LLM
            messages = self._build_messages(query, rag_context, history, custom_context is not None)
            
            # Step 3: Generate LLM response
            llm_response = await self.llm_service.generate_response(messages)
            
            if not llm_response.get("success"):
                return {
                    "status": "error",
                    "query": query,
                    "error": llm_response.get("error", "LLM generation failed"),
                    "search_results": search_results
                }
            
            # Step 4: Parse IRAC response
            irac = self._parse_irac_response(llm_response.get("response", ""))
            
            # Step 5: Build final response
            sources = [s.get("section_id") for s in search_results]
            
            return {
                "status": "success",
                "query": query,
                "timestamp": datetime.now().isoformat(),
                "irac": irac,
                "search_results": search_results,
                "sources": sources,
                "provider": "groq",
                "metadata": {
                    "rag_enabled": use_rag,
                    "rag_results_count": len(search_results),
                    "model": self.llm_service.model,
                    "analysis_type": "IRAC",
                    "custom_context_used": custom_context is not None  # NEW
                }
            }
            
        except Exception as e:
            logger.error(f"Error analyzing query: {str(e)}")
            return {
                "status": "error",
                "query": query,
                "error": f"Analysis failed: {str(e)}"
            }

    async def batch_analyze(
        self,
        queries: List[str],
        use_rag: bool = True,
        rag_limit: int = 3
    ) -> List[Dict[str, Any]]:
        """Analyze multiple queries"""
        results = []
        for query in queries:
            result = await self.analyze_query(query, use_rag, rag_limit)
            results.append(result)
        return results

    async def get_similar_cases(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Find similar legal cases/documents"""
        try:
            results = await self.rag_service.search(query, limit=limit)
            return results
        except Exception as e:
            logger.error(f"Error finding similar cases: {str(e)}")
            return []

    async def add_legal_documents(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Add legal documents to RAG"""
        try:
            if not documents or not isinstance(documents, list):
                return {"status": "error", "message": "Invalid documents list"}
            
            result = await self.rag_service.add_documents_batch(documents)
            return result
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def get_stats(self) -> Dict[str, Any]:
        """Get service statistics"""
        try:
            rag_stats = await self.rag_service.get_stats()
            llm_stats = await self.llm_service.get_stats()
            
            return {
                "status": "ok",
                "service": "legal_analysis",
                "initialized": self.initialized,
                "rag": rag_stats,
                "llm": llm_stats,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            return {"status": "error", "message": str(e)}

    def _build_context(self, search_results: List[Dict]) -> str:
        """Build context from search results"""
        if not search_results:
            return ""
        
        context_parts = []
        for result in search_results:
            if not isinstance(result, dict):
                continue
            
            section_id = result.get('section_id', 'Unknown')
            content = result.get('content', '')[:500]
            relevance = result.get('relevance_score', 0)
            
            part = f"[{section_id}] (Relevance: {relevance:.2f})\n{content}"
            context_parts.append(part)
        
        return "\n\n---\n\n".join(context_parts)

    def _build_messages(
        self,
        query: str,
        context: str,
        history: Optional[List[Dict[str, str]]] = None,
        is_document_mode: bool = False  # NEW: Flag for document mode
    ) -> List[Dict[str, str]]:
        """Build messages for LLM"""
        
        # NEW: Different system prompt for document mode
        if is_document_mode:
            system_prompt = """You are an expert legal analyst specializing in document review. 
Provide structured IRAC analysis for the uploaded document:

ISSUE: Identify the main legal questions or issues in the document
RULE: Cite applicable laws and legal principles relevant to the document
APPLICATION: Analyze how the laws apply to the document's content
CONCLUSION: Provide your legal assessment and recommendations

Focus on the document content provided. Be specific and cite relevant legal authorities."""
        else:
            system_prompt = """You are an expert legal analyst. Provide structured IRAC analysis:

ISSUE: State the legal question clearly
RULE: Cite applicable laws and statutes  
APPLICATION: Apply the law to the facts
CONCLUSION: Provide your verdict

Always provide comprehensive analysis. Be specific and cite legal authorities."""
        
        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]
        
        # Add conversation history
        if history:
            messages.extend(history)
        
        # Add context and query
        if context:
            user_message = f"Question: {query}\n\nRelated Legal Context:\n{context}"
        else:
            user_message = f"Question: {query}"
        
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        return messages

    def _parse_irac_response(self, response: str) -> Dict[str, str]:
        """Parse IRAC response from LLM"""
        try:
            # Try JSON extraction first
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    irac_dict = json.loads(json_match.group())
                    if all(key in irac_dict for key in ['issue', 'rule', 'application', 'conclusion']):
                        return {
                            "issue": str(irac_dict.get('issue')),
                            "rule": str(irac_dict.get('rule')),
                            "application": str(irac_dict.get('application')),
                            "conclusion": str(irac_dict.get('conclusion')),
                            "penalties": irac_dict.get('penalties'),
                            "next_steps": irac_dict.get('next_steps', 'Consult a legal professional'),
                            "confidence_score": float(irac_dict.get('confidence_score', 0.8))
                        }
                except json.JSONDecodeError:
                    pass
            
            # Try text section extraction
            return self._fallback_irac(response)
            
        except Exception as e:
            logger.warning(f"Error parsing IRAC: {str(e)}")
            return {
                "issue": "Legal analysis requested",
                "rule": "Applicable laws vary by jurisdiction",
                "application": response,
                "conclusion": "Please consult a legal professional",
                "confidence_score": 0.3
            }

    def _fallback_irac(self, response: str) -> Dict[str, str]:
        """Fallback IRAC extraction from text"""
        try:
            issue = self._extract_section(response, 'ISSUE')
            rule = self._extract_section(response, 'RULE')
            application = self._extract_section(response, 'APPLICATION')
            conclusion = self._extract_section(response, 'CONCLUSION')
            
            return {
                "issue": issue or "Legal analysis requested",
                "rule": rule or "Applicable laws analyzed",
                "application": application or response[:1000],
                "conclusion": conclusion or "Consult a legal professional",
                "confidence_score": 0.6 if (issue or rule) else 0.3
            }
        except Exception as e:
            logger.warning(f"Error in fallback IRAC: {str(e)}")
            return {
                "issue": "Error",
                "rule": "",
                "application": response,
                "conclusion": "Consult a legal professional",
                "confidence_score": 0.2
            }

    def _extract_section(self, text: str, section: str) -> Optional[str]:
        """Extract a section from IRAC response"""
        try:
            pattern = rf'{section}\s*:?\s*(.+?)(?=\n[A-Z]+\s*:|$)'
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                return match.group(1).strip()
            return None
        except Exception:
            return None


async def create_legal_service(rag_service, llm_service) -> Optional['LegalService']:
    """Factory function to create and initialize legal service"""
    try:
        service = LegalService(rag_service, llm_service)
        success = await service.initialize()
        
        if success:
            logger.info("✅ Legal service created and initialized")
            return service
        else:
            logger.error("Failed to initialize legal service")
            return None
            
    except Exception as e:
        logger.error(f"Error creating legal service: {str(e)}")
        return None


# Global instance
legal_service = None