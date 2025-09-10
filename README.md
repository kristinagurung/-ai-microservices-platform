# AI Microservices with Flowise + LangChain

A comprehensive AI microservices platform built with FastAPI, LangChain, and React, providing text summarization, document Q&A, and dynamic learning path generation capabilities.

## 🚀 Features

### Core AI Services
- **Text Summarization**: Abstractive and extractive summarization using LLMs
- **Document Q&A**: RAG-based question answering over uploaded documents
- **Learning Path Generation**: Dynamic, personalized learning paths based on user preferences

### Technical Features
- **Multiple LLM Support**: OpenRouter, Ollama, and local models
- **Vector Database**: ChromaDB for document embeddings and similarity search
- **REST API**: Comprehensive RESTful API with FastAPI
- **Web Interface**: Modern React frontend with Material-UI
- **File Support**: PDF, DOCX, TXT, Excel document processing
- **Real-time Processing**: Asynchronous processing with progress tracking

## 📁 Project Structure

```
textsummarization/
├── backend/                  # Python FastAPI backend
│   ├── config/              # Configuration management
│   ├── models/              # Pydantic models and schemas
│   ├── services/            # Core AI services
│   ├── utils/               # Utility functions and LLM management
│   └── main.py              # FastAPI application entry point
├── frontend/                # React frontend application
│   ├── src/
│   │   ├── components/      # React components
│   │   └── services/        # API integration
│   ├── package.json         # Frontend dependencies
│   └── vite.config.js       # Vite configuration
├── tests/                   # Test suite
├── postman/                 # Postman collection and environment
├── data/                    # Vector database storage
├── uploads/                 # Temporary file storage
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## 🛠 Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd textsummarization
```

2. **Create Python virtual environment**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

5. **Set up environment variables** (.env file):
```env
# OpenRouter Configuration (recommended)
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=meta-llama/llama-3.1-8b-instruct:free

# Ollama Configuration (alternative)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# Vector Database
VECTOR_DB_PATH=./data/vectordb
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

### Frontend Setup

1. **Navigate to frontend directory**
```bash
cd frontend
```

2. **Install dependencies**
```bash
npm install
```

## 🚀 Running the Application

### Start Backend Server
```bash
# From project root
cd backend
python main.py
```
Backend will run on `http://localhost:8000`

### Start Frontend Development Server
```bash
# From project root
cd frontend
npm run dev
```
Frontend will run on `http://localhost:3000`

### Access the Application
- **Web Interface**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

## 📖 API Documentation

### Base URL
```
http://localhost:8000
```

### Authentication
Currently, no authentication is required. In production, implement proper authentication mechanisms.

### Endpoints Overview

#### Health & Info
- `GET /health` - Health check
- `GET /api/v1/info` - API information

#### Text Summarization
- `POST /api/v1/summarize` - Summarize text
- `POST /api/v1/summarize/batch` - Batch summarization

#### Document Q&A
- `POST /api/v1/documents/upload` - Upload document (base64)
- `POST /api/v1/documents/upload-file` - Upload file directly
- `GET /api/v1/documents` - List all documents
- `GET /api/v1/documents/{id}` - Get document info
- `DELETE /api/v1/documents/{id}` - Delete document
- `POST /api/v1/documents/qa` - Ask question about documents
- `POST /api/v1/documents/{id}/summary` - Generate document summary

#### Learning Path
- `POST /api/v1/learning-path` - Generate learning path
- `POST /api/v1/learning-path/recommendations` - Get recommendations
- `POST /api/v1/learning-path/assessment` - Assess progress

### Detailed API Usage

#### Text Summarization
```bash
curl -X POST "http://localhost:8000/api/v1/summarize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your long text here...",
    "max_length": 150,
    "min_length": 50,
    "summary_type": "abstractive"
  }'
```

#### Document Upload & Q&A
```bash
# Upload document
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Content-Type: application/json" \
  -d '{
    "file_content": "base64_encoded_content",
    "file_type": "pdf",
    "filename": "document.pdf"
  }'

# Ask question
curl -X POST "http://localhost:8000/api/v1/documents/qa" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the main topic of the document?",
    "max_results": 5
  }'
```

#### Learning Path Generation
```bash
curl -X POST "http://localhost:8000/api/v1/learning-path" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Machine Learning",
    "skill_level": "beginner",
    "time_commitment": 10,
    "learning_style": "mixed",
    "goals": ["Build ML models", "Understand algorithms"]
  }'
```

## 🧪 Testing

### Run Backend Tests
```bash
# From project root
pytest tests/ -v
```

### Postman Collection
Import the Postman collection from `postman/ai-microservices-api.postman_collection.json`:

1. Open Postman
2. Import → File → Select the collection file
3. Import the environment from `postman/ai-microservices.postman_environment.json`
4. Set the environment and test all endpoints

### Test Coverage
- Health checks and API info
- Text summarization (abstractive/extractive)
- Document upload and processing
- Q&A functionality
- Learning path generation

## 🔧 Configuration

### LLM Providers

#### OpenRouter (Recommended)
1. Sign up at [OpenRouter](https://openrouter.ai/)
2. Get your API key
3. Set `OPENROUTER_API_KEY` in .env
4. Choose your model (default: `meta-llama/llama-3.1-8b-instruct:free`)

#### Ollama (Local)
1. Install [Ollama](https://ollama.ai/)
2. Pull a model: `ollama pull llama2`
3. Set `OLLAMA_BASE_URL` and `OLLAMA_MODEL` in .env

### Vector Database
- ChromaDB is used for document embeddings
- Automatically initialized on first run
- Persistent storage in `./data/vectordb`

### File Processing
Supported formats:
- **PDF**: Text extraction using PyPDF2
- **DOCX**: Microsoft Word documents
- **TXT**: Plain text files
- **Excel**: .xlsx and .xls files

## 🔒 Security Considerations

For production deployment:

1. **Authentication**: Implement JWT or OAuth2
2. **API Rate Limiting**: Add rate limiting middleware
3. **Input Validation**: Enhanced input sanitization
4. **File Upload Security**: Virus scanning, size limits
5. **CORS**: Configure specific origins
6. **Environment Variables**: Use secure secret management
7. **HTTPS**: Enable SSL/TLS encryption

## 🚀 Deployment

### Docker Deployment
```dockerfile
# Dockerfile example
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ ./backend/
EXPOSE 8000

CMD ["python", "backend/main.py"]
```

### Cloud Deployment Options
- **Backend**: Deploy to Heroku, AWS ECS, Google Cloud Run
- **Frontend**: Deploy to Vercel, Netlify, or AWS S3 + CloudFront
- **Database**: Use managed vector databases like Pinecone for production

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Add tests for new functionality
5. Run tests: `pytest tests/`
6. Commit changes: `git commit -am 'Add feature'`
7. Push to branch: `git push origin feature-name`
8. Submit a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🔗 Links

- **GitHub Repository**: [Your Repository URL]
- **API Documentation**: http://localhost:8000/docs
- **Demo Video**: [Your Demo URL]
- **Live Demo**: [Your Deployment URL]

## 📞 Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Email: your-email@example.com
- Discord: [Your Discord Server]

## 🙏 Acknowledgments

- [LangChain](https://python.langchain.com/) for the AI framework
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [OpenRouter](https://openrouter.ai/) for LLM access
- [Material-UI](https://mui.com/) for the frontend components
- [ChromaDB](https://www.trychroma.com/) for vector storage

---

**Built with ❤️ for the AI Microservices Assignment**