-- AI-Powered E-Commerce Database Schema
-- SQL Server Database Schema for Core Business Data

-- Create database
CREATE DATABASE ECommerceAI;
GO

USE ECommerceAI;
GO

-- Users table
CREATE TABLE Users (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    Email NVARCHAR(255) NOT NULL UNIQUE,
    FirstName NVARCHAR(100) NOT NULL,
    LastName NVARCHAR(100) NOT NULL,
    Phone NVARCHAR(20),
    Avatar NVARCHAR(500),
    Role NVARCHAR(20) NOT NULL DEFAULT 'customer',
    IsActive BIT NOT NULL DEFAULT 1,
    IsEmailVerified BIT NOT NULL DEFAULT 0,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    LastLoginAt DATETIME2,
    PasswordHash NVARCHAR(255) NOT NULL,
    Salt NVARCHAR(255) NOT NULL,
    RefreshToken NVARCHAR(500),
    RefreshTokenExpiry DATETIME2
);

-- User preferences table
CREATE TABLE UserPreferences (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    UserId UNIQUEIDENTIFIER NOT NULL,
    Language NVARCHAR(10) NOT NULL DEFAULT 'en',
    Currency NVARCHAR(3) NOT NULL DEFAULT 'USD',
    Timezone NVARCHAR(50) NOT NULL DEFAULT 'UTC',
    Theme NVARCHAR(10) NOT NULL DEFAULT 'light',
    EmailNotifications BIT NOT NULL DEFAULT 1,
    PushNotifications BIT NOT NULL DEFAULT 1,
    MarketingEmails BIT NOT NULL DEFAULT 0,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (UserId) REFERENCES Users(Id) ON DELETE CASCADE
);

-- Addresses table
CREATE TABLE Addresses (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    UserId UNIQUEIDENTIFIER NOT NULL,
    Type NVARCHAR(20) NOT NULL, -- 'billing' or 'shipping'
    FirstName NVARCHAR(100) NOT NULL,
    LastName NVARCHAR(100) NOT NULL,
    Company NVARCHAR(100),
    Address1 NVARCHAR(255) NOT NULL,
    Address2 NVARCHAR(255),
    City NVARCHAR(100) NOT NULL,
    State NVARCHAR(100) NOT NULL,
    PostalCode NVARCHAR(20) NOT NULL,
    Country NVARCHAR(100) NOT NULL,
    Phone NVARCHAR(20),
    IsDefault BIT NOT NULL DEFAULT 0,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (UserId) REFERENCES Users(Id) ON DELETE CASCADE
);

-- Categories table
CREATE TABLE Categories (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    Name NVARCHAR(100) NOT NULL,
    Description NVARCHAR(500),
    Image NVARCHAR(500),
    ParentId UNIQUEIDENTIFIER,
    IsActive BIT NOT NULL DEFAULT 1,
    SortOrder INT NOT NULL DEFAULT 0,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (ParentId) REFERENCES Categories(Id)
);

-- Brands table
CREATE TABLE Brands (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    Name NVARCHAR(100) NOT NULL UNIQUE,
    Description NVARCHAR(500),
    Logo NVARCHAR(500),
    Website NVARCHAR(255),
    IsActive BIT NOT NULL DEFAULT 1,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE()
);

-- Products table
CREATE TABLE Products (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    Name NVARCHAR(255) NOT NULL,
    Description NVARCHAR(MAX),
    ShortDescription NVARCHAR(500),
    SKU NVARCHAR(100) NOT NULL UNIQUE,
    Price DECIMAL(10,2) NOT NULL,
    OriginalPrice DECIMAL(10,2),
    CategoryId UNIQUEIDENTIFIER NOT NULL,
    BrandId UNIQUEIDENTIFIER NOT NULL,
    Stock INT NOT NULL DEFAULT 0,
    MinStock INT NOT NULL DEFAULT 0,
    Weight DECIMAL(8,2),
    Dimensions NVARCHAR(100), -- "LxWxH"
    IsActive BIT NOT NULL DEFAULT 1,
    IsFeatured BIT NOT NULL DEFAULT 0,
    IsOnSale BIT NOT NULL DEFAULT 0,
    DiscountPercentage DECIMAL(5,2),
    Rating DECIMAL(3,2) DEFAULT 0,
    ReviewCount INT DEFAULT 0,
    ViewCount INT DEFAULT 0,
    SortOrder INT DEFAULT 0,
    MetaTitle NVARCHAR(255),
    MetaDescription NVARCHAR(500),
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (CategoryId) REFERENCES Categories(Id),
    FOREIGN KEY (BrandId) REFERENCES Brands(Id)
);

