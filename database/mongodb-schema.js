// MongoDB Collections for AI/ML Features and Analytics
// This file contains the MongoDB collection schemas and indexes

// Connect to MongoDB
use ECommerceAI;

// Create collections with validation schemas

// User AI Profiles Collection
db.createCollection("user_ai_profiles", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["userId", "preferences", "behavior", "recommendations", "insights"],
      properties: {
        userId: {
          bsonType: "string",
          description: "User ID from SQL Server"
        },
        preferences: {
          bsonType: "object",
          required: ["categories", "priceRange", "brands", "styles"],
          properties: {
            categories: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            priceRange: {
              bsonType: "object",
              required: ["min", "max"],
              properties: {
                min: { bsonType: "number" },
                max: { bsonType: "number" }
              }
            },
            brands: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            styles: {
              bsonType: "array",
              items: { bsonType: "string" }
            }
          }
        },
        behavior: {
          bsonType: "object",
          required: ["browsingHistory", "purchaseHistory", "searchHistory", "wishlistItems"],
          properties: {
            browsingHistory: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            purchaseHistory: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            searchHistory: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            wishlistItems: {
              bsonType: "array",
              items: { bsonType: "string" }
            }
          }
        },
        recommendations: {
          bsonType: "object",
          required: ["personalizedProducts", "trendingProducts", "similarUsers"],
          properties: {
            personalizedProducts: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            trendingProducts: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            similarUsers: {
              bsonType: "array",
              items: { bsonType: "string" }
            }
          }
        },
        insights: {
          bsonType: "object",
          required: ["shoppingPatterns", "preferredShoppingTimes", "budgetAnalysis", "loyaltyScore"],
          properties: {
            shoppingPatterns: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            preferredShoppingTimes: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            budgetAnalysis: { bsonType: "number" },
            loyaltyScore: { bsonType: "number" }
          }
        },
        createdAt: { bsonType: "date" },
        updatedAt: { bsonType: "date" }
      }
    }
  }
});

// Product AI Features Collection
db.createCollection("product_ai_features", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["productId", "embeddings", "similarProducts", "aiTags", "sentimentScore"],
      properties: {
        productId: {
          bsonType: "string",
          description: "Product ID from SQL Server"
        },
        embeddings: {
          bsonType: "array",
          items: { bsonType: "number" },
          description: "Vector embeddings for similarity search"
        },
        similarProducts: {
          bsonType: "array",
          items: {
            bsonType: "object",
            required: ["productId", "similarityScore"],
            properties: {
              productId: { bsonType: "string" },
              similarityScore: { bsonType: "number" }
            }
          }
        },
        aiTags: {
          bsonType: "array",
          items: { bsonType: "string" }
        },
        sentimentScore: { bsonType: "number" },
        trendScore: { bsonType: "number" },
        seasonalityScore: { bsonType: "number" },
        visualSearchTags: {
          bsonType: "array",
          items: { bsonType: "string" }
        },
        nlpFeatures: {
          bsonType: "object",
          properties: {
            keyPhrases: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            entities: {
              bsonType: "array",
              items: {
                bsonType: "object",
                properties: {
                  text: { bsonType: "string" },
                  label: { bsonType: "string" }
                }
              }
            },
            category: { bsonType: "string" },
            confidence: { bsonType: "number" }
          }
        },
        createdAt: { bsonType: "date" },
        updatedAt: { bsonType: "date" }
      }
    }
  }
});

// Search Analytics Collection
db.createCollection("search_analytics", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["query", "resultsCount", "timestamp", "sessionId"],
      properties: {
        query: { bsonType: "string" },
        resultsCount: { bsonType: "number" },
        timestamp: { bsonType: "date" },
        sessionId: { bsonType: "string" },
        userId: { bsonType: "string" },
        filters: {
          bsonType: "object",
          properties: {
            categories: {
              bsonType: "array",
              items: { bsonType: "string" }
            },
            priceRange: {
              bsonType: "object",
              properties: {
                min: { bsonType: "number" },
                max: { bsonType: "number" }
              }
            },
            brands: {
              bsonType: "array",
              items: { bsonType: "string" }
            }
          }
        },
        clickedResults: {
          bsonType: "array",
          items: { bsonType: "string" }
        },
        searchType: {
          bsonType: "string",
          enum: ["text", "visual", "semantic"]
        }
      }
    }
  }
});

// User Behavior Analytics Collection
db.createCollection("user_behavior_analytics", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["userId", "eventType", "timestamp", "sessionId"],
      properties: {
        userId: { bsonType: "string" },
        eventType: {
          bsonType: "string",
          enum: ["view", "click", "add_to_cart", "remove_from_cart", "purchase", "search", "wishlist"]
        },
        timestamp: { bsonType: "date" },
        sessionId: { bsonType: "string" },
        productId: { bsonType: "string" },
        categoryId: { bsonType: "string" },
        eventData: {
          bsonType: "object",
          properties: {
            page: { bsonType: "string" },
            referrer: { bsonType: "string" },
            userAgent: { bsonType: "string" },
            ipAddress: { bsonType: "string" },
            deviceType: { bsonType: "string" },
            browser: { bsonType: "string" },
            os: { bsonType: "string" }
          }
        },
        value: { bsonType: "number" },
        currency: { bsonType: "string" }
      }
    }
  }
});

