export interface Order {
  id: string;
  orderNumber: string;
  userId: string;
  status: OrderStatus;
  items: OrderItem[];
  shipping: ShippingInfo;
  billing: BillingInfo;
  payment: PaymentInfo;
  totals: OrderTotals;
  notes?: string;
  trackingNumber?: string;
  estimatedDelivery?: Date;
  deliveredAt?: Date;
  createdAt: Date;
  updatedAt: Date;
  aiInsights?: AIOrderInsights;
}

export enum OrderStatus {
  PENDING = 'pending',
  CONFIRMED = 'confirmed',
  PROCESSING = 'processing',
  SHIPPED = 'shipped',
  DELIVERED = 'delivered',
  CANCELLED = 'cancelled',
  REFUNDED = 'refunded',
  RETURNED = 'returned'
}

export interface OrderItem {
  id: string;
  productId: string;
  product: {
    id: string;
    name: string;
    image: string;
    sku: string;
  };
  variant?: {
    type: string;
    value: string;
  };
  quantity: number;
  unitPrice: number;
  totalPrice: number;
  discount?: {
    type: 'percentage' | 'fixed';
    value: number;
    reason: string;
  };
}

export interface ShippingInfo {
  method: ShippingMethod;
  address: Address;
  cost: number;
  estimatedDays: number;
  carrier?: string;
  trackingUrl?: string;
}

export interface BillingInfo {
  address: Address;
  companyName?: string;
  taxId?: string;
}

export interface PaymentInfo {
  method: PaymentMethod;
  status: PaymentStatus;
  transactionId?: string;
  gateway: string;
  processedAt?: Date;
  failureReason?: string;
}

export enum ShippingMethod {
  STANDARD = 'standard',
  EXPRESS = 'express',
  OVERNIGHT = 'overnight',
  PICKUP = 'pickup'
}

export enum PaymentMethod {
  CREDIT_CARD = 'credit_card',
  DEBIT_CARD = 'debit_card',
  PAYPAL = 'paypal',
  APPLE_PAY = 'apple_pay',
  GOOGLE_PAY = 'google_pay',
  BANK_TRANSFER = 'bank_transfer',
  CASH_ON_DELIVERY = 'cash_on_delivery'
}

export enum PaymentStatus {
  PENDING = 'pending',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed',
  REFUNDED = 'refunded',
  PARTIALLY_REFUNDED = 'partially_refunded'
}

export interface OrderTotals {
  subtotal: number;
  tax: number;
  shipping: number;
  discount: number;
  total: number;
  currency: string;
}

export interface Address {
  firstName: string;
  lastName: string;
  company?: string;
  address1: string;
  address2?: string;
  city: string;
  state: string;
  postalCode: string;
  country: string;
  phone?: string;
}

export interface AIOrderInsights {
  riskScore: number;
  fraudProbability: number;
  recommendedActions: string[];
  customerSatisfactionPrediction: number;
  churnRisk: number;
  upsellOpportunities: string[];
  deliveryOptimization: {
    bestShippingMethod: ShippingMethod;
    estimatedDeliveryDate: Date;
    weatherImpact: number;
  };
}

export interface OrderFilter {
  status?: OrderStatus[];
  dateRange?: { start: Date; end: Date };
  amountRange?: { min: number; max: number };
  searchQuery?: string;
}

export interface OrderSummary {
  totalOrders: number;
  totalRevenue: number;
  averageOrderValue: number;
  statusBreakdown: { [key in OrderStatus]: number };
  recentOrders: Order[];
  topProducts: { productId: string; quantity: number; revenue: number }[];
}
