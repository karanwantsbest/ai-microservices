"""
Q&A Engine using Retrieval Augmented Generation (RAG)
"""
import os
import asyncio
from typing import Dict, List, Optional
import logging
from langchain.llms import OpenAI
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from .vector_store import VectorStoreManager

logger = logging.getLogger(__name__)

class QAEngine:
    """
    Question Answering engine using RAG (Retrieval Augmented Generation)
    """
    
    def __init__(self, vector_store: VectorStoreManager):
        self.vector_store = vector_store
        self.llm_provider = os.getenv("LLM_PROVIDER", "openrouter")
        self.llm_model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
        self.api_key = os.getenv("LLM_API_KEY")
        self.llm = self._initialize_llm()
        self.qa_prompt = self._create_qa_prompt()
    
    def _initialize_llm(self):
        """Initialize LLM based on provider configuration"""
        try:
            if self.llm_provider == "openrouter":
                # OpenRouter uses OpenAI-compatible API
                return ChatOpenAI(
                    model_name=self.llm_model,
                    openai_api_key=self.api_key,
                    openai_api_base="https://openrouter.ai/api/v1",
                    temperature=0.1,
                    max_tokens=1000
                )
            elif self.llm_provider == "openai":
                return ChatOpenAI(
                    model_name=self.llm_model,
                    openai_api_key=self.api_key,
                    temperature=0.1,
                    max_tokens=1000
                )
            elif self.llm_provider == "local":
                # For local models via Ollama or similar
                from langchain.llms import Ollama
                return Ollama(
                    model=self.llm_model,
                    temperature=0.1
                )
            else:
                # Fallback to mock LLM for development
                return MockQALLM()
                
        except Exception as e:
            logger.warning(f"Failed to initialize {self.llm_provider} LLM: {e}")
            logger.info("Falling back to mock LLM for development")
            return MockQALLM()
    
    def _create_qa_prompt(self) -> PromptTemplate:
        """Create prompt template for Q&A"""
        template = """
You are a helpful AI assistant that answers questions based on the provided context.

Context Information:
{context}

Question: {question}

Instructions:
1. Answer the question based ONLY on the information provided in the context above
2. If the context doesn't contain enough information to answer the question, say "I don't have enough information in the provided context to answer this question."
3. Be concise but comprehensive in your answer
4. If you reference specific information, mention which part of the context it comes from
5. Do not make up information that isn't in the context

Answer:"""
        
        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
    
    async def answer_question(
        self, 
        question: str, 
        document_id: Optional[str] = None, 
        max_results: int = 3
    ) -> Dict:
        """
        Answer a question using RAG approach
        """
        try:
            # Step 1: Retrieve relevant context from vector store
            logger.info(f"Searching for relevant context for question: {question[:50]}...")
            
            relevant_chunks = await self.vector_store.search_similar(
                query=question,
                document_id=document_id,
                max_results=max_results
            )
            
            if not relevant_chunks:
                return {
                    "answer": "I don't have any relevant documents to answer this question. Please upload some documents first.",
                    "confidence": 0.0,
                    "sources": []
                }
            
            # Step 2: Prepare context from retrieved chunks
            context = self._prepare_context(relevant_chunks)
            
            # Step 3: Generate answer using LLM
            logger.info("Generating answer using LLM...")
            answer = await self._generate_answer(question, context)
            
            # Step 4: Calculate confidence score
            confidence = self._calculate_confidence(relevant_chunks, answer)
            
            # Step 5: Prepare source information
            sources = self._prepare_sources(relevant_chunks)
            
            return {
                "answer": answer,
                "confidence": confidence,
                "sources": sources
            }
            
        except Exception as e:
            logger.error(f"Error in Q&A processing: {e}")
            return {
                "answer": f"I encountered an error while processing your question: {str(e)}",
                "confidence": 0.0,
                "sources": []
            }
    
    def _prepare_context(self, chunks: List[Dict]) -> str:
        """Prepare context string from retrieved chunks"""
        context_parts = []
        
        for i, chunk in enumerate(chunks):
            content = chunk.get("content", "")
            metadata = chunk.get("metadata", {})
            filename = metadata.get("filename", "Unknown")
            
            context_part = f"[Source {i+1} - {filename}]\n{content}\n"
            context_parts.append(context_part)
        
        return "\n".join(context_parts)
    
    async def _generate_answer(self, question: str, context: str) -> str:
        """Generate answer using LLM"""
        try:
            if hasattr(self.llm, 'apredict'):
                # Async prediction
                answer = await self.llm.apredict(
                    self.qa_prompt.format(context=context, question=question)
                )
            else:
                # Sync prediction run in executor
                loop = asyncio.get_event_loop()
                answer = await loop.run_in_executor(
                    None, 
                    lambda: self.llm.predict(
                        self.qa_prompt.format(context=context, question=question)
                    )
                )
            
            return answer.strip()
            
        except Exception as e:
            logger.error(f"Error generating answer: {e}")
            return "I encountered an error while generating the answer. Please try again."
    
    def _calculate_confidence(self, chunks: List[Dict], answer: str) -> float:
        """Calculate confidence score for the answer"""
        if not chunks:
            return 0.0
        
        # Simple confidence calculation based on:
        # 1. Number of relevant chunks found
        # 2. Average similarity scores
        # 3. Answer length (longer answers generally indicate more context was used)
        
        avg_score = sum(chunk.get("score", 0) for chunk in chunks) / len(chunks)
        chunk_count_factor = min(len(chunks) / 3, 1.0)  # Normalize to 0-1
        answer_length_factor = min(len(answer.split()) / 50, 1.0)  # Normalize to 0-1
        
        # Weighted combination
        confidence = (avg_score * 0.5 + chunk_count_factor * 0.3 + answer_length_factor * 0.2)
        
        # Ensure confidence is between 0 and 1
        return max(0.0, min(1.0, confidence))
    
    def _prepare_sources(self, chunks: List[Dict]) -> List[Dict]:
        """Prepare source information for the response"""
        sources = []
        
        for chunk in chunks:
            metadata = chunk.get("metadata", {})
            source = {
                "filename": metadata.get("filename", "Unknown"),
                "chunk_index": metadata.get("chunk_index", 0),
                "score": chunk.get("score", 0.0),
                "content_preview": chunk.get("content", "")[:200] + "..." if len(chunk.get("content", "")) > 200 else chunk.get("content", "")
            }
            sources.append(source)
        
        return sources


class MockQALLM:
    """Mock LLM for Q&A development/testing"""
    
    def predict(self, prompt: str) -> str:
        # Extract question from prompt
        question_start = prompt.find("Question: ") + 10
        question_end = prompt.find("\n", question_start)
        question = prompt[question_start:question_end] if question_end != -1 else prompt[question_start:]
        
        # Extract context
        context_start = prompt.find("Context Information:\n") + 21
        context_end = prompt.find("\nQuestion: ")
        context = prompt[context_start:context_end] if context_end != -1 else ""
        
        # Generate a simple mock answer
        if context.strip():
            return f"[MOCK ANSWER] Based on the provided context, here's what I found related to '{question}': {context[:200]}... This is a mock response for development purposes."
        else:
            return f"[MOCK ANSWER] I don't have enough context to answer the question '{question}'. This is a mock response for development purposes."
    
    async def apredict(self, prompt: str) -> str:
        return self.predict(prompt)