// Product Reviews Sentiment Collection
db.createCollection("product_reviews_sentiment", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["productId", "reviewId", "sentiment", "confidence", "timestamp"],
      properties: {
        productId: { bsonType: "string" },
        reviewId: { bsonType: "string" },
        sentiment: {
          bsonType: "string",
          enum: ["positive", "negative", "neutral"]
        },
        confidence: { bsonType: "number" },
        polarity: { bsonType: "number" },
        subjectivity: { bsonType: "number" },
        keyPhrases: {
          bsonType: "array",
          items: { bsonType: "string" }
        },
        entities: {
          bsonType: "array",
          items: {
            bsonType: "object",
            properties: {
              text: { bsonType: "string" },
              label: { bsonType: "string" }
            }
          }
        },
        timestamp: { bsonType: "date" },
        modelVersion: { bsonType: "string" }
      }
    }
  }
});

// Recommendation Models Collection
db.createCollection("recommendation_models", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["modelType", "version", "status", "createdAt"],
      properties: {
        modelType: {
          bsonType: "string",
          enum: ["collaborative", "content_based", "hybrid", "trending"]
        },
        version: { bsonType: "string" },
        status: {
          bsonType: "string",
          enum: ["training", "ready", "deprecated", "error"]
        },
        modelData: {
          bsonType: "object",
          description: "Serialized model data"
        },
        parameters: {
          bsonType: "object",
          description: "Model hyperparameters"
        },
        performance: {
          bsonType: "object",
          properties: {
            accuracy: { bsonType: "number" },
            precision: { bsonType: "number" },
            recall: { bsonType: "number" },
            f1Score: { bsonType: "number" }
          }
        },
        trainingData: {
          bsonType: "object",
          properties: {
            startDate: { bsonType: "date" },
            endDate: { bsonType: "date" },
            recordCount: { bsonType: "number" }
          }
        },
        createdAt: { bsonType: "date" },
        updatedAt: { bsonType: "date" }
      }
    }
  }
});

// Vector Search Index Collection
db.createCollection("vector_search_index", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["vectorId", "productId", "vector", "vectorType", "createdAt"],
      properties: {
        vectorId: { bsonType: "string" },
        productId: { bsonType: "string" },
        vector: {
          bsonType: "array",
          items: { bsonType: "number" }
        },
        vectorType: {
          bsonType: "string",
          enum: ["product_embedding", "user_embedding", "category_embedding", "brand_embedding"]
        },
        metadata: {
          bsonType: "object",
          properties: {
            category: { bsonType: "string" },
            brand: { bsonType: "string" },
            price: { bsonType: "number" },
            rating: { bsonType: "number" }
          }
        },
        createdAt: { bsonType: "date" },
        updatedAt: { bsonType: "date" }
      }
    }
  }
});

// Create indexes for performance

// User AI Profiles indexes
db.user_ai_profiles.createIndex({ "userId": 1 }, { unique: true });
db.user_ai_profiles.createIndex({ "updatedAt": -1 });

// Product AI Features indexes
db.product_ai_features.createIndex({ "productId": 1 }, { unique: true });
db.product_ai_features.createIndex({ "sentimentScore": -1 });
db.product_ai_features.createIndex({ "trendScore": -1 });
db.product_ai_features.createIndex({ "aiTags": 1 });

// Search Analytics indexes
db.search_analytics.createIndex({ "timestamp": -1 });
db.search_analytics.createIndex({ "query": "text" });
db.search_analytics.createIndex({ "userId": 1, "timestamp": -1 });
db.search_analytics.createIndex({ "sessionId": 1 });

// User Behavior Analytics indexes
db.user_behavior_analytics.createIndex({ "userId": 1, "timestamp": -1 });
db.user_behavior_analytics.createIndex({ "eventType": 1, "timestamp": -1 });
db.user_behavior_analytics.createIndex({ "productId": 1, "timestamp": -1 });
db.user_behavior_analytics.createIndex({ "sessionId": 1, "timestamp": -1 });

// Product Reviews Sentiment indexes
db.product_reviews_sentiment.createIndex({ "productId": 1, "timestamp": -1 });
db.product_reviews_sentiment.createIndex({ "sentiment": 1 });
db.product_reviews_sentiment.createIndex({ "confidence": -1 });

// Recommendation Models indexes
db.recommendation_models.createIndex({ "modelType": 1, "version": 1 }, { unique: true });
db.recommendation_models.createIndex({ "status": 1 });
db.recommendation_models.createIndex({ "createdAt": -1 });

// Vector Search Index indexes
db.vector_search_index.createIndex({ "productId": 1 });
db.vector_search_index.createIndex({ "vectorType": 1 });
db.vector_search_index.createIndex({ "createdAt": -1 });

// Create text search indexes
db.search_analytics.createIndex({ "query": "text" });
db.product_ai_features.createIndex({ "aiTags": "text" });

// Create compound indexes for common queries
db.user_behavior_analytics.createIndex({
  "userId": 1,
  "eventType": 1,
  "timestamp": -1
});

db.search_analytics.createIndex({
  "userId": 1,
  "timestamp": -1
});

db.product_ai_features.createIndex({
  "sentimentScore": -1,
  "trendScore": -1
});

// Create TTL indexes for data retention
db.search_analytics.createIndex({ "timestamp": 1 }, { expireAfterSeconds: 7776000 }); // 90 days
db.user_behavior_analytics.createIndex({ "timestamp": 1 }, { expireAfterSeconds: 15552000 }); // 180 days

print("MongoDB collections and indexes created successfully!");