-- Product images table
CREATE TABLE ProductImages (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    ProductId UNIQUEIDENTIFIER NOT NULL,
    Url NVARCHAR(500) NOT NULL,
    Alt NVARCHAR(255),
    IsPrimary BIT NOT NULL DEFAULT 0,
    SortOrder INT NOT NULL DEFAULT 0,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (ProductId) REFERENCES Products(Id) ON DELETE CASCADE
);

-- Product variants table
CREATE TABLE ProductVariants (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    ProductId UNIQUEIDENTIFIER NOT NULL,
    Name NVARCHAR(100) NOT NULL,
    Type NVARCHAR(20) NOT NULL, -- 'size', 'color', 'material', 'style'
    Value NVARCHAR(100) NOT NULL,
    PriceModifier DECIMAL(10,2) NOT NULL DEFAULT 0,
    Stock INT NOT NULL DEFAULT 0,
    SKU NVARCHAR(100),
    Image NVARCHAR(500),
    IsActive BIT NOT NULL DEFAULT 1,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (ProductId) REFERENCES Products(Id) ON DELETE CASCADE
);

-- Product specifications table
CREATE TABLE ProductSpecifications (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    ProductId UNIQUEIDENTIFIER NOT NULL,
    Name NVARCHAR(100) NOT NULL,
    Value NVARCHAR(255) NOT NULL,
    Unit NVARCHAR(20),
    SortOrder INT NOT NULL DEFAULT 0,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (ProductId) REFERENCES Products(Id) ON DELETE CASCADE
);

-- Product tags table
CREATE TABLE ProductTags (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    ProductId UNIQUEIDENTIFIER NOT NULL,
    Tag NVARCHAR(50) NOT NULL,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (ProductId) REFERENCES Products(Id) ON DELETE CASCADE,
    UNIQUE(ProductId, Tag)
);

-- Shopping cart table
CREATE TABLE ShoppingCart (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    UserId UNIQUEIDENTIFIER,
    SessionId NVARCHAR(255),
    ProductId UNIQUEIDENTIFIER NOT NULL,
    VariantId UNIQUEIDENTIFIER,
    Quantity INT NOT NULL DEFAULT 1,
    AddedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (UserId) REFERENCES Users(Id) ON DELETE CASCADE,
    FOREIGN KEY (ProductId) REFERENCES Products(Id) ON DELETE CASCADE,
    FOREIGN KEY (VariantId) REFERENCES ProductVariants(Id)
);

-- Wishlist table
CREATE TABLE Wishlist (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    UserId UNIQUEIDENTIFIER NOT NULL,
    ProductId UNIQUEIDENTIFIER NOT NULL,
    AddedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (UserId) REFERENCES Users(Id) ON DELETE CASCADE,
    FOREIGN KEY (ProductId) REFERENCES Products(Id) ON DELETE CASCADE,
    UNIQUE(UserId, ProductId)
);

-- Orders table
CREATE TABLE Orders (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    OrderNumber NVARCHAR(50) NOT NULL UNIQUE,
    UserId UNIQUEIDENTIFIER NOT NULL,
    Status NVARCHAR(20) NOT NULL DEFAULT 'pending',
    Subtotal DECIMAL(10,2) NOT NULL,
    Tax DECIMAL(10,2) NOT NULL DEFAULT 0,
    Shipping DECIMAL(10,2) NOT NULL DEFAULT 0,
    Discount DECIMAL(10,2) NOT NULL DEFAULT 0,
    Total DECIMAL(10,2) NOT NULL,
    Currency NVARCHAR(3) NOT NULL DEFAULT 'USD',
    Notes NVARCHAR(500),
    TrackingNumber NVARCHAR(100),
    EstimatedDelivery DATETIME2,
    DeliveredAt DATETIME2,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (UserId) REFERENCES Users(Id)
);

-- Order items table
CREATE TABLE OrderItems (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    OrderId UNIQUEIDENTIFIER NOT NULL,
    ProductId UNIQUEIDENTIFIER NOT NULL,
    VariantId UNIQUEIDENTIFIER,
    ProductName NVARCHAR(255) NOT NULL,
    ProductSKU NVARCHAR(100) NOT NULL,
    ProductImage NVARCHAR(500),
    VariantType NVARCHAR(20),
    VariantValue NVARCHAR(100),
    Quantity INT NOT NULL,
    UnitPrice DECIMAL(10,2) NOT NULL,
    TotalPrice DECIMAL(10,2) NOT NULL,
    DiscountAmount DECIMAL(10,2) DEFAULT 0,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (OrderId) REFERENCES Orders(Id) ON DELETE CASCADE,
    FOREIGN KEY (ProductId) REFERENCES Products(Id),
    FOREIGN KEY (VariantId) REFERENCES ProductVariants(Id)
);

