# 📖 eBook Generator - AI-Powered Book Creation System

> **Generate professional 70-80 page eBooks automatically using AI**

A production-ready FastAPI application that leverages Google Gemini and LangChain to create structured, high-quality eBooks with PDF output.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green.svg)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1.20-orange.svg)](https://www.langchain.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## ✨ Features

- 🤖 **AI-Powered Generation** - Uses Google Gemini for intelligent content creation
- 📚 **Structured Output** - Generates 10-12 chapters with consistent formatting
- 🎯 **Context-Aware** - RAG with ChromaDB for narrative consistency
- 📄 **Professional PDFs** - Beautiful formatting with ReportLab
- 🔄 **Async Processing** - Background job processing with progress tracking
- 💾 **Cloud Storage** - Supabase integration for data persistence
- 🔁 **Retry Logic** - Automatic retry with exponential backoff
- ✅ **Validation** - Pydantic schema validation throughout

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- [Google Gemini API Key](https://makersuite.google.com/app/apikey)
- [Supabase Account](https://supabase.com)

### Installation

```bash
# Clone repository
git clone <your-repo-url>
cd ebook-generator

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your API keys

# Create output directories
mkdir -p output/pdfs data/chroma

# Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Visit **http://localhost:8000/docs** for interactive API documentation.

---

## 📖 Usage

### Generate an eBook

**Using the API:**

```bash
curl -X POST "http://localhost:8000/api/v1/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Python Programming Mastery",
    "description": "A comprehensive guide to Python",
    "target_audience": "intermediate developers",
    "preferred_tone": "professional",
    "user_id": "user_001"
  }'
```

**Response:**
```json
{
  "job_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "pending",
  "message": "eBook generation started",
  "progress": 0.0
}
```

### Check Progress

```bash
curl "http://localhost:8000/api/v1/status/{job_id}"
```

### Download PDF

```bash
curl "http://localhost:8000/api/v1/download/{job_id}" -o my_ebook.pdf
```

**Or use the Swagger UI at http://localhost:8000/docs**

---

## 🏗️ Architecture

```
Client → FastAPI → eBook Service → LangChain Chains → Gemini API
                         ↓
                  Chroma Vector DB (RAG)
                         ↓
                  Supabase (Storage)
                         ↓
                  PDF Generator
```

### Generation Pipeline

1. **Outline Generation** - Create structured book outline (10-12 chapters)
2. **Chapter Generation** - Sequential content creation with context awareness
3. **Polishing** - Multi-pass refinement for quality and consistency
4. **PDF Creation** - Professional formatting and export

---

## 📚 Documentation

- **[Setup Guide](docs/SETUP_GUIDE.md)** - Complete installation and configuration
- **[API Reference](docs/API_REFERENCE.md)** - All endpoints and schemas
- **[Architecture](docs/ARCHITECTURE.md)** - System design and components
- **[Usage Examples](docs/USAGE_EXAMPLES.md)** - Code examples and patterns
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** - Common issues and solutions

---

## 🎯 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/outline` | POST | Generate outline only (preview) |
| `/api/v1/generate` | POST | Start complete eBook generation |
| `/api/v1/status/{job_id}` | GET | Check job progress |
| `/api/v1/download/{job_id}` | GET | Download generated PDF |
| `/api/v1/history/{user_id}` | GET | Get user's eBook history |
| `/api/v1/ebook/{job_id}` | GET | Get eBook details |
| `/api/v1/regenerate-chapter/{job_id}/{chapter_number}` | POST | Regenerate specific chapter |
| `/health` | GET | Health check |

---

## ⚙️ Configuration

Key settings in `.env`:

```env
# Gemini API
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-1.5-flash
TEMPERATURE=0.7
MAX_TOKENS=8000

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_key
SUPABASE_BUCKET=ebooks

# Generation Settings
CHAPTERS_MIN=10
CHAPTERS_MAX=12
PAGES_PER_CHAPTER=6
WORDS_PER_PAGE=300
```

---

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation

### AI/ML
- **LangChain** - LLM orchestration framework
- **Google Gemini** - Large language model
- **ChromaDB** - Vector database for RAG
- **Sentence Transformers** - Text embeddings

### Storage
- **Supabase** - PostgreSQL database + file storage
- **Local File System** - PDF output

### PDF Generation
- **ReportLab** - Professional PDF creation
- **Pillow** - Image processing

---

## 📊 Performance

- **Outline Generation:** 30-60 seconds
- **Chapter Generation:** 2-3 minutes per chapter
- **Total Time:** 25-40 minutes for complete eBook
- **Output:** 70-80 pages, 1-3 MB PDF

---

## 🔒 Security

- ✅ Environment variables for secrets
- ✅ Supabase Row Level Security
- ✅ Input validation with Pydantic
- ✅ CORS configuration
- ⚠️ **TODO:** API rate limiting
- ⚠️ **TODO:** Authentication/authorization

---

## 🐛 Troubleshooting

### Common Issues

**API Key Errors:**
```bash
# Verify API key is set
python -c "from app.config import get_settings; print(get_settings().GEMINI_API_KEY[:10])"
```

**Port Already in Use:**
```bash
# Use different port
uvicorn app.main:app --reload --port 8080
```

**Vector Store Errors:**
```bash
# Delete and recreate
rm -rf data/chroma
mkdir -p data/chroma
```

**Word Count Validation Error:**
- Already fixed in latest version
- Increased max word count from 2500 to 3000

See [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) for more solutions.

---

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app tests/

# Test specific module
pytest tests/test_chains.py
```

---

## 🚢 Deployment

### Docker

```bash
# Build image
docker-compose build

# Run container
docker-compose up -d

# View logs
docker-compose logs -f
```

### Production Recommendations

1. **Use production ASGI server:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
   ```

2. **Set up reverse proxy** (Nginx, Caddy)
3. **Enable HTTPS/TLS**
4. **Configure proper CORS**
5. **Implement rate limiting**
6. **Set up monitoring** (Prometheus, Grafana)
7. **Use managed database** (Supabase Pro)
8. **Implement caching** (Redis)

---

## 🗺️ Roadmap

### Planned Features

- [ ] Streaming generation with real-time updates
- [ ] Custom book templates and styles
- [ ] Multi-language support
- [ ] AI-generated illustrations
- [ ] Collaborative editing
- [ ] EPUB format support
- [ ] Advanced customization options
- [ ] Webhook notifications

### Technical Improvements

- [ ] Distributed task queue (Celery)
- [ ] Redis caching layer
- [ ] Comprehensive monitoring
- [ ] Increased test coverage
- [ ] CI/CD pipeline
- [ ] Performance optimizations

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LangChain** - For excellent LLM orchestration
- **Google Gemini** - For powerful language model
- **Supabase** - For seamless backend infrastructure
- **ReportLab** - For professional PDF generation
- **FastAPI** - For modern Python web framework

---

## 📞 Support

- **Documentation:** [docs/](docs/)
- **Issues:** [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions:** [GitHub Discussions](https://github.com/your-repo/discussions)

---

## 📈 Project Stats

- **Lines of Code:** ~3,000+
- **API Endpoints:** 8
- **Test Coverage:** TBD
- **Dependencies:** 30+

---

**Built with ❤️ using FastAPI, LangChain, and Google Gemini**

---

## 🎓 Learn More

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [Google Gemini API](https://ai.google.dev/)
- [Supabase Documentation](https://supabase.com/docs)
- [ReportLab User Guide](https://www.reportlab.com/docs/reportlab-userguide.pdf)