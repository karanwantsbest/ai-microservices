"""
Vector store management using ChromaDB for document storage and retrieval
"""
import os
import asyncio
import uuid
from typing import List, Dict, Optional
import logging
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

# ChromaDB and embeddings imports
try:
    import chromadb
    from chromadb.config import Settings
except ImportError:
    chromadb = None

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

logger = logging.getLogger(__name__)

class VectorStoreManager:
    """
    Manages document storage and retrieval using ChromaDB
    """
    
    def __init__(self):
        self.chroma_db_path = os.getenv("CHROMA_DB_PATH", "./chroma_db")
        self.collection_name = "documents"
        self.chunk_size = int(os.getenv("CHUNK_SIZE", "1000"))
        self.chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "200"))
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""]
        )
        
        # Initialize ChromaDB client and collection
        self.client = None
        self.collection = None
        self.embedding_function = None
        self._initialize_storage()
    
    def _initialize_storage(self):
        """Initialize ChromaDB client and collection"""
        try:
            if not chromadb:
                logger.warning("ChromaDB not available, using mock storage")
                self.client = MockChromaClient()
                self.collection = self.client.get_or_create_collection(self.collection_name)
                return
            
            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=self.chroma_db_path,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Initialize embedding function
            self.embedding_function = self._get_embedding_function()
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function
            )
            
            logger.info(f"ChromaDB initialized at {self.chroma_db_path}")
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            # Fallback to mock storage
            self.client = MockChromaClient()
            self.collection = self.client.get_or_create_collection(self.collection_name)
    
    def _get_embedding_function(self):
        """Get embedding function for ChromaDB"""
        try:
            if SentenceTransformer:
                # Use sentence-transformers for embeddings
                return chromadb.utils.embedding_functions.SentenceTransformerEmbeddingFunction(
                    model_name="all-MiniLM-L6-v2"
                )
            else:
                # Fallback to default embedding function
                logger.warning("sentence-transformers not available, using default embeddings")
                return chromadb.utils.embedding_functions.DefaultEmbeddingFunction()
        except Exception as e:
            logger.error(f"Error creating embedding function: {e}")
            return None
    
    async def add_document(self, document_id: str, text: str, metadata: Dict) -> int:
        """
        Add a document to the vector store
        """
        try:
            # Split text into chunks
            chunks = self.text_splitter.split_text(text)
            
            if not chunks:
                raise ValueError("No text chunks created from document")
            
            # Prepare data for ChromaDB
            chunk_ids = []
            chunk_texts = []
            chunk_metadatas = []
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{document_id}_chunk_{i}"
                chunk_ids.append(chunk_id)
                chunk_texts.append(chunk)
                
                # Add chunk metadata
                chunk_metadata = metadata.copy()
                chunk_metadata.update({
                    "document_id": document_id,
                    "chunk_index": i,
                    "chunk_id": chunk_id,
                    "total_chunks": len(chunks)
                })
                chunk_metadatas.append(chunk_metadata)
            
            # Add to ChromaDB collection
            await self._add_to_collection(chunk_ids, chunk_texts, chunk_metadatas)
            
            logger.info(f"Added {len(chunks)} chunks for document {document_id}")
            return len(chunks)
            
        except Exception as e:
            logger.error(f"Error adding document to vector store: {e}")
            raise
    
    async def _add_to_collection(self, ids: List[str], documents: List[str], metadatas: List[Dict]):
        """Add documents to ChromaDB collection"""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self.collection.add(
                    ids=ids,
                    documents=documents,
                    metadatas=metadatas
                )
            )
        except Exception as e:
            logger.error(f"Error adding to ChromaDB collection: {e}")
            raise
    
    async def search_similar(self, query: str, document_id: Optional[str] = None, max_results: int = 5) -> List[Dict]:
        """
        Search for similar documents/chunks
        """
        try:
            # Prepare where clause for filtering
            where_clause = {}
            if document_id:
                where_clause["document_id"] = document_id
            
            # Perform similarity search
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None,
                lambda: self.collection.query(
                    query_texts=[query],
                    n_results=max_results,
                    where=where_clause if where_clause else None
                )
            )
            
            # Format results
            formatted_results = []
            if results and "documents" in results and results["documents"]:
                documents = results["documents"][0]
                metadatas = results.get("metadatas", [None])[0] or []
                distances = results.get("distances", [None])[0] or []
                
                for i, doc in enumerate(documents):
                    metadata = metadatas[i] if i < len(metadatas) else {}
                    distance = distances[i] if i < len(distances) else 1.0
                    
                    formatted_results.append({
                        "content": doc,
                        "metadata": metadata,
                        "score": 1.0 - distance  # Convert distance to similarity score
                    })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            return []
    
    async def list_documents(self) -> List[Dict]:
        """
        List all documents in the vector store
        """
        try:
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None,
                lambda: self.collection.get()
            )
            
            # Group by document_id
            documents = {}
            if results and "metadatas" in results:
                for metadata in results["metadatas"]:
                    if metadata and "document_id" in metadata:
                        doc_id = metadata["document_id"]
                        if doc_id not in documents:
                            documents[doc_id] = {
                                "document_id": doc_id,
                                "filename": metadata.get("filename", "Unknown"),
                                "file_type": metadata.get("file_type", "Unknown"),
                                "upload_timestamp": metadata.get("upload_timestamp", "Unknown"),
                                "chunk_count": 0
                            }
                        documents[doc_id]["chunk_count"] += 1
            
            return list(documents.values())
            
        except Exception as e:
            logger.error(f"Error listing documents: {e}")
            return []
    
    async def delete_document(self, document_id: str) -> bool:
        """
        Delete a document and all its chunks
        """
        try:
            loop = asyncio.get_event_loop()
            
            # Get all chunks for this document
            results = await loop.run_in_executor(
                None,
                lambda: self.collection.get(
                    where={"document_id": document_id}
                )
            )
            
            if results and "ids" in results and results["ids"]:
                # Delete all chunks
                await loop.run_in_executor(
                    None,
                    lambda: self.collection.delete(ids=results["ids"])
                )
                logger.info(f"Deleted {len(results['ids'])} chunks for document {document_id}")
                return True
            else:
                logger.warning(f"No chunks found for document {document_id}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            return False
    
    async def get_document_info(self, document_id: str) -> Optional[Dict]:
        """
        Get information about a specific document
        """
        try:
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None,
                lambda: self.collection.get(
                    where={"document_id": document_id}
                )
            )
            
            if results and "metadatas" in results and results["metadatas"]:
                metadata = results["metadatas"][0]
                return {
                    "document_id": document_id,
                    "filename": metadata.get("filename", "Unknown"),
                    "file_type": metadata.get("file_type", "Unknown"),
                    "upload_timestamp": metadata.get("upload_timestamp", "Unknown"),
                    "chunk_count": len(results["metadatas"])
                }
            return None
            
        except Exception as e:
            logger.error(f"Error getting document info: {e}")
            return None


