"""
User-specific RAG Database Manager
Handles document ingestion, embedding, and retrieval for individual users
"""

import os
import json
import hashlib
import uuid
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import logging
from dataclasses import dataclass, asdict

# For document processing and embeddings
import requests
from pathlib import Path

@dataclass
class Document:
    id: str
    user_id: int
    title: str
    content: str
    source: str  # file, url, text_input
    file_type: str  # txt, pdf, docx, url, etc
    created_at: str
    updated_at: str
    tags: List[str] = None
    metadata: Dict[str, Any] = None
    embedding_id: str = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.metadata is None:
            self.metadata = {}

@dataclass
class SearchResult:
    document_id: str
    title: str
    content: str
    similarity_score: float
    source: str
    metadata: Dict[str, Any] = None

class UserRAGManager:
    def __init__(self, user_id: int, security_manager, ollama_host: str = "http://localhost:11434"):
        self.user_id = user_id
        self.security_manager = security_manager
        self.ollama_host = ollama_host
        
        # Verify user is authorized
        if not security_manager.is_user_authorized(user_id):
            raise PermissionError(f"User {user_id} not authorized")
        
        self.user_rag_path = security_manager.get_user_rag_path(user_id)
        self.documents_dir = os.path.join(self.user_rag_path, "documents")
        self.embeddings_dir = os.path.join(self.user_rag_path, "embeddings")
        self.metadata_dir = os.path.join(self.user_rag_path, "metadata")
        
        # Load configuration
        self.config = self._load_rag_config()
        
        # Initialize document storage
        self.documents: Dict[str, Document] = {}
        self.embeddings: Dict[str, List[float]] = {}
        
        # Load existing documents
        self._load_documents()
        
        # Setup logging
        self.logger = self._setup_logging()
        
        print(f"RAG Manager initialized for user {user_id} with {len(self.documents)} documents")
    
    def _load_rag_config(self) -> Dict:
        """Load RAG configuration for this user"""
        config_path = os.path.join(self.user_rag_path, "config.json")
        
        default_config = {
            "embedding_model": "nomic-embed-text",
            "chunk_size": 1000,
            "chunk_overlap": 200,
            "max_documents": 1000,
            "max_file_size_mb": 10,
            "allowed_file_types": [".txt", ".pdf", ".docx", ".md", ".json", ".csv"],
            "similarity_threshold": 0.7,
            "max_search_results": 10
        }
        
        try:
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    return {**default_config, **config}
            else:
                return default_config
        except Exception as e:
            print(f"⚠️ Error loading RAG config: {e}")
            return default_config
    
    def _setup_logging(self):
        """Setup user-specific RAG logging"""
        log_dir = os.path.join(self.user_rag_path, "logs")
        os.makedirs(log_dir, exist_ok=True)
        
        logger = logging.getLogger(f'rag_user_{self.user_id}')
        logger.setLevel(logging.INFO)
        
        # Create file handler
        log_file = os.path.join(log_dir, f"rag_{datetime.now().strftime('%Y%m%d')}.log")
        handler = logging.FileHandler(log_file)
        
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def _load_documents(self):
        """Load existing documents from storage"""
        metadata_file = os.path.join(self.metadata_dir, "documents.json")
        
        try:
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    docs_data = json.load(f)
                    
                for doc_id, doc_data in docs_data.items():
                    self.documents[doc_id] = Document(**doc_data)
                    
            # Load embeddings
            embeddings_file = os.path.join(self.embeddings_dir, "embeddings.json")
            if os.path.exists(embeddings_file):
                with open(embeddings_file, 'r') as f:
                    self.embeddings = json.load(f)
                    
        except Exception as e:
            print(f"⚠️ Error loading documents: {e}")
            self.documents = {}
            self.embeddings = {}
    
    def _save_documents(self):
        """Save documents metadata to storage"""
        try:
            metadata_file = os.path.join(self.metadata_dir, "documents.json")
            
            # Convert documents to serializable format
            docs_data = {}
            for doc_id, doc in self.documents.items():
                docs_data[doc_id] = asdict(doc)
            
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(docs_data, f, indent=2, ensure_ascii=False)
            
            # Save embeddings
            embeddings_file = os.path.join(self.embeddings_dir, "embeddings.json")
            with open(embeddings_file, 'w') as f:
                json.dump(self.embeddings, f)
                
        except Exception as e:
            print(f"⚠️ Error saving documents: {e}")
    
    def add_document(self, title: str, content: str, source: str = "text_input", 
                    file_type: str = "txt", tags: List[str] = None, 
                    metadata: Dict[str, Any] = None) -> str:
        """Add a document to the user's RAG database"""
        
        # Check limits
        if len(self.documents) >= self.config["max_documents"]:
            raise ValueError(f"Maximum documents limit ({self.config['max_documents']}) reached")
        
        # Generate document ID
        doc_id = str(uuid.uuid4())
        
        # Create document
        document = Document(
            id=doc_id,
            user_id=self.user_id,
            title=title,
            content=content,
            source=source,
            file_type=file_type,
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            tags=tags or [],
            metadata=metadata or {}
        )
        
        # Generate embedding
        try:
            embedding = self._generate_embedding(content)
            document.embedding_id = doc_id
            self.embeddings[doc_id] = embedding
            
            # Store document content in file
            content_file = os.path.join(self.documents_dir, f"{doc_id}.txt")
            with open(content_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # Add to documents
            self.documents[doc_id] = document
            
            # Save to persistent storage
            self._save_documents()
            
            self.logger.info(f"Added document: {title} (ID: {doc_id})")
            print(f"Added document: {title}")
            
            return doc_id
            
        except Exception as e:
            print(f"❌ Error adding document: {e}")
            raise e
    
    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text using Ollama"""
        try:
            response = requests.post(
                f"{self.ollama_host}/api/embeddings",
                json={
                    "model": self.config["embedding_model"],
                    "prompt": text
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["embedding"]
            else:
                raise Exception(f"Embedding API error: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"⚠️ Error generating embedding: {e}")
            # Return dummy embedding as fallback
            return [0.0] * 384  # nomic-embed-text dimension
    
    def search_documents(self, query: str, max_results: int = None) -> List[SearchResult]:
        """Search documents using semantic similarity"""
        
        if not self.documents:
            return []
        
        max_results = max_results or self.config["max_search_results"]
        
        try:
            # Generate query embedding
            query_embedding = self._generate_embedding(query)
            
            # Calculate similarities
            similarities = []
            for doc_id, doc in self.documents.items():
                if doc_id in self.embeddings:
                    similarity = self._cosine_similarity(query_embedding, self.embeddings[doc_id])
                    
                    if similarity >= self.config["similarity_threshold"]:
                        similarities.append((doc_id, similarity))
            
            # Sort by similarity
            similarities.sort(key=lambda x: x[1], reverse=True)
            
            # Create search results
            results = []
            for doc_id, similarity in similarities[:max_results]:
                doc = self.documents[doc_id]
                
                # Truncate content for preview
                preview_content = doc.content[:500] + "..." if len(doc.content) > 500 else doc.content
                
                result = SearchResult(
                    document_id=doc.id,
                    title=doc.title,
                    content=preview_content,
                    similarity_score=round(similarity, 3),
                    source=doc.source,
                    metadata=doc.metadata
                )
                results.append(result)
            
            self.logger.info(f"Search query: '{query[:50]}...' returned {len(results)} results")
            return results
            
        except Exception as e:
            print(f"❌ Error searching documents: {e}")
            return []
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            dot_product = sum(a * b for a, b in zip(vec1, vec2))
            magnitude1 = sum(a * a for a in vec1) ** 0.5
            magnitude2 = sum(a * a for a in vec2) ** 0.5
            
            if magnitude1 == 0 or magnitude2 == 0:
                return 0.0
                
            return dot_product / (magnitude1 * magnitude2)
        except:
            return 0.0
    
    def get_document(self, doc_id: str) -> Optional[Document]:
        """Get full document by ID"""
        doc = self.documents.get(doc_id)
        
        if doc:
            # Load full content from file
            try:
                content_file = os.path.join(self.documents_dir, f"{doc_id}.txt")
                if os.path.exists(content_file):
                    with open(content_file, 'r', encoding='utf-8') as f:
                        doc.content = f.read()
            except Exception as e:
                print(f"⚠️ Error loading document content: {e}")
        
        return doc
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document from the RAG database"""
        try:
            if doc_id not in self.documents:
                return False
            
            doc = self.documents[doc_id]
            
            # Remove files
            content_file = os.path.join(self.documents_dir, f"{doc_id}.txt")
            if os.path.exists(content_file):
                os.remove(content_file)
            
            # Remove from memory
            del self.documents[doc_id]
            self.embeddings.pop(doc_id, None)
            
            # Save changes
            self._save_documents()
            
            self.logger.info(f"Deleted document: {doc.title} (ID: {doc_id})")
            print(f"Deleted document: {doc.title}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error deleting document: {e}")
            return False
    
    def update_document_tags(self, doc_id: str, tags: List[str]) -> bool:
        """Update document tags"""
        try:
            if doc_id not in self.documents:
                return False
            
            self.documents[doc_id].tags = tags
            self.documents[doc_id].updated_at = datetime.now().isoformat()
            
            self._save_documents()
            
            self.logger.info(f"Updated tags for document {doc_id}")
            return True
            
        except Exception as e:
            print(f"❌ Error updating document tags: {e}")
            return False
    
    def get_documents_by_tags(self, tags: List[str]) -> List[Document]:
        """Get documents matching any of the specified tags"""
        matching_docs = []
        
        for doc in self.documents.values():
            if any(tag in doc.tags for tag in tags):
                matching_docs.append(doc)
        
        return matching_docs
    
    def get_rag_stats(self) -> Dict:
        """Get RAG database statistics"""
        total_content_length = sum(len(doc.content) for doc in self.documents.values())
        
        file_types = {}
        sources = {}
        
        for doc in self.documents.values():
            file_types[doc.file_type] = file_types.get(doc.file_type, 0) + 1
            sources[doc.source] = sources.get(doc.source, 0) + 1
        
        return {
            "total_documents": len(self.documents),
            "total_content_length": total_content_length,
            "file_types": file_types,
            "sources": sources,
            "embedding_model": self.config["embedding_model"],
            "max_documents": self.config["max_documents"],
            "similarity_threshold": self.config["similarity_threshold"]
        }
    
    def add_file_document(self, file_path: str, title: str = None, tags: List[str] = None) -> str:
        """Add document from file"""
        
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Check file type
        if file_path.suffix.lower() not in self.config["allowed_file_types"]:
            raise ValueError(f"File type {file_path.suffix} not allowed")
        
        # Check file size
        file_size_mb = file_path.stat().st_size / (1024 * 1024)
        if file_size_mb > self.config["max_file_size_mb"]:
            raise ValueError(f"File size ({file_size_mb:.1f}MB) exceeds limit ({self.config['max_file_size_mb']}MB)")
        
        # Read file content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            # Try different encodings
            for encoding in ['latin1', 'cp1252']:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise ValueError(f"Could not read file: {file_path}")
        
        title = title or file_path.stem
        
        metadata = {
            "original_filename": file_path.name,
            "file_size": file_path.stat().st_size,
            "file_modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
        }
        
        return self.add_document(
            title=title,
            content=content,
            source="file",
            file_type=file_path.suffix.lower(),
            tags=tags,
            metadata=metadata
        )
    
    def generate_context_for_query(self, query: str, max_context_length: int = 4000) -> str:
        """Generate relevant context from RAG for AI query"""
        
        search_results = self.search_documents(query, max_results=5)
        
        if not search_results:
            return ""
        
        context_parts = [
            "Based on your personal documents and information, here's relevant context:",
            ""
        ]
        
        current_length = len("\n".join(context_parts))
        
        for result in search_results:
            # Format result
            result_text = f"Document {result.title} (similarity: {result.similarity_score})\n{result.content}\n"
            
            if current_length + len(result_text) > max_context_length:
                # Truncate last result to fit
                remaining_space = max_context_length - current_length - 50
                if remaining_space > 100:
                    truncated_content = result.content[:remaining_space] + "..."
                    result_text = f"📄 {result.title} (similarity: {result.similarity_score})\n{truncated_content}\n"
                    context_parts.append(result_text)
                break
            
            context_parts.append(result_text)
            current_length += len(result_text)
        
        context_parts.append("---")
        
        return "\n".join(context_parts)