-- Order addresses table
CREATE TABLE OrderAddresses (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    OrderId UNIQUEIDENTIFIER NOT NULL,
    Type NVARCHAR(20) NOT NULL, -- 'billing' or 'shipping'
    FirstName NVARCHAR(100) NOT NULL,
    LastName NVARCHAR(100) NOT NULL,
    Company NVARCHAR(100),
    Address1 NVARCHAR(255) NOT NULL,
    Address2 NVARCHAR(255),
    City NVARCHAR(100) NOT NULL,
    State NVARCHAR(100) NOT NULL,
    PostalCode NVARCHAR(20) NOT NULL,
    Country NVARCHAR(100) NOT NULL,
    Phone NVARCHAR(20),
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (OrderId) REFERENCES Orders(Id) ON DELETE CASCADE
);

-- Payments table
CREATE TABLE Payments (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    OrderId UNIQUEIDENTIFIER NOT NULL,
    PaymentMethod NVARCHAR(20) NOT NULL,
    Status NVARCHAR(20) NOT NULL DEFAULT 'pending',
    Amount DECIMAL(10,2) NOT NULL,
    Currency NVARCHAR(3) NOT NULL DEFAULT 'USD',
    TransactionId NVARCHAR(255),
    Gateway NVARCHAR(50),
    ProcessedAt DATETIME2,
    FailureReason NVARCHAR(500),
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (OrderId) REFERENCES Orders(Id)
);

-- Reviews table
CREATE TABLE Reviews (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    ProductId UNIQUEIDENTIFIER NOT NULL,
    UserId UNIQUEIDENTIFIER NOT NULL,
    OrderId UNIQUEIDENTIFIER,
    Rating INT NOT NULL CHECK (Rating >= 1 AND Rating <= 5),
    Title NVARCHAR(255),
    Comment NVARCHAR(MAX),
    IsVerified BIT NOT NULL DEFAULT 0,
    IsApproved BIT NOT NULL DEFAULT 1,
    HelpfulCount INT NOT NULL DEFAULT 0,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (ProductId) REFERENCES Products(Id) ON DELETE CASCADE,
    FOREIGN KEY (UserId) REFERENCES Users(Id),
    FOREIGN KEY (OrderId) REFERENCES Orders(Id)
);

-- Coupons table
CREATE TABLE Coupons (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    Code NVARCHAR(50) NOT NULL UNIQUE,
    Type NVARCHAR(20) NOT NULL, -- 'percentage', 'fixed', 'free_shipping'
    Value DECIMAL(10,2) NOT NULL,
    Description NVARCHAR(500),
    MinimumAmount DECIMAL(10,2),
    MaximumDiscount DECIMAL(10,2),
    UsageLimit INT,
    UsedCount INT NOT NULL DEFAULT 0,
    IsActive BIT NOT NULL DEFAULT 1,
    ValidFrom DATETIME2 NOT NULL,
    ValidUntil DATETIME2 NOT NULL,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE()
);

-- AI Features table
CREATE TABLE AIFeatures (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    ProductId UNIQUEIDENTIFIER NOT NULL,
    FeatureType NVARCHAR(50) NOT NULL, -- 'embedding', 'sentiment', 'category'
    FeatureData NVARCHAR(MAX) NOT NULL, -- JSON data
    ModelVersion NVARCHAR(20),
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (ProductId) REFERENCES Products(Id) ON DELETE CASCADE
);

-- Analytics events table
CREATE TABLE AnalyticsEvents (
    Id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    UserId UNIQUEIDENTIFIER,
    SessionId NVARCHAR(255),
    EventType NVARCHAR(50) NOT NULL,
    EventData NVARCHAR(MAX), -- JSON data
    ProductId UNIQUEIDENTIFIER,
    CategoryId UNIQUEIDENTIFIER,
    IpAddress NVARCHAR(45),
    UserAgent NVARCHAR(500),
    CreatedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    FOREIGN KEY (UserId) REFERENCES Users(Id),
    FOREIGN KEY (ProductId) REFERENCES Products(Id),
    FOREIGN KEY (CategoryId) REFERENCES Categories(Id)
);

