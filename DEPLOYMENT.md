# Deployment Guide

This guide covers deploying the AI-Powered E-Commerce Platform to various environments.

## Prerequisites

- Node.js 18+ and npm
- Python 3.9+
- Docker and Docker Compose
- AWS CLI configured
- SQL Server (for local development)
- MongoDB (for local development)
- Redis (for local development)

## Local Development Setup

### 1. Clone and Install Dependencies

```bash
git clone <repository-url>
cd python-tensorflow-pytorch-angular
npm run install-all
```

### 2. Environment Configuration

Create environment files:

```bash
# Root directory
cp .env.example .env

# Server directory
cp server/.env.example server/.env

# ML Service directory
cp ml-service/.env.example ml-service/.env
```

### 3. Database Setup

#### SQL Server
```bash
# Using Docker
docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=YourStrong@Passw0rd" \
   -p 1433:1433 --name sqlserver \
   -d mcr.microsoft.com/mssql/server:2019-latest

# Run schema
sqlcmd -S localhost -U sa -P YourStrong@Passw0rd -i database/schema.sql
```

#### MongoDB
```bash
# Using Docker
docker run -d --name mongodb -p 27017:27017 \
  -e MONGO_INITDB_ROOT_USERNAME=admin \
  -e MONGO_INITDB_ROOT_PASSWORD=password \
  mongo:7.0

# Run schema
mongo mongodb://admin:password@localhost:27017/ecommerce database/mongodb-schema.js
```

#### Redis
```bash
# Using Docker
docker run -d --name redis -p 6379:6379 redis:7.2-alpine
```

### 4. Start Development Servers

```bash
# Start all services
npm run dev

# Or start individually
npm run client    # Angular frontend on :4200
npm run server    # Node.js backend on :3000
npm run ml-service # Python ML service on :5000
```

## Docker Deployment

### 1. Build and Run with Docker Compose

```bash
# Build all images
docker-compose -f aws/docker-compose.yml build

# Start all services
docker-compose -f aws/docker-compose.yml up -d

# View logs
docker-compose -f aws/docker-compose.yml logs -f
```

### 2. Individual Service Deployment

```bash
# Frontend
cd client
docker build -t ecommerce-frontend .
docker run -p 4200:80 ecommerce-frontend

# Backend
cd server
docker build -t ecommerce-backend .
docker run -p 3000:3000 ecommerce-backend

# ML Service
cd ml-service
docker build -t ecommerce-ml .
docker run -p 5000:5000 ecommerce-ml
```

## AWS Deployment

### 1. Prerequisites

- AWS CLI configured with appropriate permissions
- Domain name and SSL certificate
- RDS SQL Server instance
- ElastiCache Redis cluster
- DocumentDB cluster

### 2. Deploy Infrastructure

```bash
# Deploy CloudFormation stack
aws cloudformation create-stack \
  --stack-name ecommerce-ai-platform \
  --template-body file://aws/cloudformation-template.yaml \
  --parameters ParameterKey=Environment,ParameterValue=prod \
               ParameterKey=DomainName,ParameterValue=yourecommerce.com \
               ParameterKey=CertificateArn,ParameterValue=arn:aws:acm:us-east-1:123456789012:certificate/12345678-1234-1234-1234-123456789012 \
               ParameterKey=DatabaseUsername,ParameterValue=admin \
               ParameterKey=DatabasePassword,ParameterValue=YourSecurePassword123! \
  --capabilities CAPABILITY_IAM
```

### 3. Build and Push Docker Images

