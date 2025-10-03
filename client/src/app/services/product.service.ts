import { Injectable } from '@angular/core';
import { Observable, BehaviorSubject } from 'rxjs';
import { map, tap } from 'rxjs/operators';
import { ApiService } from './api.service';
import { Product, ProductFilter, ProductSearchResult, Category } from '../models/product.model';

@Injectable({
  providedIn: 'root'
})
export class ProductService {
  private searchResultsSubject = new BehaviorSubject<ProductSearchResult | null>(null);
  private categoriesSubject = new BehaviorSubject<Category[]>([]);
  private featuredProductsSubject = new BehaviorSubject<Product[]>([]);
  private recentSearchesSubject = new BehaviorSubject<string[]>([]);

  public searchResults$ = this.searchResultsSubject.asObservable();
  public categories$ = this.categoriesSubject.asObservable();
  public featuredProducts$ = this.featuredProductsSubject.asObservable();
  public recentSearches$ = this.recentSearchesSubject.asObservable();

  constructor(private apiService: ApiService) {
    this.loadCategories();
    this.loadFeaturedProducts();
    this.loadRecentSearches();
  }

  // Product CRUD operations
  getProducts(page: number = 1, limit: number = 20, filters?: ProductFilter): Observable<ProductSearchResult> {
    const params = {
      page: page.toString(),
      limit: limit.toString(),
      ...filters
    };

    return this.apiService.getPublic<ProductSearchResult>('/products', params)
      .pipe(
        map(response => response.data),
        tap(result => {
          this.searchResultsSubject.next(result);
        })
      );
  }

  getProduct(id: string): Observable<Product> {
    return this.apiService.getPublic<Product>(`/products/${id}`)
      .pipe(map(response => response.data));
  }

  getProductBySlug(slug: string): Observable<Product> {
    return this.apiService.getPublic<Product>(`/products/slug/${slug}`)
      .pipe(map(response => response.data));
  }

  getSimilarProducts(productId: string, limit: number = 8): Observable<Product[]> {
    return this.apiService.getPublic<Product[]>(`/products/${productId}/similar`, { limit: limit.toString() })
      .pipe(map(response => response.data));
  }

  getRecommendedProducts(userId?: string, limit: number = 8): Observable<Product[]> {
    const params = userId ? { userId, limit: limit.toString() } : { limit: limit.toString() };
    return this.apiService.get<Product[]>(`/products/recommendations`, params)
      .pipe(map(response => response.data));
  }

  // Search functionality
  searchProducts(query: string, filters?: ProductFilter, page: number = 1, limit: number = 20): Observable<ProductSearchResult> {
    const searchParams = {
      q: query,
      page: page.toString(),
      limit: limit.toString(),
      ...filters
    };

    return this.apiService.getPublic<ProductSearchResult>('/products/search', searchParams)
      .pipe(
        map(response => response.data),
        tap(result => {
          this.searchResultsSubject.next(result);
          this.addToRecentSearches(query);
        })
      );
  }

  visualSearch(imageFile: File, limit: number = 20): Observable<ProductSearchResult> {
    return this.apiService.uploadFile<ProductSearchResult>('/products/visual-search', imageFile, { limit: limit.toString() })
      .pipe(
        map(response => response.data),
        tap(result => {
          this.searchResultsSubject.next(result);
        })
      );
  }

  getSearchSuggestions(query: string): Observable<string[]> {
    return this.apiService.getPublic<string[]>(`/products/search/suggestions`, { q: query })
      .pipe(map(response => response.data));
  }

  // Categories
  getCategories(): Observable<Category[]> {
    return this.apiService.getPublic<Category[]>('/categories')
      .pipe(
        map(response => response.data),
        tap(categories => {
          this.categoriesSubject.next(categories);
        })
      );
  }

  getCategory(id: string): Observable<Category> {
    return this.apiService.getPublic<Category>(`/categories/${id}`)
      .pipe(map(response => response.data));
  }

  getCategoryProducts(categoryId: string, page: number = 1, limit: number = 20, filters?: ProductFilter): Observable<ProductSearchResult> {
    const params = {
      page: page.toString(),
      limit: limit.toString(),
      ...filters
    };

    return this.apiService.getPublic<ProductSearchResult>(`/categories/${categoryId}/products`, params)
      .pipe(
        map(response => response.data),
        tap(result => {
          this.searchResultsSubject.next(result);
        })
      );
  }

  private loadCategories(): void {
    this.getCategories().subscribe();
  }

  // Featured and trending products
  getFeaturedProducts(): Observable<Product[]> {
    return this.apiService.getPublic<Product[]>('/products/featured')
      .pipe(
        map(response => response.data),
        tap(products => {
          this.featuredProductsSubject.next(products);
        })
      );
  }

