from backend.utils.llm_utils import llm_manager, vector_store_manager
from backend.utils.document_utils import DocumentProcessor
from backend.models.schemas import QARequest, QAResponse, DocumentUploadRequest, DocumentInfo
import logging
import uuid
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class DocumentQAService:
    """Service for Q&A over documents using RAG (Retrieval Augmented Generation)"""
    
    def __init__(self):
        self.document_processor = DocumentProcessor()
        self.documents_db = {}  # Simple in-memory storage for demo
    
    def upload_document(self, request: DocumentUploadRequest) -> DocumentInfo:
        """Upload and process a document for Q&A"""
        try:
            # Process the document
            processed_doc = self.document_processor.process_document(
                request.file_content,
                request.file_type,
                request.filename
            )
            
            # Generate unique document ID
            doc_id = str(uuid.uuid4())
            
            # Add to vector store
            chunk_count = vector_store_manager.add_documents(
                texts=[processed_doc['text']],
                metadatas=[{
                    'document_id': doc_id,
                    'filename': request.filename,
                    'file_type': request.file_type,
                    'upload_timestamp': datetime.now().isoformat()
                }]
            )
            
            # Store document info
            doc_info = DocumentInfo(
                id=doc_id,
                filename=request.filename,
                file_type=request.file_type,
                upload_timestamp=datetime.now(),
                chunk_count=chunk_count
            )
            
            self.documents_db[doc_id] = {
                'info': doc_info,
                'text': processed_doc['text']
            }
            
            logger.info(f"Document uploaded successfully: {doc_id}")
            return doc_info
        
        except Exception as e:
            logger.error(f"Error uploading document: {e}")
            raise
    
    def answer_question(self, request: QARequest) -> QAResponse:
        """Answer a question based on uploaded documents"""
        try:
            # Search for relevant documents
            search_results = vector_store_manager.similarity_search(
                request.question,
                k=request.max_results
            )
            
            if not search_results:
                return QAResponse(
                    answer="I couldn't find any relevant information in the uploaded documents to answer your question.",
                    confidence_score=0.0,
                    sources=[],
                    timestamp=datetime.now()
                )
            
            # Prepare context from search results
            context_pieces = []
            sources = []
            
            for doc, score in search_results:
                context_pieces.append(doc.page_content)
                
                # Extract source information
                metadata = doc.metadata
                sources.append({
                    'document_id': metadata.get('document_id', 'unknown'),
                    'filename': metadata.get('filename', 'unknown'),
                    'chunk_index': metadata.get('chunk_index', 0),
                    'relevance_score': float(1 - score)  # Convert distance to relevance
                })
            
            context = "\n\n".join(context_pieces)
            
            # Generate answer using LLM
            prompt = f"""
Based on the following context from uploaded documents, please answer the question.
If the answer cannot be found in the context, please say so clearly.

Context:
{context}

Question: {request.question}

Answer:"""
            
            answer = llm_manager.generate_completion(prompt)
            
            # Calculate confidence score based on relevance of sources
            avg_relevance = sum(source['relevance_score'] for source in sources) / len(sources) if sources else 0
            confidence_score = min(max(avg_relevance, 0.0), 1.0)
            
            return QAResponse(
                answer=answer.strip(),
                confidence_score=confidence_score,
                sources=sources,
                timestamp=datetime.now()
            )
        
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            raise
    
    def get_document_info(self, document_id: str) -> DocumentInfo:
        """Get information about a specific document"""
        if document_id not in self.documents_db:
            raise ValueError(f"Document with ID {document_id} not found")
        
        return self.documents_db[document_id]['info']
    
    def list_documents(self) -> List[DocumentInfo]:
        """List all uploaded documents"""
        return [doc_data['info'] for doc_data in self.documents_db.values()]
    
    def delete_document(self, document_id: str) -> bool:
        """Delete a document and its chunks from the system"""
        try:
            if document_id not in self.documents_db:
                raise ValueError(f"Document with ID {document_id} not found")
            
            # Remove from local storage
            del self.documents_db[document_id]
            
            # Note: In a production system, you would also remove from vector store
            # This requires implementing document deletion in the vector store
            
            logger.info(f"Document deleted successfully: {document_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            raise
    
    def generate_document_summary(self, document_id: str) -> str:
        """Generate a summary for a specific document"""
        try:
            if document_id not in self.documents_db:
                raise ValueError(f"Document with ID {document_id} not found")
            
            document_text = self.documents_db[document_id]['text']
            
            prompt = f"""
Please provide a concise summary of the following document:

{document_text}

Summary:"""
            
            summary = llm_manager.generate_completion(prompt)
            
            # Update document info with summary
            self.documents_db[document_id]['info'].summary = summary.strip()
            
            return summary.strip()
        
        except Exception as e:
            logger.error(f"Error generating document summary: {e}")
            raise

# Global service instance
document_qa_service = DocumentQAService()