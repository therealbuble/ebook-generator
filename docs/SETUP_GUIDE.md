# 🚀 Setup Guide - eBook Generator

Complete guide to setting up and running the AI-powered eBook Generator system.

---

## 📋 Prerequisites

Before you begin, ensure you have:

- **Python 3.11+** installed
- **Git** for version control
- **Google Gemini API Key** ([Get one here](https://makersuite.google.com/app/apikey))
- **Supabase Account** ([Sign up here](https://supabase.com))
- **Docker** (optional, for containerized deployment)

---

## 🔧 Installation

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd ebook-generator
```

### Step 2: Create Virtual Environment

**Windows:**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

**macOS/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install all required packages including:
- FastAPI & Uvicorn (API framework)
- LangChain & Google Generative AI (LLM orchestration)
- ChromaDB (vector database)
- Supabase (cloud storage)
- ReportLab (PDF generation)

---

## ⚙️ Configuration

### Step 1: Environment Variables

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
TEMPERATURE=0.7
MAX_TOKENS=8000

# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key_here
SUPABASE_BUCKET=ebooks

# Vector Store
CHROMA_PERSIST_DIR=./data/chroma
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Generation Settings
CHAPTERS_MIN=10
CHAPTERS_MAX=12
PAGES_PER_CHAPTER=6
WORDS_PER_PAGE=300

# Retry Configuration
MAX_RETRIES=3
RETRY_DELAY=2
```

### Step 2: Get Your API Keys

#### **Gemini API Key:**
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key to your `.env` file

#### **Supabase Credentials:**
1. Go to [Supabase Dashboard](https://app.supabase.com)
2. Create a new project or select existing one
3. Go to **Settings** → **API**
4. Copy:
   - **Project URL** → `SUPABASE_URL`
   - **anon/public key** → `SUPABASE_KEY`

### Step 3: Setup Supabase Database

1. Open your Supabase project dashboard
2. Navigate to **SQL Editor**
3. Copy the contents of `database_schema.sql`
4. Paste and run the SQL script

This creates:
- `outlines` table (stores book outlines)
- `chapters` table (stores individual chapters)
- `ebooks` table (stores complete ebooks)
- Storage bucket for PDFs
- Row Level Security policies

### Step 4: Create Output Directories

```bash
# Windows
New-Item -ItemType Directory -Force -Path "output\pdfs"
New-Item -ItemType Directory -Force -Path "data\chroma"

# macOS/Linux
mkdir -p output/pdfs
mkdir -p data/chroma
```

---

## 🏃 Running the Application

### Development Mode

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API Docs (Swagger):** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **API Base:** http://localhost:8000/api/v1

### Production Mode

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Docker

```bash
# Build the image
docker-compose build

# Run the container
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the container
docker-compose down
```

---

## ✅ Verify Installation

### Test 1: Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "eBook Generator"
}
```

### Test 2: Generate Outline Only

```bash
curl -X POST "http://localhost:8000/api/v1/outline" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Book",
    "description": "A test book",
    "target_audience": "developers",
    "preferred_tone": "professional"
  }'
```

This should return a structured outline with 10-12 chapters.

### Test 3: Full eBook Generation

Use the Swagger UI at http://localhost:8000/docs:

1. Navigate to **POST /api/v1/generate**
2. Click "Try it out"
3. Enter your request body:
   ```json
   {
     "title": "Introduction to Python",
     "description": "A beginner's guide to Python programming",
     "target_audience": "beginners",
     "preferred_tone": "conversational",
     "user_id": "test_user_001"
   }
   ```
4. Click "Execute"
5. Copy the `job_id` from the response
6. Use **GET /api/v1/status/{job_id}** to monitor progress

---

## 🐛 Troubleshooting

### Issue: "Module not found" errors

**Solution:**
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Issue: Gemini API errors

**Possible causes:**
- Invalid API key
- API quota exceeded
- Network connectivity issues

**Solution:**
```bash
# Test your API key
python -c "from app.config import get_settings; print(get_settings().GEMINI_API_KEY[:10])"
```

### Issue: Supabase connection failed

**Solution:**
1. Verify credentials in `.env`
2. Check if database schema is created
3. Ensure RLS policies are enabled
4. Test connection:
   ```bash
   python -c "from app.storage.supabase_client import SupabaseClient; client = SupabaseClient(); print('Connected!')"
   ```

### Issue: Vector store errors

**Solution:**
```bash
# Delete and recreate vector store
Remove-Item -Recurse -Force data\chroma  # Windows
rm -rf data/chroma  # macOS/Linux

# Restart the application
```

### Issue: PDF generation fails

**Solution:**
1. Ensure `output/pdfs` directory exists
2. Check write permissions
3. Verify ReportLab is installed:
   ```bash
   python -c "import reportlab; print(reportlab.Version)"
   ```

### Issue: Port 8000 already in use

**Solution:**
```bash
# Use a different port
uvicorn app.main:app --reload --port 8080

# Or kill the process using port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <process_id> /F

# macOS/Linux:
lsof -ti:8000 | xargs kill -9
```

---

## 🔒 Security Considerations

### Production Deployment

1. **Change default settings:**
   - Use strong, unique API keys
   - Enable HTTPS/TLS
   - Configure CORS properly

2. **Environment variables:**
   - Never commit `.env` to version control
   - Use secrets management (e.g., AWS Secrets Manager, Azure Key Vault)

3. **Database security:**
   - Enable Row Level Security (RLS)
   - Use service role key only on backend
   - Implement proper authentication

4. **API rate limiting:**
   - Add rate limiting middleware
   - Monitor API usage
   - Set up alerts for unusual activity

---

## 📊 Performance Optimization

### For Faster Generation

1. **Use faster Gemini model:**
   ```env
   GEMINI_MODEL=gemini-1.5-flash  # Faster than gemini-1.5-pro
   ```

2. **Reduce token limits:**
   ```env
   MAX_TOKENS=4000  # Lower = faster
   ```

3. **Enable caching:**
   - Implement Redis for job status
   - Cache frequently used prompts

### For Better Quality

1. **Use advanced model:**
   ```env
   GEMINI_MODEL=gemini-1.5-pro
   TEMPERATURE=0.7
   ```

2. **Increase retries:**
   ```env
   MAX_RETRIES=5
   ```

---

## 🎯 Next Steps

- ✅ Read the [API Reference](API_REFERENCE.md)
- ✅ Understand the [Architecture](ARCHITECTURE.md)
- ✅ Explore [Usage Examples](USAGE_EXAMPLES.md)
- ✅ Check [Troubleshooting Guide](TROUBLESHOOTING.md)

---

## 💡 Tips

- **Start small:** Test with outline generation first
- **Monitor costs:** Track Gemini API usage
- **Backup data:** Regularly backup Supabase database
- **Version control:** Use Git for code changes
- **Logging:** Check logs for debugging

---

**Need help?** Open an issue on GitHub or contact support.
