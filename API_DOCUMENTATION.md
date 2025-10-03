# API Documentation

## Overview

The AI-Powered E-Commerce Platform provides comprehensive REST APIs for frontend applications, mobile apps, and third-party integrations. All APIs follow RESTful principles and return JSON responses.

## Base URLs

- **Development**: `http://localhost:3000/api`
- **Staging**: `https://staging-api.yourecommerce.com/api`
- **Production**: `https://api.yourecommerce.com/api`

## Authentication

Most endpoints require authentication using JWT tokens. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## Response Format

All API responses follow this format:

```json
{
  "success": true,
  "data": { ... },
  "message": "Operation completed successfully",
  "errors": [],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 100,
    "totalPages": 5
  }
}
```

## Error Handling

Errors are returned with appropriate HTTP status codes:

- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error

## Rate Limiting

- **General APIs**: 100 requests per 15 minutes per IP
- **Authentication APIs**: 10 requests per 15 minutes per IP
- **Search APIs**: 200 requests per 15 minutes per IP

## API Endpoints

### Authentication

#### POST /auth/register
Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securePassword123",
  "firstName": "John",
  "lastName": "Doe",
  "phone": "+1234567890",
  "acceptTerms": true,
  "acceptMarketing": false
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "firstName": "John",
      "lastName": "Doe",
      "role": "customer",
      "isActive": true,
      "isEmailVerified": false,
      "createdAt": "2024-01-01T00:00:00Z"
    },
    "token": "jwt-token",
    "refreshToken": "refresh-token",
    "expiresIn": 3600
  }
}
```

#### POST /auth/login
Authenticate user and return JWT token.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securePassword123",
  "rememberMe": true
}
```

#### POST /auth/refresh
Refresh JWT token using refresh token.

**Request Body:**
```json
{
  "refreshToken": "refresh-token"
}
```

#### POST /auth/logout
Logout user and invalidate tokens.

### Products

#### GET /products
Get paginated list of products with optional filtering.

**Query Parameters:**
- `page` (number): Page number (default: 1)
- `limit` (number): Items per page (default: 20)
- `category` (string): Filter by category ID
- `brand` (string): Filter by brand ID
- `minPrice` (number): Minimum price filter
- `maxPrice` (number): Maximum price filter
- `rating` (number): Minimum rating filter
- `inStock` (boolean): Filter by stock availability
- `onSale` (boolean): Filter by sale items
- `search` (string): Search query
- `sort` (string): Sort field (price, rating, name, createdAt)
- `order` (string): Sort order (asc, desc)

**Response:**
```json
{
  "success": true,
  "data": {
    "products": [
      {
        "id": "uuid",
        "name": "Product Name",
        "description": "Product description",
        "price": 99.99,
        "originalPrice": 129.99,
        "category": {
          "id": "uuid",
          "name": "Electronics"
        },
        "brand": {
          "id": "uuid",
          "name": "Brand Name"
        },
        "images": [
          {
            "id": "uuid",
            "url": "https://example.com/image.jpg",
            "alt": "Product image",
            "isPrimary": true
          }
        ],
        "rating": 4.5,
        "reviewCount": 123,
        "stock": 50,
        "isOnSale": true,
        "discountPercentage": 23
      }
    ],
    "totalCount": 1000,
    "filters": {
      "categories": [...],
      "brands": [...],
      "priceRange": { "min": 0, "max": 1000 }
    }
  },
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 1000,
    "totalPages": 50
  }
}
```