-- Create indexes for performance
CREATE INDEX IX_Users_Email ON Users(Email);
CREATE INDEX IX_Users_Role ON Users(Role);
CREATE INDEX IX_Products_CategoryId ON Products(CategoryId);
CREATE INDEX IX_Products_BrandId ON Products(BrandId);
CREATE INDEX IX_Products_IsActive ON Products(IsActive);
CREATE INDEX IX_Products_IsFeatured ON Products(IsFeatured);
CREATE INDEX IX_Products_IsOnSale ON Products(IsOnSale);
CREATE INDEX IX_Products_Price ON Products(Price);
CREATE INDEX IX_Products_Rating ON Products(Rating);
CREATE INDEX IX_Orders_UserId ON Orders(UserId);
CREATE INDEX IX_Orders_Status ON Orders(Status);
CREATE INDEX IX_Orders_CreatedAt ON Orders(CreatedAt);
CREATE INDEX IX_OrderItems_OrderId ON OrderItems(OrderId);
CREATE INDEX IX_OrderItems_ProductId ON OrderItems(ProductId);
CREATE INDEX IX_Reviews_ProductId ON Reviews(ProductId);
CREATE INDEX IX_Reviews_UserId ON Reviews(UserId);
CREATE INDEX IX_Reviews_Rating ON Reviews(Rating);
CREATE INDEX IX_ShoppingCart_UserId ON ShoppingCart(UserId);
CREATE INDEX IX_ShoppingCart_SessionId ON ShoppingCart(SessionId);
CREATE INDEX IX_Wishlist_UserId ON Wishlist(UserId);
CREATE INDEX IX_AnalyticsEvents_UserId ON AnalyticsEvents(UserId);
CREATE INDEX IX_AnalyticsEvents_EventType ON AnalyticsEvents(EventType);
CREATE INDEX IX_AnalyticsEvents_CreatedAt ON AnalyticsEvents(CreatedAt);

-- Create full-text search indexes
CREATE FULLTEXT CATALOG ECommerceFullTextCatalog;
CREATE FULLTEXT INDEX ON Products(Name, Description, ShortDescription) 
    KEY INDEX PK_Products ON ECommerceFullTextCatalog;
CREATE FULLTEXT INDEX ON Categories(Name, Description) 
    KEY INDEX PK_Categories ON ECommerceFullTextCatalog;
CREATE FULLTEXT INDEX ON Brands(Name, Description) 
    KEY INDEX PK_Brands ON ECommerceFullTextCatalog;

-- Create stored procedures for common operations
GO

-- Stored procedure to get product recommendations
CREATE PROCEDURE GetProductRecommendations
    @UserId UNIQUEIDENTIFIER,
    @Limit INT = 10
AS
BEGIN
    -- This would implement recommendation logic
    -- For now, return featured products
    SELECT TOP (@Limit)
        p.Id,
        p.Name,
        p.Description,
        p.Price,
        p.OriginalPrice,
        p.Rating,
        p.ReviewCount,
        pi.Url as ImageUrl
    FROM Products p
    LEFT JOIN ProductImages pi ON p.Id = pi.ProductId AND pi.IsPrimary = 1
    WHERE p.IsActive = 1 AND p.IsFeatured = 1
    ORDER BY p.Rating DESC, p.ReviewCount DESC;
END
GO

-- Stored procedure to update product ratings
CREATE PROCEDURE UpdateProductRating
    @ProductId UNIQUEIDENTIFIER
AS
BEGIN
    UPDATE Products 
    SET 
        Rating = (
            SELECT AVG(CAST(Rating AS FLOAT))
            FROM Reviews 
            WHERE ProductId = @ProductId AND IsApproved = 1
        ),
        ReviewCount = (
            SELECT COUNT(*)
            FROM Reviews 
            WHERE ProductId = @ProductId AND IsApproved = 1
        )
    WHERE Id = @ProductId;
END
GO

-- Create triggers for automatic updates
CREATE TRIGGER TR_Products_UpdateRating
ON Reviews
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    DECLARE @ProductId UNIQUEIDENTIFIER;
    
    -- Get affected product IDs
    SELECT @ProductId = ProductId FROM inserted
    UNION
    SELECT @ProductId = ProductId FROM deleted;
    
    -- Update product ratings
    EXEC UpdateProductRating @ProductId;
END
GO

-- Create view for product details with all related data
CREATE VIEW ProductDetails AS
SELECT 
    p.Id,
    p.Name,
    p.Description,
    p.ShortDescription,
    p.SKU,
    p.Price,
    p.OriginalPrice,
    p.Stock,
    p.Rating,
    p.ReviewCount,
    p.ViewCount,
    p.IsActive,
    p.IsFeatured,
    p.IsOnSale,
    p.DiscountPercentage,
    c.Name as CategoryName,
    c.Id as CategoryId,
    b.Name as BrandName,
    b.Id as BrandId,
    pi.Url as PrimaryImageUrl
FROM Products p
LEFT JOIN Categories c ON p.CategoryId = c.Id
LEFT JOIN Brands b ON p.BrandId = b.Id
LEFT JOIN ProductImages pi ON p.Id = pi.ProductId AND pi.IsPrimary = 1;
GO
