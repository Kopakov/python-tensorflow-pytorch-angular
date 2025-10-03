"""
AI-Powered E-Commerce ML Service
Advanced machine learning features for recommendation, NLP, and computer vision
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import logging
from datetime import datetime
import traceback

# Import ML services
from services.recommendation_service import RecommendationService
from services.nlp_service import NLPService
from services.vision_service import VisionService
from services.analytics_service import AnalyticsService
from services.vector_service import VectorService
from utils.config import Config
from utils.logger import setup_logger

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Setup logging
logger = setup_logger(__name__)

# Initialize ML services
recommendation_service = RecommendationService()
nlp_service = NLPService()
vision_service = VisionService()
analytics_service = AnalyticsService()
vector_service = VectorService()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0',
        'services': {
            'recommendation': recommendation_service.is_ready(),
            'nlp': nlp_service.is_ready(),
            'vision': vision_service.is_ready(),
            'analytics': analytics_service.is_ready(),
            'vector': vector_service.is_ready()
        }
    })

# Recommendation Endpoints
@app.route('/api/recommendations/user/<user_id>', methods=['GET'])
def get_user_recommendations(user_id):
    """Get personalized recommendations for a user"""
    try:
        limit = request.args.get('limit', 10, type=int)
        algorithm = request.args.get('algorithm', 'hybrid')
        
        recommendations = recommendation_service.get_user_recommendations(
            user_id=user_id,
            limit=limit,
            algorithm=algorithm
        )
        
        return jsonify({
            'success': True,
            'data': recommendations,
            'user_id': user_id,
            'algorithm': algorithm,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting user recommendations: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/recommendations/product/<product_id>', methods=['GET'])
def get_similar_products(product_id):
    """Get similar products based on content and collaborative filtering"""
    try:
        limit = request.args.get('limit', 8, type=int)
        algorithm = request.args.get('algorithm', 'content_based')
        
        similar_products = recommendation_service.get_similar_products(
            product_id=product_id,
            limit=limit,
            algorithm=algorithm
        )
        
        return jsonify({
            'success': True,
            'data': similar_products,
            'product_id': product_id,
            'algorithm': algorithm,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting similar products: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/recommendations/trending', methods=['GET'])
def get_trending_products():
    """Get trending products based on recent activity and sales"""
    try:
        category = request.args.get('category', None)
        limit = request.args.get('limit', 10, type=int)
        time_window = request.args.get('time_window', '7d')
        
        trending = recommendation_service.get_trending_products(
            category=category,
            limit=limit,
            time_window=time_window
        )
        
        return jsonify({
            'success': True,
            'data': trending,
            'category': category,
            'time_window': time_window,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting trending products: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# NLP Endpoints
@app.route('/api/nlp/search', methods=['POST'])
def semantic_search():
    """Perform semantic search on products using NLP"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        limit = data.get('limit', 20)
        filters = data.get('filters', {})
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'Query is required',
                'timestamp': datetime.utcnow().isoformat()
            }), 400
        
        results = nlp_service.semantic_search(
            query=query,
            limit=limit,
            filters=filters
        )
        
        return jsonify({
            'success': True,
            'data': results,
            'query': query,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error in semantic search: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/nlp/sentiment', methods=['POST'])
def analyze_sentiment():
    """Analyze sentiment of product reviews or text"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        product_id = data.get('product_id', None)
        
        if not text:
            return jsonify({
                'success': False,
                'error': 'Text is required',
                'timestamp': datetime.utcnow().isoformat()
            }), 400
        
        sentiment = nlp_service.analyze_sentiment(text)
        
        # Store sentiment analysis if product_id is provided
        if product_id:
            nlp_service.store_sentiment_analysis(product_id, sentiment)
        
        return jsonify({
            'success': True,
            'data': sentiment,
            'product_id': product_id,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error in sentiment analysis: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/nlp/categorize', methods=['POST'])
def categorize_products():
    """Automatically categorize products using NLP"""
    try:
        data = request.get_json()
        products = data.get('products', [])
        
        if not products:
            return jsonify({
                'success': False,
                'error': 'Products list is required',
                'timestamp': datetime.utcnow().isoformat()
            }), 400
        
        categorized = nlp_service.categorize_products(products)
        
        return jsonify({
            'success': True,
            'data': categorized,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error in product categorization: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# Computer Vision Endpoints
@app.route('/api/vision/search', methods=['POST'])
def visual_search():
    """Perform visual search using uploaded images"""
    try:
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No image file provided',
                'timestamp': datetime.utcnow().isoformat()
            }), 400
        
        image_file = request.files['image']
        limit = request.form.get('limit', 20, type=int)
        filters = request.form.get('filters', '{}')
        
        # Parse filters if provided as string
        import json
        try:
            filters = json.loads(filters) if isinstance(filters, str) else filters
        except:
            filters = {}
        
        results = vision_service.visual_search(
            image_file=image_file,
            limit=limit,
            filters=filters
        )
        
        return jsonify({
            'success': True,
            'data': results,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error in visual search: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/vision/similar', methods=['POST'])
def find_similar_images():
    """Find similar products based on image similarity"""
    try:
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No image file provided',
                'timestamp': datetime.utcnow().isoformat()
            }), 400
        
        image_file = request.files['image']
        limit = request.form.get('limit', 8, type=int)
        product_id = request.form.get('product_id', None)
        
        results = vision_service.find_similar_products(
            image_file=image_file,
            limit=limit,
            exclude_product_id=product_id
        )
        
        return jsonify({
            'success': True,
            'data': results,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error finding similar images: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/vision/analyze', methods=['POST'])
def analyze_image():
    """Analyze product images for quality, tags, and features"""
    try:
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No image file provided',
                'timestamp': datetime.utcnow().isoformat()
            }), 400
        
        image_file = request.files['image']
        analysis_type = request.form.get('type', 'full')
        
        analysis = vision_service.analyze_image(
            image_file=image_file,
            analysis_type=analysis_type
        )
        
        return jsonify({
            'success': True,
            'data': analysis,
            'type': analysis_type,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error analyzing image: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# Analytics Endpoints
@app.route('/api/analytics/insights', methods=['GET'])
def get_analytics_insights():
    """Get AI-powered analytics insights"""
    try:
        time_range = request.args.get('time_range', '30d')
        category = request.args.get('category', None)
        user_id = request.args.get('user_id', None)
        
        insights = analytics_service.get_insights(
            time_range=time_range,
            category=category,
            user_id=user_id
        )
        
        return jsonify({
            'success': True,
            'data': insights,
            'time_range': time_range,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting analytics insights: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/analytics/forecast', methods=['POST'])
def forecast_demand():
    """Forecast product demand using time series analysis"""
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        time_horizon = data.get('time_horizon', 30)  # days
        
        if not product_id:
            return jsonify({
                'success': False,
                'error': 'Product ID is required',
                'timestamp': datetime.utcnow().isoformat()
            }), 400
        
        forecast = analytics_service.forecast_demand(
            product_id=product_id,
            time_horizon=time_horizon
        )
        
        return jsonify({
            'success': True,
            'data': forecast,
            'product_id': product_id,
            'time_horizon': time_horizon,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error forecasting demand: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# Vector Database Endpoints
@app.route('/api/vectors/store', methods=['POST'])
def store_embeddings():
    """Store product embeddings in vector database"""
    try:
        data = request.get_json()
        products = data.get('products', [])
        
        if not products:
            return jsonify({
                'success': False,
                'error': 'Products list is required',
                'timestamp': datetime.utcnow().isoformat()
            }), 400
        
        result = vector_service.store_embeddings(products)
        
        return jsonify({
            'success': True,
            'data': result,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error storing embeddings: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/vectors/search', methods=['POST'])
def vector_search():
    """Search using vector similarity"""
    try:
        data = request.get_json()
        query_vector = data.get('query_vector')
        limit = data.get('limit', 10)
        filters = data.get('filters', {})
        
        if not query_vector:
            return jsonify({
                'success': False,
                'error': 'Query vector is required',
                'timestamp': datetime.utcnow().isoformat()
            }), 400
        
        results = vector_service.search(
            query_vector=query_vector,
            limit=limit,
            filters=filters
        )
        
        return jsonify({
            'success': True,
            'data': results,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error in vector search: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found',
        'timestamp': datetime.utcnow().isoformat()
    }), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'success': False,
        'error': 'Internal server error',
        'timestamp': datetime.utcnow().isoformat()
    }), 500

if __name__ == '__main__':
    # Initialize all services
    logger.info("Initializing ML services...")
    
    try:
        # Initialize services
        recommendation_service.initialize()
        nlp_service.initialize()
        vision_service.initialize()
        analytics_service.initialize()
        vector_service.initialize()
        
        logger.info("All ML services initialized successfully")
        
        # Start Flask app
        port = int(os.environ.get('PORT', 5000))
        debug = os.environ.get('FLASK_ENV') == 'development'
        
        app.run(host='0.0.0.0', port=port, debug=debug)
        
    except Exception as e:
        logger.error(f"Failed to initialize ML services: {str(e)}")
        logger.error(traceback.format_exc())
        exit(1)