#### GET /products/:id
Get detailed product information.

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "name": "Product Name",
    "description": "Detailed product description",
    "price": 99.99,
    "originalPrice": 129.99,
    "category": { ... },
    "brand": { ... },
    "images": [ ... ],
    "variants": [
      {
        "id": "uuid",
        "name": "Size",
        "type": "size",
        "value": "Large",
        "priceModifier": 0,
        "stock": 10
      }
    ],
    "specifications": [
      {
        "name": "Material",
        "value": "Cotton",
        "unit": null
      }
    ],
    "tags": ["tag1", "tag2"],
    "rating": 4.5,
    "reviewCount": 123,
    "stock": 50,
    "isActive": true,
    "isFeatured": false,
    "isOnSale": true,
    "discountPercentage": 23,
    "aiFeatures": {
      "similarProducts": ["uuid1", "uuid2"],
      "recommendedFor": ["user1", "user2"],
      "visualSearchTags": ["tag1", "tag2"],
      "sentimentScore": 0.85
    }
  }
}
```

#### GET /products/search
Search products with advanced filtering and AI-powered features.

**Query Parameters:**
- `q` (string): Search query
- `page` (number): Page number
- `limit` (number): Items per page
- `filters` (object): Advanced filters
- `sort` (string): Sort field
- `order` (string): Sort order

#### POST /products/visual-search
Perform visual search using uploaded images.

**Request:** Multipart form data with image file

**Response:**
```json
{
  "success": true,
  "data": {
    "products": [ ... ],
    "similarityScores": [0.95, 0.87, 0.82],
    "searchMetadata": {
      "imageAnalysis": {
        "dominantColors": ["#FF0000", "#00FF00"],
        "detectedObjects": ["shirt", "person"],
        "style": "casual"
      }
    }
  }
}
```

### Categories

#### GET /categories
Get all product categories.

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "name": "Electronics",
      "description": "Electronic devices and accessories",
      "image": "https://example.com/category.jpg",
      "parentId": null,
      "children": [
        {
          "id": "uuid",
          "name": "Smartphones",
          "description": "Mobile phones and accessories"
        }
      ],
      "isActive": true,
      "productCount": 150
    }
  ]
}
```

#### GET /categories/:id/products
Get products in a specific category.

### Users

#### GET /users/profile
Get current user profile.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "email": "user@example.com",
    "firstName": "John",
    "lastName": "Doe",
    "phone": "+1234567890",
    "avatar": "https://example.com/avatar.jpg",
    "role": "customer",
    "preferences": {
      "language": "en",
      "currency": "USD",
      "timezone": "UTC",
      "theme": "light",
      "notifications": {
        "email": true,
        "push": true,
        "marketing": false
      }
    },
    "addresses": [ ... ],
    "paymentMethods": [ ... ],
    "isActive": true,
    "isEmailVerified": true,
    "createdAt": "2024-01-01T00:00:00Z",
    "lastLoginAt": "2024-01-01T12:00:00Z"
  }
}
```

#### PUT /users/profile
Update user profile.

**Request Body:**
```json
{
  "firstName": "John",
  "lastName": "Doe",
  "phone": "+1234567890",
  "preferences": {
    "language": "en",
    "currency": "USD",
    "theme": "dark"
  }
}
```

### Shopping Cart

#### GET /cart
Get current user's shopping cart.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "items": [
      {
        "id": "uuid",
        "product": {
          "id": "uuid",
          "name": "Product Name",
          "image": "https://example.com/image.jpg",
          "price": 99.99,
          "sku": "SKU123"
        },
        "variant": {
          "type": "size",
          "value": "Large"
        },
        "quantity": 2,
        "addedAt": "2024-01-01T00:00:00Z"
      }
    ],
    "totals": {
      "subtotal": 199.98,
      "tax": 16.00,
      "shipping": 9.99,
      "discount": 0,
      "total": 225.97,
      "currency": "USD",
      "itemCount": 2
    }
  }
}
```

#### POST /cart/items
Add item to cart.

**Request Body:**
```json
{
  "productId": "uuid",
  "variantId": "uuid",
  "quantity": 2
}
```

#### PUT /cart/items/:id
Update cart item quantity.

**Request Body:**
```json
{
  "quantity": 3
}
```

#### DELETE /cart/items/:id
Remove item from cart.

### Orders

#### GET /orders
Get user's order history.

**Query Parameters:**
- `page` (number): Page number
- `limit` (number): Items per page
- `status` (string): Filter by order status

#### POST /orders
Create new order.

