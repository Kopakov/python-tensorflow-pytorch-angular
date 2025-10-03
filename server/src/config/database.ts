import mongoose from 'mongoose';
import { PrismaClient } from '@prisma/client';
import { logger } from './logger';

// MongoDB connection
export const connectDatabase = async (): Promise<void> => {
  try {
    const mongoUri = process.env.MONGODB_URI || 'mongodb://localhost:27017/ecommerce';

    await mongoose.connect(mongoUri, {
      maxPoolSize: 10,
      serverSelectionTimeoutMS: 5000,
      socketTimeoutMS: 45000,
      bufferCommands: false,
      bufferMaxEntries: 0,
    });

    logger.info('✅ MongoDB connected successfully');
  } catch (error) {
    logger.error('❌ MongoDB connection failed:', error);
    throw error;
  }
};

// Prisma client for SQL Server
export const prisma = new PrismaClient({
  log: ['query', 'info', 'warn', 'error'],
});

export const connectPrisma = async (): Promise<void> => {
  try {
    await prisma.$connect();
    logger.info('✅ Prisma (SQL Server) connected successfully');
  } catch (error) {
    logger.error('❌ Prisma connection failed:', error);
    throw error;
  }
};

// Database health check
export const checkDatabaseHealth = async (): Promise<boolean> => {
  try {
    // Check MongoDB
    const mongoState = mongoose.connection.readyState;
    if (mongoState !== 1) {
      logger.warn('MongoDB connection is not ready');
      return false;
    }

    // Check Prisma (SQL Server)
    await prisma.$queryRaw`SELECT 1`;

    return true;
  } catch (error) {
    logger.error('Database health check failed:', error);
    return false;
  }
};

// Graceful disconnect
export const disconnectDatabases = async (): Promise<void> => {
  try {
    await mongoose.disconnect();
    await prisma.$disconnect();
    logger.info('✅ Databases disconnected successfully');
  } catch (error) {
    logger.error('❌ Error disconnecting databases:', error);
    throw error;
  }
};
