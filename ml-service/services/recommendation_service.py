"""
Advanced Recommendation System
Implements collaborative filtering, content-based filtering, and hybrid approaches
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
import pickle
import os
from datetime import datetime, timedelta
import logging

from utils.config import Config
from services.vector_service import VectorService

logger = logging.getLogger(__name__)

class RecommendationService:
    def __init__(self):
        self.config = Config()
        self.vector_service = VectorService()
        self.is_ready = False
        
        # Model storage
        self.models = {}
        self.item_features = None
        self.user_item_matrix = None
        self.item_similarity_matrix = None
        
    def initialize(self):
        """Initialize the recommendation service"""
        try:
            logger.info("Initializing Recommendation Service...")
            
            # Load or create models
            self._load_models()
            
            # Initialize vector service
            self.vector_service.initialize()
            
            self.is_ready = True
            logger.info("Recommendation Service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Recommendation Service: {str(e)}")
            raise
    
    def _load_models(self):
        """Load pre-trained models or create new ones"""
        model_path = os.path.join(self.config.MODEL_DIR, 'recommendation_models.pkl')
        
        if os.path.exists(model_path):
            try:
                with open(model_path, 'rb') as f:
                    self.models = pickle.load(f)
                logger.info("Loaded pre-trained recommendation models")
            except Exception as e:
                logger.warning(f"Failed to load models: {str(e)}. Creating new models.")
                self._create_models()
        else:
            self._create_models()
    
    def _create_models(self):
        """Create new recommendation models"""
        # This would typically load data from your database
        # For now, we'll create placeholder models
        self.models = {
            'collaborative_filter': None,
            'content_based_filter': None,
            'hybrid_model': None,
            'trending_model': None
        }
        logger.info("Created new recommendation models")
    
    def get_user_recommendations(self, user_id: str, limit: int = 10, 
                               algorithm: str = 'hybrid') -> List[Dict[str, Any]]:
        """Get personalized recommendations for a user"""
        try:
            if algorithm == 'collaborative':
                return self._collaborative_filtering(user_id, limit)
            elif algorithm == 'content_based':
                return self._content_based_filtering(user_id, limit)
            elif algorithm == 'hybrid':
                return self._hybrid_recommendations(user_id, limit)
            else:
                raise ValueError(f"Unknown algorithm: {algorithm}")
                
        except Exception as e:
            logger.error(f"Error getting user recommendations: {str(e)}")
            return []
    
    def _collaborative_filtering(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        """Collaborative filtering recommendations"""
        try:
            # This would typically query your database for user interactions
            # For now, return mock data
            recommendations = [
                {
                    'product_id': f'prod_{i}',
                    'name': f'Recommended Product {i}',
                    'score': 0.9 - (i * 0.1),
                    'reason': 'Users with similar preferences also liked this',
                    'algorithm': 'collaborative'
                }
                for i in range(1, limit + 1)
            ]
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error in collaborative filtering: {str(e)}")
            return []
    
    def _content_based_filtering(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        """Content-based filtering recommendations"""
        try:
            # This would analyze user's purchase history and product features
            # For now, return mock data
            recommendations = [
                {
                    'product_id': f'content_prod_{i}',
                    'name': f'Content-Based Product {i}',
                    'score': 0.85 - (i * 0.05),
                    'reason': 'Similar to products you have purchased',
                    'algorithm': 'content_based'
                }
                for i in range(1, limit + 1)
            ]
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error in content-based filtering: {str(e)}")
            return []
    
    def _hybrid_recommendations(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        """Hybrid recommendations combining multiple approaches"""
        try:
            # Get recommendations from different algorithms
            collab_recs = self._collaborative_filtering(user_id, limit // 2)
            content_recs = self._content_based_filtering(user_id, limit // 2)
            
            # Combine and re-rank
            all_recs = collab_recs + content_recs
            
            # Remove duplicates and sort by score
            seen_products = set()
            unique_recs = []
            
            for rec in sorted(all_recs, key=lambda x: x['score'], reverse=True):
                if rec['product_id'] not in seen_products:
                    unique_recs.append(rec)
                    seen_products.add(rec['product_id'])
                    
                    if len(unique_recs) >= limit:
                        break
            
            # Update algorithm field
            for rec in unique_recs:
                rec['algorithm'] = 'hybrid'
            
            return unique_recs
            
        except Exception as e:
            logger.error(f"Error in hybrid recommendations: {str(e)}")
            return []
    
    def get_similar_products(self, product_id: str, limit: int = 8, 
                           algorithm: str = 'content_based') -> List[Dict[str, Any]]:
        """Get similar products based on content or collaborative filtering"""
        try:
            if algorithm == 'content_based':
                return self._content_similarity(product_id, limit)
            elif algorithm == 'collaborative':
                return self._collaborative_similarity(product_id, limit)
            else:
                raise ValueError(f"Unknown algorithm: {algorithm}")
                
        except Exception as e:
            logger.error(f"Error getting similar products: {str(e)}")
            return []
    
    def _content_similarity(self, product_id: str, limit: int) -> List[Dict[str, Any]]:
        """Find similar products based on content features"""
        try:
            # This would analyze product features, descriptions, categories, etc.
            # For now, return mock data
            similar_products = [
                {
                    'product_id': f'similar_{i}',
                    'name': f'Similar Product {i}',
                    'similarity_score': 0.9 - (i * 0.1),
                    'reason': 'Similar features and category',
                    'algorithm': 'content_based'
                }
                for i in range(1, limit + 1)
            ]
            
            return similar_products
            
        except Exception as e:
            logger.error(f"Error in content similarity: {str(e)}")
            return []
    
    def _collaborative_similarity(self, product_id: str, limit: int) -> List[Dict[str, Any]]:
        """Find similar products based on user behavior patterns"""
        try:
            # This would analyze which products are often bought together
            # For now, return mock data
            similar_products = [
                {
                    'product_id': f'collab_similar_{i}',
                    'name': f'Collaborative Similar Product {i}',
                    'similarity_score': 0.85 - (i * 0.05),
                    'reason': 'Frequently bought together',
                    'algorithm': 'collaborative'
                }
                for i in range(1, limit + 1)
            ]
            
            return similar_products
            
        except Exception as e:
            logger.error(f"Error in collaborative similarity: {str(e)}")
            return []
    
    def get_trending_products(self, category: Optional[str] = None, 
                            limit: int = 10, time_window: str = '7d') -> List[Dict[str, Any]]:
        """Get trending products based on recent activity"""
        try:
            # Parse time window
            days = self._parse_time_window(time_window)
            
            # This would analyze recent sales, views, searches, etc.
            # For now, return mock data
            trending_products = [
                {
                    'product_id': f'trending_{i}',
                    'name': f'Trending Product {i}',
                    'trend_score': 0.95 - (i * 0.05),
                    'trend_reason': 'High sales velocity',
                    'category': category or 'general',
                    'time_window': time_window,
                    'algorithm': 'trending'
                }
                for i in range(1, limit + 1)
            ]
            
            return trending_products
            
        except Exception as e:
            logger.error(f"Error getting trending products: {str(e)}")
            return []
    
    def _parse_time_window(self, time_window: str) -> int:
        """Parse time window string to days"""
        if time_window.endswith('d'):
            return int(time_window[:-1])
        elif time_window.endswith('w'):
            return int(time_window[:-1]) * 7
        elif time_window.endswith('m'):
            return int(time_window[:-1]) * 30
        else:
            return 7  # Default to 7 days
    
    def update_user_preferences(self, user_id: str, interactions: List[Dict[str, Any]]):
        """Update user preferences based on new interactions"""
        try:
            # This would update the user's profile and retrain models if needed
            logger.info(f"Updating preferences for user {user_id}")
            
            # Store interactions in vector database
            for interaction in interactions:
                self.vector_service.store_user_interaction(user_id, interaction)
            
            # Retrain models periodically
            self._schedule_model_retrain()
            
        except Exception as e:
            logger.error(f"Error updating user preferences: {str(e)}")
    
    def _schedule_model_retrain(self):
        """Schedule model retraining if needed"""
        # This would implement a strategy for when to retrain models
        # For now, just log that retraining is needed
        logger.info("Model retraining scheduled")
    
    def get_recommendation_explanation(self, user_id: str, product_id: str) -> Dict[str, Any]:
        """Get explanation for why a product was recommended"""
        try:
            # This would analyze the recommendation factors
            explanation = {
                'user_id': user_id,
                'product_id': product_id,
                'factors': [
                    'Similar to your previous purchases',
                    'High rating from users with similar preferences',
                    'Trending in your favorite categories',
                    'Recently viewed by similar users'
                ],
                'confidence': 0.85,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            return explanation
            
        except Exception as e:
            logger.error(f"Error getting recommendation explanation: {str(e)}")
            return {}
    
    def is_ready(self) -> bool:
        """Check if the service is ready"""
        return self.is_ready
