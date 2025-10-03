"""
Vector Database Service
Handles vector embeddings storage, similarity search, and feature store operations
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
import json
import pickle
import os
from datetime import datetime
import logging

# Vector database libraries
import pinecone
from sentence_transformers import SentenceTransformer
import faiss
import chromadb
from chromadb.config import Settings

from utils.config import Config

logger = logging.getLogger(__name__)

class VectorService:
    def __init__(self):
        self.config = Config()
        self.is_ready = False
        
        # Vector database clients
        self.pinecone_client = None
        self.faiss_index = None
        self.chroma_client = None
        
        # Embedding models
        self.sentence_model = None
        self.product_embedder = None
        
        # Configuration
        self.vector_dimension = 384  # all-MiniLM-L6-v2 dimension
        self.index_name = "ecommerce-vectors"
        
    def initialize(self):
        """Initialize the vector service"""
        try:
            logger.info("Initializing Vector Service...")
            
            # Initialize embedding models
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Initialize Pinecone (primary vector database)
            self._initialize_pinecone()
            
            # Initialize FAISS (local vector search)
            self._initialize_faiss()
            
            # Initialize ChromaDB (alternative vector database)
            self._initialize_chroma()
            
            self.is_ready = True
            logger.info("Vector Service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Vector Service: {str(e)}")
            raise
    
    def _initialize_pinecone(self):
        """Initialize Pinecone vector database"""
        try:
            api_key = os.getenv('PINECONE_API_KEY')
            environment = os.getenv('PINECONE_ENVIRONMENT', 'us-west1-gcp')
            
            if not api_key:
                logger.warning("Pinecone API key not found. Skipping Pinecone initialization.")
                return
            
            pinecone.init(api_key=api_key, environment=environment)
            self.pinecone_client = pinecone.Index(self.index_name)
            
            logger.info("Pinecone initialized successfully")
            
        except Exception as e:
            logger.warning(f"Failed to initialize Pinecone: {str(e)}")
    
    def _initialize_faiss(self):
        """Initialize FAISS for local vector search"""
        try:
            # Create FAISS index
            self.faiss_index = faiss.IndexFlatIP(self.vector_dimension)  # Inner product for cosine similarity
            
            # Load existing index if available
            index_path = os.path.join(self.config.MODEL_DIR, 'faiss_index.bin')
            if os.path.exists(index_path):
                self.faiss_index = faiss.read_index(index_path)
                logger.info("Loaded existing FAISS index")
            else:
                logger.info("Created new FAISS index")
                
        except Exception as e:
            logger.error(f"Failed to initialize FAISS: {str(e)}")
            raise
    
    def _initialize_chroma(self):
        """Initialize ChromaDB"""
        try:
            self.chroma_client = chromadb.Client(Settings(
                persist_directory=os.path.join(self.config.MODEL_DIR, 'chroma_db')
            ))
            
            # Create or get collection
            self.chroma_collection = self.chroma_client.get_or_create_collection(
                name="ecommerce_products",
                metadata={"description": "E-commerce product embeddings"}
            )
            
            logger.info("ChromaDB initialized successfully")
            
        except Exception as e:
            logger.warning(f"Failed to initialize ChromaDB: {str(e)}")
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for a list of texts"""
        try:
            if not self.sentence_model:
                raise Exception("Sentence model not initialized")
            
            embeddings = self.sentence_model.encode(texts, convert_to_tensor=False)
            return embeddings
            
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise
    
    def store_embeddings(self, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Store product embeddings in vector databases"""
        try:
            if not self.is_ready:
                raise Exception("Vector Service not initialized")
            
            results = {
                'pinecone': {'stored': 0, 'errors': 0},
                'faiss': {'stored': 0, 'errors': 0},
                'chroma': {'stored': 0, 'errors': 0}
            }
            
            for product in products:
                try:
                    # Generate embedding
                    text = self._prepare_text_for_embedding(product)
                    embedding = self.generate_embeddings([text])[0]
                    
                    # Store in Pinecone
                    if self.pinecone_client:
                        self._store_in_pinecone(product['id'], embedding, product)
                        results['pinecone']['stored'] += 1
                    
                    # Store in FAISS
                    self._store_in_faiss(product['id'], embedding, product)
                    results['faiss']['stored'] += 1
                    
                    # Store in ChromaDB
                    if self.chroma_client:
                        self._store_in_chroma(product['id'], embedding, product)
                        results['chroma']['stored'] += 1
                        
                except Exception as e:
                    logger.error(f"Error storing embedding for product {product.get('id', 'unknown')}: {str(e)}")
                    results['pinecone']['errors'] += 1
                    results['faiss']['errors'] += 1
                    results['chroma']['errors'] += 1
            
            # Save FAISS index
            self._save_faiss_index()
            
            return results
            
        except Exception as e:
            logger.error(f"Error storing embeddings: {str(e)}")
            raise
    
    def _prepare_text_for_embedding(self, product: Dict[str, Any]) -> str:
        """Prepare product data for embedding generation"""
        text_parts = []
        
        # Add product name
        if product.get('name'):
            text_parts.append(product['name'])
        
        # Add description
        if product.get('description'):
            text_parts.append(product['description'])
        
        # Add category
        if product.get('category'):
            text_parts.append(f"Category: {product['category']}")
        
        # Add brand
        if product.get('brand'):
            text_parts.append(f"Brand: {product['brand']}")
        
        # Add tags
        if product.get('tags'):
            text_parts.append(f"Tags: {', '.join(product['tags'])}")
        
        # Add specifications
        if product.get('specifications'):
            specs = [f"{spec['name']}: {spec['value']}" for spec in product['specifications']]
            text_parts.append(f"Specifications: {', '.join(specs)}")
        
        return ' '.join(text_parts)
    
    def _store_in_pinecone(self, product_id: str, embedding: np.ndarray, metadata: Dict[str, Any]):
        """Store embedding in Pinecone"""
        try:
            if not self.pinecone_client:
                return
            
            # Prepare metadata for Pinecone
            pinecone_metadata = {
                'product_id': product_id,
                'name': metadata.get('name', ''),
                'category': metadata.get('category', ''),
                'brand': metadata.get('brand', ''),
                'price': float(metadata.get('price', 0)),
                'rating': float(metadata.get('rating', 0)),
                'timestamp': datetime.utcnow().isoformat()
            }
            
            # Upsert to Pinecone
            self.pinecone_client.upsert(
                vectors=[(product_id, embedding.tolist(), pinecone_metadata)]
            )
            
        except Exception as e:
            logger.error(f"Error storing in Pinecone: {str(e)}")
            raise
    
    def _store_in_faiss(self, product_id: str, embedding: np.ndarray, metadata: Dict[str, Any]):
        """Store embedding in FAISS index"""
        try:
            # Normalize embedding for cosine similarity
            embedding = embedding / np.linalg.norm(embedding)
            
            # Add to FAISS index
            self.faiss_index.add(embedding.reshape(1, -1))
            
            # Store metadata mapping
            self._store_faiss_metadata(product_id, metadata)
            
        except Exception as e:
            logger.error(f"Error storing in FAISS: {str(e)}")
            raise
    
    def _store_in_chroma(self, product_id: str, embedding: np.ndarray, metadata: Dict[str, Any]):
        """Store embedding in ChromaDB"""
        try:
            if not self.chroma_client:
                return
            
            # Prepare metadata for ChromaDB
            chroma_metadata = {
                'product_id': product_id,
                'name': metadata.get('name', ''),
                'category': metadata.get('category', ''),
                'brand': metadata.get('brand', ''),
                'price': metadata.get('price', 0),
                'rating': metadata.get('rating', 0)
            }
            
            # Add to ChromaDB collection
            self.chroma_collection.add(
                ids=[product_id],
                embeddings=[embedding.tolist()],
                metadatas=[chroma_metadata]
            )
            
        except Exception as e:
            logger.error(f"Error storing in ChromaDB: {str(e)}")
            raise
    
    def _store_faiss_metadata(self, product_id: str, metadata: Dict[str, Any]):
        """Store FAISS metadata mapping"""
        try:
            metadata_path = os.path.join(self.config.MODEL_DIR, 'faiss_metadata.pkl')
            
            # Load existing metadata
            if os.path.exists(metadata_path):
                with open(metadata_path, 'rb') as f:
                    faiss_metadata = pickle.load(f)
            else:
                faiss_metadata = {}
            
            # Add new metadata
            faiss_metadata[len(faiss_metadata)] = {
                'product_id': product_id,
                'metadata': metadata
            }
            
            # Save metadata
            with open(metadata_path, 'wb') as f:
                pickle.dump(faiss_metadata, f)
                
        except Exception as e:
            logger.error(f"Error storing FAISS metadata: {str(e)}")
    
    def _save_faiss_index(self):
        """Save FAISS index to disk"""
        try:
            index_path = os.path.join(self.config.MODEL_DIR, 'faiss_index.bin')
            faiss.write_index(self.faiss_index, index_path)
            logger.info("FAISS index saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving FAISS index: {str(e)}")
    
    def search(self, query_vector: np.ndarray, limit: int = 10, 
               filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Search for similar vectors"""
        try:
            if not self.is_ready:
                raise Exception("Vector Service not initialized")
            
            results = []
            
            # Search in Pinecone
            if self.pinecone_client:
                pinecone_results = self._search_pinecone(query_vector, limit, filters)
                results.extend(pinecone_results)
            
            # Search in FAISS
            faiss_results = self._search_faiss(query_vector, limit, filters)
            results.extend(faiss_results)
            
            # Search in ChromaDB
            if self.chroma_client:
                chroma_results = self._search_chroma(query_vector, limit, filters)
                results.extend(chroma_results)
            
            # Remove duplicates and sort by score
            unique_results = self._deduplicate_results(results)
            return unique_results[:limit]
            
        except Exception as e:
            logger.error(f"Error in vector search: {str(e)}")
            return []
    
    def _search_pinecone(self, query_vector: np.ndarray, limit: int, 
                        filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Search in Pinecone"""
        try:
            if not self.pinecone_client:
                return []
            
            # Prepare filter for Pinecone
            pinecone_filter = {}
            if filters:
                if 'category' in filters:
                    pinecone_filter['category'] = {'$in': filters['category']}
                if 'brand' in filters:
                    pinecone_filter['brand'] = {'$in': filters['brand']}
                if 'price_range' in filters:
                    price_range = filters['price_range']
                    pinecone_filter['price'] = {
                        '$gte': price_range.get('min', 0),
                        '$lte': price_range.get('max', float('inf'))
                    }
            
            # Query Pinecone
            results = self.pinecone_client.query(
                vector=query_vector.tolist(),
                top_k=limit,
                include_metadata=True,
                filter=pinecone_filter if pinecone_filter else None
            )
            
            # Format results
            formatted_results = []
            for match in results['matches']:
                formatted_results.append({
                    'product_id': match['id'],
                    'score': float(match['score']),
                    'metadata': match['metadata'],
                    'source': 'pinecone'
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching Pinecone: {str(e)}")
            return []
    
    def _search_faiss(self, query_vector: np.ndarray, limit: int, 
                     filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Search in FAISS"""
        try:
            if not self.faiss_index or self.faiss_index.ntotal == 0:
                return []
            
            # Normalize query vector
            query_vector = query_vector / np.linalg.norm(query_vector)
            
            # Search FAISS
            scores, indices = self.faiss_index.search(query_vector.reshape(1, -1), limit)
            
            # Load metadata
            metadata_path = os.path.join(self.config.MODEL_DIR, 'faiss_metadata.pkl')
            if not os.path.exists(metadata_path):
                return []
            
            with open(metadata_path, 'rb') as f:
                faiss_metadata = pickle.load(f)
            
            # Format results
            formatted_results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx in faiss_metadata:
                    metadata = faiss_metadata[idx]['metadata']
                    
                    # Apply filters
                    if self._apply_filters(metadata, filters):
                        formatted_results.append({
                            'product_id': faiss_metadata[idx]['product_id'],
                            'score': float(score),
                            'metadata': metadata,
                            'source': 'faiss'
                        })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching FAISS: {str(e)}")
            return []
    
    def _search_chroma(self, query_vector: np.ndarray, limit: int, 
                      filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Search in ChromaDB"""
        try:
            if not self.chroma_client:
                return []
            
            # Prepare where clause for ChromaDB
            where_clause = {}
            if filters:
                if 'category' in filters:
                    where_clause['category'] = {'$in': filters['category']}
                if 'brand' in filters:
                    where_clause['brand'] = {'$in': filters['brand']}
            
            # Query ChromaDB
            results = self.chroma_collection.query(
                query_embeddings=[query_vector.tolist()],
                n_results=limit,
                where=where_clause if where_clause else None
            )
            
            # Format results
            formatted_results = []
            if results['ids'] and results['ids'][0]:
                for i, (product_id, score, metadata) in enumerate(zip(
                    results['ids'][0],
                    results['distances'][0],
                    results['metadatas'][0]
                )):
                    formatted_results.append({
                        'product_id': product_id,
                        'score': float(1 - score),  # Convert distance to similarity
                        'metadata': metadata,
                        'source': 'chroma'
                    })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching ChromaDB: {str(e)}")
            return []
    
    def _apply_filters(self, metadata: Dict[str, Any], filters: Dict[str, Any]) -> bool:
        """Apply filters to metadata"""
        if not filters:
            return True
        
        # Category filter
        if 'category' in filters:
            if metadata.get('category') not in filters['category']:
                return False
        
        # Brand filter
        if 'brand' in filters:
            if metadata.get('brand') not in filters['brand']:
                return False
        
        # Price range filter
        if 'price_range' in filters:
            price = metadata.get('price', 0)
            price_range = filters['price_range']
            if price < price_range.get('min', 0) or price > price_range.get('max', float('inf')):
                return False
        
        return True
    
    def _deduplicate_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate results and sort by score"""
        seen_products = set()
        unique_results = []
        
        # Sort by score first
        sorted_results = sorted(results, key=lambda x: x['score'], reverse=True)
        
        for result in sorted_results:
            product_id = result['product_id']
            if product_id not in seen_products:
                unique_results.append(result)
                seen_products.add(product_id)
        
        return unique_results
    
    def semantic_search(self, query: str, limit: int = 10, 
                       filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Perform semantic search using text query"""
        try:
            # Generate query embedding
            query_embedding = self.generate_embeddings([query])[0]
            
            # Search using vector similarity
            return self.search(query_embedding, limit, filters)
            
        except Exception as e:
            logger.error(f"Error in semantic search: {str(e)}")
            return []
    
    def store_user_interaction(self, user_id: str, interaction: Dict[str, Any]):
        """Store user interaction for recommendation learning"""
        try:
            # This would store user interactions for collaborative filtering
            # Implementation depends on your specific requirements
            logger.info(f"Storing user interaction for user {user_id}")
            
        except Exception as e:
            logger.error(f"Error storing user interaction: {str(e)}")
    
    def store_sentiment_analysis(self, product_id: str, sentiment_data: Dict[str, Any]):
        """Store sentiment analysis results"""
        try:
            # Store sentiment analysis in vector database for future analysis
            logger.info(f"Storing sentiment analysis for product {product_id}")
            
        except Exception as e:
            logger.error(f"Error storing sentiment analysis: {str(e)}")
    
    def get_similar_products(self, product_id: str, limit: int = 8) -> List[Dict[str, Any]]:
        """Get similar products for a given product"""
        try:
            # This would retrieve the product's embedding and find similar ones
            # For now, return empty list
            return []
            
        except Exception as e:
            logger.error(f"Error getting similar products: {str(e)}")
            return []
    
    def is_ready(self) -> bool:
        """Check if the service is ready"""
        return self.is_ready
