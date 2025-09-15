"""
Text Summarization Service Package
"""
from .api import app
from .summarizer import TextSummarizer
from .document_processor import DocumentProcessor

__all__ = ["app", "TextSummarizer", "DocumentProcessor"]