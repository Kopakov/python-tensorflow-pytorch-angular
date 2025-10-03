export interface Cart {
  id: string;
  userId?: string;
  sessionId?: string;
  items: CartItem[];
  totals: CartTotals;
  appliedCoupons: AppliedCoupon[];
  shippingMethod?: ShippingMethod;
  createdAt: Date;
  updatedAt: Date;
  expiresAt?: Date;
}

export interface CartItem {
  id: string;
  productId: string;
  product: {
    id: string;
    name: string;
    image: string;
    price: number;
    originalPrice?: number;
    isOnSale: boolean;
    stock: number;
    sku: string;
  };
  variant?: {
    type: string;
    value: string;
    priceModifier: number;
  };
  quantity: number;
  addedAt: Date;
  notes?: string;
}

export interface CartTotals {
  subtotal: number;
  tax: number;
  shipping: number;
  discount: number;
  total: number;
  currency: string;
  itemCount: number;
}

export interface AppliedCoupon {
  code: string;
  type: 'percentage' | 'fixed' | 'free_shipping';
  value: number;
  description: string;
  minimumAmount?: number;
  maximumDiscount?: number;
  expiresAt?: Date;
}

export interface ShippingMethod {
  id: string;
  name: string;
  description: string;
  cost: number;
  estimatedDays: number;
  isFree: boolean;
  minimumOrderAmount?: number;
}

export interface CartUpdateRequest {
  itemId?: string;
  productId?: string;
  variant?: {
    type: string;
    value: string;
  };
  quantity: number;
  action: 'add' | 'update' | 'remove';
}

export interface CartValidationResult {
  isValid: boolean;
  errors: CartValidationError[];
  warnings: CartValidationWarning[];
  updatedItems: CartItem[];
}

export interface CartValidationError {
  type: 'out_of_stock' | 'price_changed' | 'product_unavailable' | 'invalid_variant';
  message: string;
  itemId: string;
  productId: string;
}

export interface CartValidationWarning {
  type: 'low_stock' | 'price_increase' | 'shipping_restriction';
  message: string;
  itemId: string;
  productId: string;
}

export interface Wishlist {
  id: string;
  userId: string;
  items: WishlistItem[];
  isPublic: boolean;
  name?: string;
  description?: string;
  createdAt: Date;
  updatedAt: Date;
}

export interface WishlistItem {
  id: string;
  productId: string;
  product: {
    id: string;
    name: string;
    image: string;
    price: number;
    originalPrice?: number;
    isOnSale: boolean;
    stock: number;
    sku: string;
  };
  addedAt: Date;
  notes?: string;
  priority: 'low' | 'medium' | 'high';
}
