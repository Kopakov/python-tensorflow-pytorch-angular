import { Component, OnInit, HostListener } from '@angular/core';
import { Router, NavigationEnd } from '@angular/router';
import { filter } from 'rxjs/operators';
import { AuthService } from './services/auth.service';
import { CartService } from './services/cart.service';
import { NotificationService } from './services/notification.service';

@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.scss']
})
export class AppComponent implements OnInit {
  title = 'AI-Powered E-Commerce';
  showBackToTop = false;
  showChatWidget = true;

  constructor(
    private router: Router,
    private authService: AuthService,
    private cartService: CartService,
    private notificationService: NotificationService
  ) { }

  ngOnInit(): void {
    this.initializeApp();
    this.setupRouterEvents();
    this.setupAuthState();
    this.setupNotifications();
  }

  @HostListener('window:scroll', [])
  onWindowScroll(): void {
    this.showBackToTop = window.pageYOffset > 300;
  }

  private initializeApp(): void {
    // Initialize any app-wide services
    this.cartService.initializeCart();

    // Check for PWA updates
    this.checkForUpdates();

    // Initialize analytics
    this.initializeAnalytics();
  }

  private setupRouterEvents(): void {
    this.router.events
      .pipe(filter(event => event instanceof NavigationEnd))
      .subscribe((event: NavigationEnd) => {
        // Track page views
        this.trackPageView(event.url);

        // Scroll to top on route change
        window.scrollTo(0, 0);
      });
  }

  private setupAuthState(): void {
    this.authService.isAuthenticated$.subscribe(isAuthenticated => {
      if (isAuthenticated) {
        // User is logged in, sync cart and load user data
        this.cartService.syncCartWithServer();
        this.loadUserPreferences();
      } else {
        // User is logged out, clear sensitive data
        this.cartService.clearCart();
      }
    });
  }

  private setupNotifications(): void {
    // Setup real-time notifications
    this.notificationService.initializeNotifications();

    // Listen for notification events
    this.notificationService.notifications$.subscribe(notification => {
      this.handleNotification(notification);
    });
  }

  private checkForUpdates(): void {
    // Check for PWA updates
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.addEventListener('message', (event) => {
        if (event.data && event.data.type === 'SW_UPDATE_AVAILABLE') {
          this.notificationService.showUpdateAvailable();
        }
      });
    }
  }

  private initializeAnalytics(): void {
    // Initialize Google Analytics or other analytics
    if (typeof gtag !== 'undefined') {
      gtag('config', 'GA_MEASUREMENT_ID');
    }
  }

  private trackPageView(url: string): void {
    // Track page view for analytics
    if (typeof gtag !== 'undefined') {
      gtag('config', 'GA_MEASUREMENT_ID', {
        page_path: url
      });
    }
  }

  private loadUserPreferences(): void {
    // Load user preferences and apply them
    const user = this.authService.getCurrentUser();
    if (user && user.preferences) {
      this.applyUserPreferences(user.preferences);
    }
  }

  private applyUserPreferences(preferences: any): void {
    // Apply theme
    if (preferences.theme) {
      document.body.classList.toggle('dark-theme', preferences.theme === 'dark');
    }

    // Apply other preferences
    // Language, currency, etc.
  }

  private handleNotification(notification: any): void {
    // Handle different types of notifications
    switch (notification.type) {
      case 'order_update':
        this.handleOrderUpdate(notification);
        break;
      case 'price_alert':
        this.handlePriceAlert(notification);
        break;
      case 'recommendation':
        this.handleRecommendation(notification);
        break;
      default:
        console.log('Unknown notification type:', notification.type);
    }
  }

  private handleOrderUpdate(notification: any): void {
    // Handle order update notifications
    this.notificationService.showSuccess(`Order ${notification.orderNumber} has been updated`);
  }

  private handlePriceAlert(notification: any): void {
    // Handle price alert notifications
    this.notificationService.showInfo(`Price alert: ${notification.productName} is now $${notification.newPrice}`);
  }

  private handleRecommendation(notification: any): void {
    // Handle recommendation notifications
    this.notificationService.showInfo(`New recommendation: ${notification.message}`);
  }

  scrollToTop(): void {
    window.scrollTo({
      top: 0,
      behavior: 'smooth'
    });
  }

  // PWA methods
  installPWA(): void {
    // Handle PWA installation
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.ready.then(registration => {
        // PWA is ready to be installed
        console.log('PWA ready for installation');
      });
    }
  }

  // Error handling
  @HostListener('window:error', ['$event'])
  onError(event: ErrorEvent): void {
    console.error('Global error:', event.error);
    // Send error to monitoring service
    this.reportError(event.error);
  }

  @HostListener('window:unhandledrejection', ['$event'])
  onUnhandledRejection(event: PromiseRejectionEvent): void {
    console.error('Unhandled promise rejection:', event.reason);
    // Send error to monitoring service
    this.reportError(event.reason);
  }

  private reportError(error: any): void {
    // Report error to monitoring service (e.g., Sentry)
    if (typeof Sentry !== 'undefined') {
      Sentry.captureException(error);
    }
  }
}