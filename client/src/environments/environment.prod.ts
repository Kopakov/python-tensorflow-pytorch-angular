export const environment = {
  production: true,
  apiUrl: 'https://api.yourecommerce.com/api',
  mlServiceUrl: 'https://ml.yourecommerce.com/api',
  stripePublishableKey: 'pk_live_your_stripe_publishable_key_here',
  socketUrl: 'https://api.yourecommerce.com',
  googleAnalyticsId: 'GA_MEASUREMENT_ID',
  sentryDsn: 'YOUR_SENTRY_DSN_HERE',
  features: {
    aiRecommendations: true,
    visualSearch: true,
    realTimeNotifications: true,
    pwa: true,
    darkMode: true,
    socialLogin: true
  },
  limits: {
    maxFileSize: 10 * 1024 * 1024, // 10MB
    maxImageSize: 5 * 1024 * 1024, // 5MB
    maxSearchResults: 1000,
    maxWishlistItems: 100,
    maxCartItems: 50
  },
  cache: {
    productCacheTime: 5 * 60 * 1000, // 5 minutes
    categoryCacheTime: 30 * 60 * 1000, // 30 minutes
    userCacheTime: 10 * 60 * 1000 // 10 minutes
  }
};
