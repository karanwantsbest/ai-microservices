"""
"""
Text summarization using LangChain and various LLM providers
"""
import os
import asyncio
from typing import Optional
try:
    # Try new LangChain imports first
    from langchain_openai import ChatOpenAI
    from langchain_community.llms import Ollama
except ImportError:
    # Fallback to older imports
    from langchain.chat_models import ChatOpenAI
    from langchain.llms import Ollama

from langchain.schema import HumanMessage
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains.summarize import load_summarize_chain
from langchain.prompts import PromptTemplate
import logging

logger = logging.getLogger(__name__)

class TextSummarizer:
    """
    Text summarization service using LangChain
    """
    
    def __init__(self):
        self.llm_provider = os.getenv("LLM_PROVIDER", "openrouter")
        self.llm_model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
        self.api_key = os.getenv("LLM_API_KEY")
        self.llm = self._initialize_llm()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )
    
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
                    max_tokens=500
                )
            elif self.llm_provider == "openai":
                return ChatOpenAI(
                    model_name=self.llm_model,
                    openai_api_key=self.api_key,
                    temperature=0.1,
                    max_tokens=500
                )
            elif self.llm_provider == "local":
                # For local models via Ollama or similar
                from langchain.llms import Ollama
                return Ollama(
                    model=self.llm_model,
                    temperature=0.1
                )
            else:
                # Fallback to a mock summarizer for development
                return MockLLM()
                
        except Exception as e:
            logger.warning(f"Failed to initialize {self.llm_provider} LLM: {e}")
            logger.info("Falling back to mock summarizer for development")
            return MockLLM()
    
    def _get_summary_prompt(self, style: str = "concise") -> PromptTemplate:
        """Get summarization prompt based on style"""
        
        prompts = {
            "concise": """
            Please provide a concise summary of the following text.
            Focus on the main points and key information.
            Keep the summary brief and to the point.
            
            Text: {text}
            
            Concise Summary:""",
            
            "detailed": """
            Please provide a detailed summary of the following text.
            Include the main points, supporting details, and key insights.
            Maintain the logical flow and structure of the original text.
            
            Text: {text}
            
            Detailed Summary:""",
            
            "bullet_points": """
            Please summarize the following text as bullet points.
            Extract the key points and present them as a bulleted list.
            Each bullet should capture an important concept or fact.
            
            Text: {text}
            
            Summary (bullet points):
            •"""
        }
        
        prompt_text = prompts.get(style, prompts["concise"])
        return PromptTemplate(template=prompt_text, input_variables=["text"])
    
    async def summarize_text(self, text: str, max_length: int = 150, style: str = "concise") -> str:
        """
        Summarize text using LangChain
        """
        try:
            # For very long texts, split into chunks and use map-reduce summarization
            if len(text) > 4000:
                return await self._summarize_long_text(text, max_length, style)
            else:
                return await self._summarize_short_text(text, max_length, style)
                
        except Exception as e:
            logger.error(f"Summarization error: {e}")
            # Fallback to simple truncation
            words = text.split()
            if len(words) <= max_length:
                return text
            return " ".join(words[:max_length]) + "..."
    
    async def _summarize_short_text(self, text: str, max_length: int, style: str) -> str:
        """Summarize short text directly"""
        try:
            prompt = self._get_summary_prompt(style)
            
            if hasattr(self.llm, 'apredict'):
                # Async prediction
                summary = await self.llm.apredict(
                    prompt.format(text=text)
                )
            else:
                # Sync prediction run in executor
                loop = asyncio.get_event_loop()
                summary = await loop.run_in_executor(
                    None, 
                    lambda: self.llm.predict(prompt.format(text=text))
                )
            
            return summary.strip()
            
        except Exception as e:
            logger.error(f"Error in short text summarization: {e}")
            raise
    
    async def _summarize_long_text(self, text: str, max_length: int, style: str) -> str:
        """Summarize long text using map-reduce approach"""
        try:
            # Split text into chunks
            docs = self.text_splitter.create_documents([text])
            
            # Use LangChain's summarize chain with map-reduce
            prompt = self._get_summary_prompt(style)
            
            chain = load_summarize_chain(
                self.llm,
                chain_type="map_reduce",
                map_prompt=prompt,
                combine_prompt=prompt,
                verbose=False
            )
            
            # Run summarization
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: chain.run(docs)
            )
            
            return result.strip()
            
        except Exception as e:
            logger.error(f"Error in long text summarization: {e}")
            # Fallback to chunked summarization
            return await self._fallback_chunked_summary(text, max_length, style)
    
    async def _fallback_chunked_summary(self, text: str, max_length: int, style: str) -> str:
        """Fallback chunked summarization"""
        chunks = self.text_splitter.split_text(text)
        summaries = []
        
        for chunk in chunks[:3]:  # Limit to first 3 chunks
            try:
                summary = await self._summarize_short_text(chunk, max_length // 3, style)
                summaries.append(summary)
            except Exception as e:
                logger.warning(f"Failed to summarize chunk: {e}")
                continue
        
        return " ".join(summaries)


class MockLLM:
    """Mock LLM for development/testing when real LLM is not available"""
    
    def predict(self, prompt: str) -> str:
        # Simple extractive summary - take first few sentences
        text_start = prompt.find("Text: ") + 6
        text_end = prompt.find("\n\n", text_start)
        if text_end == -1:
            text = prompt[text_start:]
        else:
            text = prompt[text_start:text_end]
        
        sentences = text.split('. ')
        # Return first 2-3 sentences as summary
        summary_sentences = sentences[:3] if len(sentences) > 3 else sentences
        summary = '. '.join(summary_sentences)
        
        if not summary.endswith('.'):
            summary += '.'
            
        return f"[MOCK SUMMARY] {summary}"
    
    async def apredict(self, prompt: str) -> str:
        return self.predict(prompt)