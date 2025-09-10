from backend.utils.llm_utils import llm_manager
from backend.utils.document_utils import TextProcessor
from backend.models.schemas import TextSummarizationRequest, TextSummarizationResponse
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class TextSummarizationService:
    """Service for text summarization using LangChain and LLMs"""
    
    def __init__(self):
        self.text_processor = TextProcessor()
    
    def summarize_text(self, request: TextSummarizationRequest) -> TextSummarizationResponse:
        """Summarize text using the specified method"""
        try:
            # Clean the input text
            cleaned_text = self.text_processor.clean_text(request.text)
            original_length = len(cleaned_text)
            
            # Choose summarization method
            if request.summary_type == "extractive":
                summary = self._extractive_summarization(cleaned_text, request)
            else:
                summary = self._abstractive_summarization(cleaned_text, request)
            
            summary_length = len(summary)
            compression_ratio = round((1 - summary_length / original_length) * 100, 2) if original_length > 0 else 0
            
            return TextSummarizationResponse(
                summary=summary,
                original_length=original_length,
                summary_length=summary_length,
                compression_ratio=compression_ratio,
                timestamp=datetime.now()
            )
        
        except Exception as e:
            logger.error(f"Error in text summarization: {e}")
            raise
    
    def _abstractive_summarization(self, text: str, request: TextSummarizationRequest) -> str:
        """Perform abstractive summarization using LLM"""
        try:
            prompt = f"""
Please provide a concise summary of the following text. 
The summary should be between {request.min_length} and {request.max_length} words.
Focus on the main ideas and key points.

Text to summarize:
{text}

Summary:"""
            
            summary = llm_manager.generate_completion(prompt)
            return summary.strip()
        
        except Exception as e:
            logger.error(f"Error in abstractive summarization: {e}")
            # Fallback to extractive if LLM fails
            return self._extractive_summarization(text, request)
    
    def _extractive_summarization(self, text: str, request: TextSummarizationRequest) -> str:
        """Perform extractive summarization by selecting key sentences"""
        try:
            sentences = self.text_processor.split_text_into_sentences(text)
            
            if len(sentences) <= 3:
                return text
            
            # Simple extractive approach: take first, middle, and important sentences
            summary_sentences = []
            
            # Add first sentence
            if sentences:
                summary_sentences.append(sentences[0])
            
            # Add middle sentences based on length
            target_sentences = min(5, max(2, len(sentences) // 3))
            step = max(1, len(sentences) // target_sentences)
            
            for i in range(step, len(sentences), step):
                if len(summary_sentences) < target_sentences:
                    summary_sentences.append(sentences[i])
            
            summary = ' '.join(summary_sentences)
            
            # Truncate if too long
            words = summary.split()
            if len(words) > request.max_length:
                summary = ' '.join(words[:request.max_length]) + '...'
            
            return summary
        
        except Exception as e:
            logger.error(f"Error in extractive summarization: {e}")
            # Ultimate fallback
            words = text.split()
            if len(words) > request.max_length:
                return ' '.join(words[:request.max_length]) + '...'
            return text
    
    def batch_summarize(self, texts: list, request: TextSummarizationRequest) -> list:
        """Summarize multiple texts"""
        try:
            summaries = []
            for text in texts:
                individual_request = TextSummarizationRequest(
                    text=text,
                    max_length=request.max_length,
                    min_length=request.min_length,
                    summary_type=request.summary_type
                )
                summary = self.summarize_text(individual_request)
                summaries.append(summary)
            return summaries
        except Exception as e:
            logger.error(f"Error in batch summarization: {e}")
            raise

# Global service instance
text_summarization_service = TextSummarizationService()