**Request Body:**
```json
{
  "items": [
    {
      "productId": "uuid",
      "variantId": "uuid",
      "quantity": 2
    }
  ],
  "shippingAddress": {
    "firstName": "John",
    "lastName": "Doe",
    "address1": "123 Main St",
    "city": "New York",
    "state": "NY",
    "postalCode": "10001",
    "country": "US"
  },
  "billingAddress": { ... },
  "paymentMethod": {
    "type": "credit_card",
    "token": "stripe_token"
  },
  "shippingMethod": "standard"
}
```

#### GET /orders/:id
Get order details.

### AI/ML Endpoints

#### GET /ai/recommendations/:userId
Get personalized product recommendations.

**Query Parameters:**
- `limit` (number): Number of recommendations (default: 10)
- `algorithm` (string): Recommendation algorithm (collaborative, content_based, hybrid)

#### GET /ai/similar/:productId
Get similar products.

**Query Parameters:**
- `limit` (number): Number of similar products (default: 8)
- `algorithm` (string): Similarity algorithm

#### POST /ai/sentiment
Analyze text sentiment.

**Request Body:**
```json
{
  "text": "This product is amazing!",
  "productId": "uuid"
}
```

#### POST /ai/visual-search
Perform visual search using AI.

**Request:** Multipart form data with image file

### Analytics

#### GET /analytics/insights
Get AI-powered analytics insights.

**Query Parameters:**
- `timeRange` (string): Time range (7d, 30d, 90d)
- `category` (string): Category filter
- `userId` (string): User-specific insights

#### POST /analytics/events
Track user events.

**Request Body:**
```json
{
  "eventType": "product_view",
  "productId": "uuid",
  "eventData": {
    "page": "/products/uuid",
    "referrer": "https://google.com"
  }
}
```

## WebSocket Events

### Connection
Connect to WebSocket at `ws://localhost:3000` (development) or `wss://api.yourecommerce.com` (production).

### Events

#### order:update
Real-time order status updates.

```json
{
  "type": "order:update",
  "data": {
    "orderId": "uuid",
    "status": "shipped",
    "trackingNumber": "1Z999AA1234567890",
    "estimatedDelivery": "2024-01-05T00:00:00Z"
  }
}
```

#### recommendation:new
New personalized recommendations.

```json
{
  "type": "recommendation:new",
  "data": {
    "userId": "uuid",
    "recommendations": [ ... ]
  }
}
```

#### price:alert
Price drop notifications.

```json
{
  "type": "price:alert",
  "data": {
    "productId": "uuid",
    "productName": "Product Name",
    "oldPrice": 99.99,
    "newPrice": 79.99,
    "discountPercentage": 20
  }
}
```

## SDKs and Libraries

### JavaScript/TypeScript
```bash
npm install @yourecommerce/api-client
```

```typescript
import { ECommerceAPI } from '@yourecommerce/api-client';

const api = new ECommerceAPI({
  baseURL: 'https://api.yourecommerce.com',
  apiKey: 'your-api-key'
});

const products = await api.products.list({ page: 1, limit: 20 });
```

### Python
```bash
pip install yourecommerce-api
```

```python
from yourecommerce import ECommerceAPI

api = ECommerceAPI(
    base_url='https://api.yourecommerce.com',
    api_key='your-api-key'
)

products = api.products.list(page=1, limit=20)
```

## Testing

### Postman Collection
Import the Postman collection from `docs/postman-collection.json` for easy API testing.

### cURL Examples

```bash
# Get products
curl -X GET "https://api.yourecommerce.com/api/products?page=1&limit=20" \
  -H "Authorization: Bearer your-jwt-token"

# Create order
curl -X POST "https://api.yourecommerce.com/api/orders" \
  -H "Authorization: Bearer your-jwt-token" \
  -H "Content-Type: application/json" \
  -d '{"items": [{"productId": "uuid", "quantity": 2}]}'
```

## Support

For API support and questions:
- Email: api-support@yourecommerce.com
- Documentation: https://docs.yourecommerce.com
- Status Page: https://status.yourecommerce.com