  getTrendingProducts(limit: number = 8): Observable<Product[]> {
    return this.apiService.getPublic<Product[]>('/products/trending', { limit: limit.toString() })
      .pipe(map(response => response.data));
  }

  getOnSaleProducts(limit: number = 8): Observable<Product[]> {
    return this.apiService.getPublic<Product[]>('/products/on-sale', { limit: limit.toString() })
      .pipe(map(response => response.data));
  }

  getNewArrivals(limit: number = 8): Observable<Product[]> {
    return this.apiService.getPublic<Product[]>('/products/new-arrivals', { limit: limit.toString() })
      .pipe(map(response => response.data));
  }

  private loadFeaturedProducts(): void {
    this.getFeaturedProducts().subscribe();
  }

  // Product reviews and ratings
  getProductReviews(productId: string, page: number = 1, limit: number = 10): Observable<any> {
    return this.apiService.getPublic(`/products/${productId}/reviews`, {
      page: page.toString(),
      limit: limit.toString()
    }).pipe(map(response => response.data));
  }

  addProductReview(productId: string, review: any): Observable<any> {
    return this.apiService.post(`/products/${productId}/reviews`, review)
      .pipe(map(response => response.data));
  }

  // Wishlist and favorites
  addToWishlist(productId: string): Observable<any> {
    return this.apiService.post('/wishlist', { productId })
      .pipe(map(response => response.data));
  }

  removeFromWishlist(productId: string): Observable<any> {
    return this.apiService.delete(`/wishlist/${productId}`)
      .pipe(map(response => response.data));
  }

  getWishlist(): Observable<Product[]> {
    return this.apiService.get<Product[]>('/wishlist')
      .pipe(map(response => response.data));
  }

  // Price alerts
  createPriceAlert(productId: string, targetPrice: number): Observable<any> {
    return this.apiService.post('/price-alerts', { productId, targetPrice })
      .pipe(map(response => response.data));
  }

  getPriceAlerts(): Observable<any[]> {
    return this.apiService.get<any[]>('/price-alerts')
      .pipe(map(response => response.data));
  }

  // Recent searches
  private loadRecentSearches(): void {
    const searches = localStorage.getItem('recent_searches');
    if (searches) {
      try {
        this.recentSearchesSubject.next(JSON.parse(searches));
      } catch (error) {
        console.error('Error loading recent searches:', error);
      }
    }
  }

  private addToRecentSearches(query: string): void {
    const currentSearches = this.recentSearchesSubject.value;
    const filteredSearches = currentSearches.filter(search => search !== query);
    const newSearches = [query, ...filteredSearches].slice(0, 10); // Keep only 10 recent searches

    this.recentSearchesSubject.next(newSearches);
    localStorage.setItem('recent_searches', JSON.stringify(newSearches));
  }

  clearRecentSearches(): void {
    this.recentSearchesSubject.next([]);
    localStorage.removeItem('recent_searches');
  }

  // AI-powered features
  getPersonalizedRecommendations(userId: string, limit: number = 8): Observable<Product[]> {
    return this.apiService.get<Product[]>(`/ai/recommendations/${userId}`, { limit: limit.toString() })
      .pipe(map(response => response.data));
  }

  getTrendingInCategory(categoryId: string, limit: number = 8): Observable<Product[]> {
    return this.apiService.getPublic<Product[]>(`/ai/trending/${categoryId}`, { limit: limit.toString() })
      .pipe(map(response => response.data));
  }

  analyzeProductSentiment(productId: string): Observable<any> {
    return this.apiService.get<any>(`/ai/sentiment/${productId}`)
      .pipe(map(response => response.data));
  }

  // Admin functions (if user has admin role)
  createProduct(product: Partial<Product>): Observable<Product> {
    return this.apiService.post<Product>('/admin/products', product)
      .pipe(map(response => response.data));
  }

  updateProduct(id: string, product: Partial<Product>): Observable<Product> {
    return this.apiService.put<Product>(`/admin/products/${id}`, product)
      .pipe(map(response => response.data));
  }

  deleteProduct(id: string): Observable<any> {
    return this.apiService.delete(`/admin/products/${id}`)
      .pipe(map(response => response.data));
  }

  // Analytics
  trackProductView(productId: string): Observable<any> {
    return this.apiService.post('/analytics/product-view', { productId })
      .pipe(map(response => response.data));
  }

  trackProductSearch(query: string, resultsCount: number): Observable<any> {
    return this.apiService.post('/analytics/search', { query, resultsCount })
      .pipe(map(response => response.data));
  }
}
