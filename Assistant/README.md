# 🔑 AI Secretary - Intelligent Personal Assistant

A comprehensive AI-powered personal assistant that organizes your daily schedule, manages messages from multiple sources, and provides intelligent task prioritization using advanced machine learning.

## ✨ Features

### 🤖 AI Secretary Functions
- **Smart Schedule Management**: Time-blocking, replanning, and optimization
- **Multi-Source Message Ingestion**: Gmail, Outlook, LinkedIn, Slack, SMS
- **Intelligent Summarization**: AI-powered summaries with citations
- **Urgency Scoring**: 1-10 scale with active learning feedback loop
- **Draft Replies**: AI-generated response suggestions
- **Meeting Proposals**: Automatic meeting scheduling and invites
- **Dashboard**: Unified inbox, schedule, and action center

### 🧠 LLM + Neural Networks
- **Modular Neural Networks**: Custom lightweight models for specific tasks
- **Summarization Model**: BART-based with citation extraction
- **Urgency Classifier**: DistilBERT-based with continuous learning
- **Schedule Optimizer**: Neural heuristics with constraint solving
- **Model Registry**: Versioning, explainability, and evaluation
- **Active Learning**: Continuous improvement with user feedback

### 🔄 ML Pipeline
- **Data Ingestion**: Secure collection from connected sources
- **Preprocessing**: Text cleaning, tokenization, embedding
- **Training**: Modular PyTorch/TensorFlow training scripts
- **Evaluation**: Automated benchmarks and human-in-the-loop
- **Deployment**: Dockerized microservices with versioned endpoints
- **Monitoring**: Drift detection and performance tracking

### 🛡️ Security (20 Layers)
1. **Security Headers**: X-Content-Type-Options, X-Frame-Options, CSP
2. **Rate Limiting**: Request throttling and abuse prevention
3. **Audit Logging**: Comprehensive activity tracking
4. **Error Handling**: Information disclosure prevention
5. **Input Validation**: XSS and injection attack prevention
6. **CSRF Protection**: Cross-site request forgery prevention
7. **Session Security**: Secure cookie management
8. **Content Type Validation**: File upload security
9. **Request Size Limiting**: DoS attack prevention
10. **IP Whitelisting**: Access control by IP
11. **Anomaly Detection**: Suspicious activity monitoring
12. **Response Encryption**: Sensitive data protection
13. **Data Loss Prevention**: PII detection and masking
14. **Compliance**: GDPR and privacy regulation adherence
15. **Incident Response**: Automated security event handling
16. **Supply Chain Security**: Component verification
17. **MFA/WebAuthn**: Multi-factor authentication
18. **OAuth Scopes**: Granular permission management
19. **RBAC/ABAC**: Role and attribute-based access control
20. **Encryption**: At-rest and in-transit data protection

### 🎨 Frontend
- **Next.js + TypeScript**: Modern React framework
- **TailwindCSS**: Utility-first styling
- **Responsive Design**: Mobile and desktop optimized
- **Dark/Light Themes**: User preference support
- **Real-time Updates**: WebSocket/SSE integration
- **Accessibility**: WCAG compliant interface

### ⚙️ Backend
- **FastAPI**: High-performance Python API
- **PostgreSQL + pgvector**: Vector database for embeddings
- **Redis**: Caching and session storage
- **MinIO/S3**: Object storage for files and models
- **Celery**: Background task processing
- **Docker**: Containerized microservices

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Git
- 8GB+ RAM recommended
- 10GB+ free disk space

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-secretary
   ```

2. **Run the startup script**
   ```bash
   # On Linux/Mac
   ./start.sh
   
   # On Windows
   start.sh
   ```

3. **Access the application**
   - Frontend: http://localhost:3010
   - API: http://localhost:8000
   - ML Service: http://localhost:8001
   - API Docs: http://localhost:8000/docs

### Manual Setup

1. **Start infrastructure services**
   ```bash
   docker-compose up -d postgres redis minio
   ```

2. **Start application services**
   ```bash
   docker-compose up -d api ml-service worker frontend nginx
   ```

3. **Verify services**
   ```bash
   docker-compose ps
   ```

## 📁 Project Structure

```
ai-secretary/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Core functionality
│   │   ├── models/         # Database models
│   │   └── connectors/     # External service connectors
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # Next.js frontend
│   ├── components/         # React components
│   ├── pages/             # Next.js pages
│   ├── styles/            # CSS and styling
│   ├── package.json
│   └── Dockerfile
├── ml-pipeline/           # ML service
│   ├── app/
│   │   ├── models/        # Neural network models
│   │   ├── training/      # Training scripts
│   │   └── evaluation/    # Model evaluation
│   ├── requirements.txt
│   └── Dockerfile
├── shared/                # Shared utilities
├── docker-compose.yml     # Service orchestration
├── nginx.conf            # Reverse proxy config
└── start.sh              # Startup script
```

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
# Database
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/ai_secretary

# Security
SECRET_KEY=your-secret-key
ENCRYPTION_KEY=your-encryption-key

# External APIs
GMAIL_CLIENT_ID=your-gmail-client-id
GMAIL_CLIENT_SECRET=your-gmail-client-secret
LINKEDIN_CLIENT_ID=your-linkedin-client-id
LINKEDIN_CLIENT_SECRET=your-linkedin-client-secret
SLACK_CLIENT_ID=your-slack-client-id
SLACK_CLIENT_SECRET=your-slack-client-secret
```

