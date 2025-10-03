export interface Product {
  id: string;
  name: string;
  description: string;
  price: number;
  originalPrice?: number;
  category: Category;
  subcategory?: string;
  brand: string;
  images: ProductImage[];
  variants: ProductVariant[];
  specifications: ProductSpecification[];
  tags: string[];
  rating: number;
  reviewCount: number;
  stock: number;
  isActive: boolean;
  isFeatured: boolean;
  isOnSale: boolean;
  discountPercentage?: number;
  createdAt: Date;
  updatedAt: Date;
  aiFeatures?: AIProductFeatures;
}

export interface Category {
  id: string;
  name: string;
  description: string;
  image: string;
  parentId?: string;
  children?: Category[];
  isActive: boolean;
}

export interface ProductImage {
  id: string;
  url: string;
  alt: string;
  isPrimary: boolean;
  order: number;
  aiTags?: string[];
}

export interface ProductVariant {
  id: string;
  name: string;
  type: 'size' | 'color' | 'material' | 'style';
  value: string;
  priceModifier: number;
  stock: number;
  sku: string;
  image?: string;
}

export interface ProductSpecification {
  name: string;
  value: string;
  unit?: string;
}

export interface AIProductFeatures {
  embeddings: number[];
  similarProducts: string[];
  recommendedFor: string[];
  visualSearchTags: string[];
  sentimentScore: number;
  trendScore: number;
  seasonalityScore: number;
}

export interface ProductFilter {
  categories?: string[];
  priceRange?: { min: number; max: number };
  brands?: string[];
  rating?: number;
  inStock?: boolean;
  onSale?: boolean;
  tags?: string[];
  searchQuery?: string;
}

export interface ProductSearchResult {
  products: Product[];
  totalCount: number;
  filters: ProductFilter;
  suggestions: string[];
  aiRecommendations?: Product[];
}