class MockChromaClient:
    """Mock ChromaDB client for development/testing"""
    
    def __init__(self):
        self.collections = {}
    
    def get_or_create_collection(self, name, embedding_function=None):
        if name not in self.collections:
            self.collections[name] = MockCollection(name)
        return self.collections[name]


class MockCollection:
    """Mock ChromaDB collection"""
    
    def __init__(self, name):
        self.name = name
        self.data = {
            "ids": [],
            "documents": [],
            "metadatas": []
        }
    
    def add(self, ids, documents, metadatas):
        self.data["ids"].extend(ids)
        self.data["documents"].extend(documents)
        self.data["metadatas"].extend(metadatas)
    
    def query(self, query_texts, n_results=5, where=None):
        # Simple mock search - return first n_results
        documents = self.data["documents"][:n_results]
        metadatas = self.data["metadatas"][:n_results]
        distances = [0.5] * len(documents)  # Mock distances
        
        return {
            "documents": [documents],
            "metadatas": [metadatas],
            "distances": [distances]
        }
    
    def get(self, where=None):
        if where and "document_id" in where:
            # Filter by document_id
            filtered_data = {"ids": [], "documents": [], "metadatas": []}
            for i, metadata in enumerate(self.data["metadatas"]):
                if metadata.get("document_id") == where["document_id"]:
                    filtered_data["ids"].append(self.data["ids"][i])
                    filtered_data["documents"].append(self.data["documents"][i])
                    filtered_data["metadatas"].append(metadata)
            return filtered_data
        return self.data
    
    def delete(self, ids):
        for id_to_delete in ids:
            if id_to_delete in self.data["ids"]:
                index = self.data["ids"].index(id_to_delete)
                self.data["ids"].pop(index)
                self.data["documents"].pop(index)
                self.data["metadatas"].pop(index)