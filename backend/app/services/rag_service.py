"""
RAG Service - ChromaDB Integration (FIXED for ChromaDB 0.5+)
Handles vector database operations for legal document retrieval
"""

import os
import logging
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime

import chromadb
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class RAGService:
    """Vector database service for legal document retrieval using ChromaDB"""

    def __init__(self, persist_dir: str = "./data/chroma", 
                 model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize RAG Service
        
        Args:
            persist_dir: Directory for ChromaDB persistence
            model_name: SentenceTransformer model for embeddings
        """
        self.persist_dir = Path(persist_dir)
        self.model_name = model_name
        self.client = None
        self.collection = None
        self.embedding_model = None
        self.initialized = False

    async def initialize(self) -> bool:
        """Initialize ChromaDB with correct 0.5+ API"""
        try:
            logger.info("Initializing RAG Service...")
            
            # Create persist directory
            self.persist_dir.mkdir(parents=True, exist_ok=True)
            
            # Suppress ChromaDB telemetry
            os.environ["CHROMA_TELEMETRY_IMPL"] = "none"
            
            # NEW ChromaDB 0.5+ API - Use PersistentClient directly
            # This replaces the deprecated Client() with Settings approach
            self.client = chromadb.PersistentClient(
                path=str(self.persist_dir)
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="legal_sections",
                metadata={"hnsw:space": "cosine"}
            )
            
            # Initialize embedding model
            logger.info(f"Loading embedding model: {self.model_name}")
            self.embedding_model = SentenceTransformer(self.model_name)
            
            self.initialized = True
            logger.info("✅ RAG Service initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize RAG Service: {str(e)}")
            return False

    async def add_legal_document(
        self, 
        section_id: str, 
        content: str, 
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Add a single legal document/section
        
        Args:
            section_id: Unique identifier for the section
            content: Text content of the legal section
            metadata: Additional metadata about the document
            
        Returns:
            Status dictionary
        """
        try:
            if not self.initialized:
                return {"status": "error", "message": "RAG service not initialized"}
            
            if not section_id or not content:
                return {"status": "error", "message": "section_id and content required"}
            
            logger.info(f"Adding document: {section_id}")
            
            # Generate embedding
            embedding = self.embedding_model.encode(content).tolist()
            
            # Prepare metadata
            doc_metadata = metadata or {}
            doc_metadata["section_id"] = section_id
            doc_metadata["added_at"] = datetime.now().isoformat()
            
            # Add to collection
            self.collection.add(
                ids=[section_id],
                embeddings=[embedding],
                documents=[content],
                metadatas=[doc_metadata]
            )
            
            logger.info(f"✅ Successfully added document: {section_id}")
            return {
                "status": "success",
                "section_id": section_id,
                "message": f"Document {section_id} added successfully"
            }
            
        except Exception as e:
            logger.error(f"❌ Error adding document {section_id}: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def add_documents_batch(
        self, 
        documents: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Add multiple documents efficiently
        
        Args:
            documents: List of dicts with 'section_id', 'content', 'metadata'
            
        Returns:
            Status with count of added documents
        """
        try:
            if not self.initialized:
                return {"status": "error", "message": "RAG service not initialized"}
            
            if not documents:
                return {"status": "error", "message": "documents list is empty"}
            
            added_count = 0
            errors = []
            
            for doc in documents:
                try:
                    section_id = doc.get("section_id")
                    content = doc.get("content")
                    metadata = doc.get("metadata", {})
                    
                    if not section_id or not content:
                        continue
                    
                    # Generate embedding
                    embedding = self.embedding_model.encode(content).tolist()
                    
                    # Prepare metadata
                    doc_metadata = metadata or {}
                    doc_metadata["section_id"] = section_id
                    doc_metadata["added_at"] = datetime.now().isoformat()
                    
                    # Add to collection
                    self.collection.add(
                        ids=[section_id],
                        embeddings=[embedding],
                        documents=[content],
                        metadatas=[doc_metadata]
                    )
                    
                    added_count += 1
                    
                except Exception as e:
                    logger.warning(f"Error adding document: {str(e)}")
                    errors.append({"section_id": doc.get("section_id"), "error": str(e)})
            
            logger.info(f"✅ Batch added {added_count} documents")
            
            return {
                "status": "success",
                "added_count": added_count,
                "total_attempted": len(documents),
                "errors": errors if errors else None
            }
            
        except Exception as e:
            logger.error(f"❌ Error in batch add: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def search(
        self, 
        query: str, 
        limit: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant legal sections
        
        Args:
            query: Search query string
            limit: Maximum number of results to return
            
        Returns:
            List of formatted search results with relevance scores
        """
        try:
            if not self.initialized:
                logger.warning("RAG service not initialized")
                return []
            
            if not query or not isinstance(query, str):
                logger.warning("Invalid query format")
                return []
            
            logger.info(f"Searching for: {query[:50]}...")
            
            # Generate query embedding
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=limit,
                include=["documents", "metadatas", "distances"]
            )
            
            # Parse results with SAFE nested list extraction
            formatted_results = []
            
            try:
                # ChromaDB returns nested lists: ids[0], documents[0], etc.
                ids_list = results.get("ids", [])
                docs_list = results.get("documents", [])
                metas_list = results.get("metadatas", [])
                dists_list = results.get("distances", [])
                
                # Safe extraction - check types and lengths
                if (isinstance(ids_list, list) and len(ids_list) > 0 and
                    isinstance(ids_list[0], list)):
                    ids = ids_list[0] if len(ids_list) > 0 else []
                else:
                    ids = ids_list
                
                if (isinstance(docs_list, list) and len(docs_list) > 0 and
                    isinstance(docs_list[0], list)):
                    docs = docs_list[0] if len(docs_list) > 0 else []
                else:
                    docs = docs_list
                
                if (isinstance(metas_list, list) and len(metas_list) > 0 and
                    isinstance(metas_list[0], list)):
                    metas = metas_list[0] if len(metas_list) > 0 else []
                else:
                    metas = metas_list
                
                if (isinstance(dists_list, list) and len(dists_list) > 0 and
                    isinstance(dists_list[0], list)):
                    dists = dists_list[0] if len(dists_list) > 0 else []
                else:
                    dists = dists_list
                
                # Build formatted results
                for i in range(len(ids)):
                    if i < len(docs) and i < len(metas) and i < len(dists):
                        # Convert distance to relevance score (0-1)
                        distance = dists[i] if isinstance(dists[i], (int, float)) else 0
                        relevance_score = max(0, 1 - (distance / 2))
                        
                        result = {
                            "section_id": ids[i] if isinstance(ids[i], str) else str(ids[i]),
                            "content": docs[i] if isinstance(docs[i], str) else str(docs[i]),
                            "metadata": metas[i] if isinstance(metas[i], dict) else {},
                            "relevance_score": float(relevance_score)
                        }
                        formatted_results.append(result)
                
            except (IndexError, TypeError) as e:
                logger.warning(f"Error parsing nested results: {str(e)}")
                return []
            
            logger.info(f"Found {len(formatted_results)} results")
            return formatted_results
            
        except Exception as e:
            logger.error(f"❌ Error searching: {str(e)}")
            return []

    async def get_stats(self) -> Dict[str, Any]:
        """Get database statistics - FIXED for ChromaDB count() returning int"""
        try:
            if not self.initialized:
                return {"status": "not_initialized", "document_count": 0}
            
            count = self.collection.count()
            
            # Ensure count is an integer
            if isinstance(count, int):
                doc_count = count
            else:
                try:
                    doc_count = int(count)
                except (ValueError, TypeError):
                    doc_count = 0
            
            return {
                "status": "ok",
                "document_count": doc_count,
                "collection_name": "legal_sections",
                "model": self.model_name,
                "persist_dir": str(self.persist_dir),
                "initialized": self.initialized
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting stats: {str(e)}")
            return {"status": "error", "message": str(e)}


# Global instance
rag_service = RAGService()