"""
Natural Language Processing Service
Handles semantic search, sentiment analysis, and text categorization
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
import re
import string
from datetime import datetime
import logging

# NLP Libraries
import spacy
from textblob import TextBlob
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

from utils.config import Config
from services.vector_service import VectorService

logger = logging.getLogger(__name__)

class NLPService:
    def __init__(self):
        self.config = Config()
        self.vector_service = VectorService()
        self.is_ready = False
        
        # NLP Models
        self.nlp = None
        self.sentence_model = None
        self.tfidf_vectorizer = None
        self.lemmatizer = None
        self.stop_words = None
        
        # Initialize NLTK data
        self._download_nltk_data()
    
    def _download_nltk_data(self):
        """Download required NLTK data"""
        try:
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            nltk.download('wordnet', quiet=True)
            nltk.download('vader_lexicon', quiet=True)
        except Exception as e:
            logger.warning(f"Failed to download NLTK data: {str(e)}")
    
    def initialize(self):
        """Initialize the NLP service"""
        try:
            logger.info("Initializing NLP Service...")
            
            # Load spaCy model
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                logger.warning("spaCy model not found. Installing...")
                os.system("python -m spacy download en_core_web_sm")
                self.nlp = spacy.load("en_core_web_sm")
            
            # Initialize sentence transformer
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Initialize TF-IDF vectorizer
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=10000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            
            # Initialize lemmatizer
            self.lemmatizer = WordNetLemmatizer()
            
            # Load stop words
            self.stop_words = set(stopwords.words('english'))
            
            # Initialize vector service
            self.vector_service.initialize()
            
            self.is_ready = True
            logger.info("NLP Service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize NLP Service: {str(e)}")
            raise
    
    def semantic_search(self, query: str, limit: int = 20, 
                       filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Perform semantic search on products"""
        try:
            if not self.is_ready:
                raise Exception("NLP Service not initialized")
            
            # Clean and preprocess query
            processed_query = self._preprocess_text(query)
            
            # Generate query embedding
            query_embedding = self.sentence_model.encode([processed_query])
            
            # Search in vector database
            results = self.vector_service.semantic_search(
                query_embedding=query_embedding[0],
                limit=limit,
                filters=filters
            )
            
            # Enhance results with NLP features
            enhanced_results = []
            for result in results:
                enhanced_result = result.copy()
                enhanced_result['relevance_score'] = self._calculate_relevance_score(
                    query, result.get('description', '')
                )
                enhanced_result['key_phrases'] = self._extract_key_phrases(
                    result.get('description', '')
                )
                enhanced_results.append(enhanced_result)
            
            # Sort by relevance score
            enhanced_results.sort(key=lambda x: x['relevance_score'], reverse=True)
            
            return enhanced_results
            
        except Exception as e:
            logger.error(f"Error in semantic search: {str(e)}")
            return []
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of text"""
        try:
            if not self.is_ready:
                raise Exception("NLP Service not initialized")
            
            # Clean text
            cleaned_text = self._preprocess_text(text)
            
            # Analyze with TextBlob
            blob = TextBlob(cleaned_text)
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            # Analyze with spaCy
            doc = self.nlp(cleaned_text)
            
            # Determine sentiment
            if polarity > 0.1:
                sentiment = 'positive'
            elif polarity < -0.1:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            # Extract key phrases and entities
            key_phrases = self._extract_key_phrases(cleaned_text)
            entities = [(ent.text, ent.label_) for ent in doc.ents]
            
            # Calculate confidence
            confidence = abs(polarity)
            
            result = {
                'sentiment': sentiment,
                'polarity': float(polarity),
                'subjectivity': float(subjectivity),
                'confidence': float(confidence),
                'key_phrases': key_phrases,
                'entities': entities,
                'text_length': len(cleaned_text),
                'timestamp': datetime.utcnow().isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {str(e)}")
            return {
                'sentiment': 'neutral',
                'polarity': 0.0,
                'subjectivity': 0.0,
                'confidence': 0.0,
                'error': str(e)
            }
    
    def categorize_products(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Automatically categorize products using NLP"""
        try:
            if not self.is_ready:
                raise Exception("NLP Service not initialized")
            
            categorized_products = []
            
            for product in products:
                # Extract text features
                text_features = self._extract_text_features(product)
                
                # Predict category
                category = self._predict_category(text_features)
                
                # Extract tags
                tags = self._extract_tags(text_features)
                
                # Enhanced product with NLP data
                enhanced_product = product.copy()
                enhanced_product['predicted_category'] = category
                enhanced_product['ai_tags'] = tags
                enhanced_product['text_features'] = text_features
                
                categorized_products.append(enhanced_product)
            
            return categorized_products
            
        except Exception as e:
            logger.error(f"Error categorizing products: {str(e)}")
            return products
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for NLP analysis"""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    def _extract_text_features(self, product: Dict[str, Any]) -> Dict[str, Any]:
        """Extract text features from product data"""
        features = {}
        
        # Combine all text fields
        text_fields = [
            product.get('name', ''),
            product.get('description', ''),
            product.get('category', ''),
            product.get('brand', ''),
            ' '.join(product.get('tags', []))
        ]
        
        combined_text = ' '.join(filter(None, text_fields))
        processed_text = self._preprocess_text(combined_text)
        
        # Extract features
        features['combined_text'] = processed_text
        features['word_count'] = len(processed_text.split())
        features['char_count'] = len(processed_text)
        
        # Extract key phrases
        features['key_phrases'] = self._extract_key_phrases(processed_text)
        
        # Extract entities
        if self.nlp:
            doc = self.nlp(processed_text)
            features['entities'] = [(ent.text, ent.label_) for ent in doc.ents]
            features['noun_phrases'] = [chunk.text for chunk in doc.noun_chunks]
        
        return features
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases from text"""
        try:
            if not text or not self.nlp:
                return []
            
            doc = self.nlp(text)
            
            # Extract noun phrases
            noun_phrases = [chunk.text for chunk in doc.noun_chunks]
            
            # Extract named entities
            entities = [ent.text for ent in doc.ents if ent.label_ in ['PERSON', 'ORG', 'GPE', 'PRODUCT']]
            
            # Combine and deduplicate
            key_phrases = list(set(noun_phrases + entities))
            
            # Filter by length and relevance
            filtered_phrases = [
                phrase for phrase in key_phrases
                if len(phrase.split()) <= 3 and len(phrase) > 2
            ]
            
            return filtered_phrases[:10]  # Return top 10
            
        except Exception as e:
            logger.error(f"Error extracting key phrases: {str(e)}")
            return []
    
    def _predict_category(self, text_features: Dict[str, Any]) -> str:
        """Predict product category based on text features"""
        try:
            # This would typically use a trained classifier
            # For now, use simple keyword matching
            text = text_features.get('combined_text', '').lower()
            
            # Category keywords
            category_keywords = {
                'electronics': ['electronic', 'computer', 'phone', 'laptop', 'tablet', 'camera'],
                'clothing': ['shirt', 'dress', 'pants', 'shoes', 'jacket', 'clothing'],
                'home': ['furniture', 'decor', 'kitchen', 'bedroom', 'living'],
                'books': ['book', 'novel', 'magazine', 'reading', 'author'],
                'sports': ['sport', 'fitness', 'exercise', 'gym', 'outdoor'],
                'beauty': ['beauty', 'cosmetic', 'makeup', 'skincare', 'perfume']
            }
            
            # Find best matching category
            best_category = 'general'
            max_matches = 0
            
            for category, keywords in category_keywords.items():
                matches = sum(1 for keyword in keywords if keyword in text)
                if matches > max_matches:
                    max_matches = matches
                    best_category = category
            
            return best_category
            
        except Exception as e:
            logger.error(f"Error predicting category: {str(e)}")
            return 'general'
    
    def _extract_tags(self, text_features: Dict[str, Any]) -> List[str]:
        """Extract relevant tags from text features"""
        try:
            tags = []
            
            # Add key phrases as tags
            tags.extend(text_features.get('key_phrases', []))
            
            # Add entity types as tags
            entities = text_features.get('entities', [])
            for entity, label in entities:
                if label in ['PERSON', 'ORG', 'GPE', 'PRODUCT']:
                    tags.append(entity)
            
            # Add category as tag
            category = text_features.get('predicted_category', '')
            if category:
                tags.append(category)
            
            # Remove duplicates and limit
            unique_tags = list(set(tags))[:15]
            
            return unique_tags
            
        except Exception as e:
            logger.error(f"Error extracting tags: {str(e)}")
            return []
    
    def _calculate_relevance_score(self, query: str, text: str) -> float:
        """Calculate relevance score between query and text"""
        try:
            if not text:
                return 0.0
            
            # Preprocess both texts
            processed_query = self._preprocess_text(query)
            processed_text = self._preprocess_text(text)
            
            # Calculate TF-IDF similarity
            if self.tfidf_vectorizer:
                try:
                    tfidf_matrix = self.tfidf_vectorizer.fit_transform([processed_query, processed_text])
                    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
                    return float(similarity)
                except:
                    pass
            
            # Fallback to simple word overlap
            query_words = set(processed_query.split())
            text_words = set(processed_text.split())
            
            if not query_words:
                return 0.0
            
            overlap = len(query_words.intersection(text_words))
            return overlap / len(query_words)
            
        except Exception as e:
            logger.error(f"Error calculating relevance score: {str(e)}")
            return 0.0
    
    def store_sentiment_analysis(self, product_id: str, sentiment_data: Dict[str, Any]):
        """Store sentiment analysis results"""
        try:
            # Store in vector database for future analysis
            self.vector_service.store_sentiment_analysis(product_id, sentiment_data)
            
        except Exception as e:
            logger.error(f"Error storing sentiment analysis: {str(e)}")
    
    def get_search_suggestions(self, query: str, limit: int = 5) -> List[str]:
        """Get search suggestions based on query"""
        try:
            if not query or len(query) < 2:
                return []
            
            # This would typically query a suggestions database
            # For now, return mock suggestions
            suggestions = [
                f"{query} for men",
                f"{query} for women",
                f"best {query}",
                f"cheap {query}",
                f"{query} reviews"
            ]
            
            return suggestions[:limit]
            
        except Exception as e:
            logger.error(f"Error getting search suggestions: {str(e)}")
            return []
    
    def is_ready(self) -> bool:
        """Check if the service is ready"""
        return self.is_ready