#### ML Pipeline (.env)
```env
# ML Configuration
MODEL_REGISTRY_PATH=./models
MLFLOW_TRACKING_URI=http://localhost:5000
WANDB_PROJECT=ai-secretary

# External APIs
OPENAI_API_KEY=your-openai-api-key
HUGGINGFACE_API_KEY=your-huggingface-api-key
```

### External Service Setup

#### Gmail Integration
1. Create a Google Cloud Project
2. Enable Gmail API
3. Create OAuth 2.0 credentials
4. Add credentials to backend/.env

#### LinkedIn Integration
1. Create a LinkedIn App
2. Request messaging permissions
3. Add credentials to backend/.env

#### Slack Integration
1. Create a Slack App
2. Install bot token
3. Add credentials to backend/.env

## 🧠 Machine Learning Models

### Summarization Model
- **Architecture**: BART-large-cnn
- **Purpose**: Text summarization with citations
- **Training**: Custom dataset with citation annotations
- **Evaluation**: ROUGE scores, citation accuracy

### Urgency Classifier
- **Architecture**: DistilBERT + regression head
- **Purpose**: 1-10 urgency scoring
- **Training**: User feedback with active learning
- **Evaluation**: MAE, correlation with user ratings

### Schedule Optimizer
- **Architecture**: Multi-layer perceptron
- **Purpose**: Task prioritization and scheduling
- **Training**: Historical schedule data
- **Evaluation**: Efficiency metrics, conflict detection

## 🔒 Security Features

### Authentication & Authorization
- JWT-based authentication
- Multi-factor authentication (MFA)
- Role-based access control (RBAC)
- OAuth 2.0 integration

### Data Protection
- End-to-end encryption
- PII detection and masking
- Secure credential storage
- Audit logging

### Network Security
- HTTPS enforcement
- CORS configuration
- Rate limiting
- IP whitelisting

## 📊 Monitoring & Observability

### Metrics
- Request/response times
- Error rates
- Model performance metrics
- User engagement metrics

### Logging
- Structured logging with correlation IDs
- Security event logging
- Audit trail maintenance
- Error tracking

### Health Checks
- Service health endpoints
- Database connectivity
- External service status
- Model availability

## 🚀 Deployment

### Local Development
```bash
./start.sh
```

### Production Deployment
1. **Configure production environment**
   ```bash
   cp docker-compose.yml docker-compose.prod.yml
   # Edit production configuration
   ```

2. **Deploy with Docker Swarm**
   ```bash
   docker stack deploy -c docker-compose.prod.yml ai-secretary
   ```

3. **Deploy to Kubernetes**
   ```bash
   kubectl apply -f k8s/
   ```

### Static Export (Frontend)
```bash
cd frontend
npm run build
npm run export
# Deploy to Static.app, Tiiny Host, Neocities, Surge.sh, Netlify Drop
```

## 🧪 Testing

### Unit Tests
```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test

# ML pipeline tests
cd ml-pipeline
pytest
```

### Integration Tests
```bash
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

### Load Testing
```bash
# Using Apache Bench
ab -n 1000 -c 10 http://localhost:8000/api/v1/health
```

## 📈 Performance Optimization

### Backend
- Database query optimization
- Redis caching
- Connection pooling
- Async processing

### Frontend
- Code splitting
- Image optimization
- CDN integration
- Service worker caching

### ML Pipeline
- Model quantization
- Batch processing
- GPU acceleration
- Model serving optimization

## 🔧 Troubleshooting

### Common Issues

#### Services won't start
```bash
# Check Docker status
docker-compose ps

# View logs
docker-compose logs [service-name]

# Restart services
docker-compose restart
```

#### Database connection issues
```bash
# Check PostgreSQL status
docker-compose logs postgres

# Reset database
docker-compose down -v
docker-compose up -d postgres
```

#### ML models not loading
```bash
# Check ML service logs
docker-compose logs ml-service

# Verify model files
ls -la models/
```

### Performance Issues
- Check resource usage: `docker stats`
- Monitor logs for errors
- Verify external API limits
- Check database performance

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

### Development Setup
```bash
# Install development dependencies
pip install -r requirements-dev.txt
npm install --dev

# Run pre-commit hooks
pre-commit install

# Run linting
black .
isort .
flake8 .
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for GPT models
- Hugging Face for transformer models
- FastAPI team for the excellent framework
- Next.js team for the React framework
- All open-source contributors

## 📞 Support

- **Documentation**: [Wiki](wiki-url)
- **Issues**: [GitHub Issues](issues-url)
- **Discussions**: [GitHub Discussions](discussions-url)
- **Email**: support@ai-secretary.com

---

**AI Secretary** - Your intelligent personal assistant for the modern world. 🚀