```bash
# Get ECR repository URLs
aws ecr describe-repositories --region us-west-2

# Login to ECR
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-west-2.amazonaws.com

# Build and push images
docker build -t ecommerce-frontend ./client
docker tag ecommerce-frontend:latest 123456789012.dkr.ecr.us-west-2.amazonaws.com/prod-ecommerce-frontend:latest
docker push 123456789012.dkr.ecr.us-west-2.amazonaws.com/prod-ecommerce-frontend:latest

docker build -t ecommerce-backend ./server
docker tag ecommerce-backend:latest 123456789012.dkr.ecr.us-west-2.amazonaws.com/prod-ecommerce-backend:latest
docker push 123456789012.dkr.ecr.us-west-2.amazonaws.com/prod-ecommerce-backend:latest

docker build -t ecommerce-ml ./ml-service
docker tag ecommerce-ml:latest 123456789012.dkr.ecr.us-west-2.amazonaws.com/prod-ecommerce-ml:latest
docker push 123456789012.dkr.ecr.us-west-2.amazonaws.com/prod-ecommerce-ml:latest
```

### 4. Deploy ECS Services

```bash
# Update ECS services with new images
aws ecs update-service --cluster prod-ecommerce-cluster --service prod-ecommerce-backend-service --force-new-deployment
aws ecs update-service --cluster prod-ecommerce-cluster --service prod-ecommerce-frontend-service --force-new-deployment
aws ecs update-service --cluster prod-ecommerce-cluster --service prod-ecommerce-ml-service --force-new-deployment
```

## Environment-Specific Configuration

### Development
- Use local databases
- Enable debug logging
- Disable SSL for local development
- Use mock payment processing

### Staging
- Use smaller AWS instances
- Enable monitoring and logging
- Use staging payment credentials
- Test with production-like data

### Production
- Use production AWS instances
- Enable all security features
- Use production payment credentials
- Implement monitoring and alerting

## Monitoring and Logging

### CloudWatch
- Application logs: `/aws/ecs/prod-ecommerce`
- Custom metrics for business KPIs
- Alarms for error rates and performance

### Prometheus + Grafana
- Infrastructure metrics
- Application performance metrics
- Custom dashboards

### Jaeger
- Distributed tracing
- Performance analysis
- Error tracking

## Security Considerations

### Network Security
- VPC with private subnets
- Security groups with minimal access
- WAF for web application protection

### Data Security
- Encryption at rest and in transit
- Secrets management with AWS Secrets Manager
- Regular security updates

### Application Security
- JWT token authentication
- Input validation and sanitization
- Rate limiting and DDoS protection

## Scaling

### Horizontal Scaling
- ECS Auto Scaling based on CPU/memory
- Load balancer distribution
- Database read replicas

### Vertical Scaling
- Increase ECS task resources
- Upgrade RDS instance classes
- Optimize application performance

## Backup and Recovery

### Database Backups
- RDS automated backups
- Point-in-time recovery
- Cross-region backup replication

### Application Backups
- S3 versioning
- ECR image repositories
- Infrastructure as Code

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check security groups
   - Verify connection strings
   - Check database status

2. **Service Startup Failures**
   - Check ECS task logs
   - Verify environment variables
   - Check resource limits

3. **Performance Issues**
   - Monitor CloudWatch metrics
   - Check database performance
   - Review application logs

### Debug Commands

```bash
# Check ECS service status
aws ecs describe-services --cluster prod-ecommerce-cluster --services prod-ecommerce-backend-service

# View ECS task logs
aws logs get-log-events --log-group-name /aws/ecs/prod-ecommerce --log-stream-name backend/backend/task-id

# Check RDS status
aws rds describe-db-instances --db-instance-identifier prod-ecommerce-db

# Check ElastiCache status
aws elasticache describe-replication-groups --replication-group-id prod-ecommerce-redis
```

## Maintenance

### Regular Tasks
- Security updates
- Performance monitoring
- Backup verification
- Log rotation

### Updates
- Blue-green deployments
- Database migrations
- Feature flag management
- A/B testing

## Cost Optimization

### Resource Optimization
- Right-size instances
- Use Spot instances for non-critical workloads
- Implement auto-scaling

### Storage Optimization
- S3 lifecycle policies
- Database cleanup
- Log retention policies

### Monitoring Costs
- AWS Cost Explorer
- Budget alerts
- Resource tagging
