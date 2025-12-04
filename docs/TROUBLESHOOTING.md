# 🔧 Troubleshooting Guide - eBook Generator

Common issues and solutions for the eBook Generator system.

---

## Table of Contents

1. [Installation Issues](#installation-issues)
2. [Configuration Problems](#configuration-problems)
3. [API Errors](#api-errors)
4. [Generation Failures](#generation-failures)
5. [Database Issues](#database-issues)
6. [Performance Problems](#performance-problems)
7. [PDF Generation Issues](#pdf-generation-issues)

---

## Installation Issues

### Issue: `pip install` fails with dependency conflicts

**Symptoms:**
```
ERROR: Cannot install package X because it conflicts with package Y
```

**Solutions:**

**Option 1:** Use a fresh virtual environment
```bash
# Remove old environment
Remove-Item -Recurse -Force venv  # Windows
rm -rf venv  # macOS/Linux

# Create new environment
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

**Option 2:** Install with `--no-deps` and resolve manually
```bash
pip install --no-deps -r requirements.txt
pip check  # Identify missing dependencies
```

---

### Issue: Python version incompatibility

**Symptoms:**
```
ERROR: This package requires Python >=3.11
```

**Solution:**
```bash
# Check Python version
python --version

# If < 3.11, install Python 3.11+
# Windows: Download from python.org
# macOS: brew install python@3.11
# Linux: sudo apt install python3.11
```

---

### Issue: ChromaDB installation fails on Windows

**Symptoms:**
```
ERROR: Failed building wheel for chromadb
```

**Solution:**
```bash
# Install Visual C++ Build Tools
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Or use pre-built wheels
pip install --upgrade pip wheel
pip install chromadb --no-build-isolation
```

---

## Configuration Problems

### Issue: "GEMINI_API_KEY not found"

**Symptoms:**
```
ValidationError: GEMINI_API_KEY field required
```

**Solutions:**

1. **Check `.env` file exists:**
   ```bash
   # Windows
   Test-Path .env
   
   # macOS/Linux
   ls -la .env
   ```

2. **Verify `.env` content:**
   ```bash
   # Should contain:
   GEMINI_API_KEY=your_actual_key_here
   ```

3. **Check for typos:**
   - Must be `GEMINI_API_KEY` (not `GEMINI_KEY` or `API_KEY`)
   - No spaces around `=`
   - No quotes needed

4. **Reload environment:**
   ```bash
   # Restart the server
   # Ctrl+C to stop
   uvicorn app.main:app --reload
   ```

---

### Issue: Invalid Gemini API Key

**Symptoms:**
```
google.api_core.exceptions.PermissionDenied: 403 API key not valid
```

**Solutions:**

1. **Verify API key:**
   ```bash
   python -c "from app.config import get_settings; print(get_settings().GEMINI_API_KEY[:10])"
   ```

2. **Generate new key:**
   - Visit https://makersuite.google.com/app/apikey
   - Create new API key
   - Update `.env` file

3. **Check API quota:**
   - Visit Google Cloud Console
   - Check if quota is exceeded
   - Enable billing if needed

---

### Issue: Supabase connection failed

**Symptoms:**
```
httpx.ConnectError: Connection refused
```

**Solutions:**

1. **Verify credentials:**
   ```bash
   # Check .env file
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_KEY=your_anon_key
   ```

2. **Test connection:**
   ```python
   from app.storage.supabase_client import SupabaseClient
   client = SupabaseClient()
   print("Connected successfully!")
   ```

3. **Check network:**
   ```bash
   # Test URL accessibility
   curl https://your-project.supabase.co
   ```

4. **Verify database schema:**
   - Run `database_schema.sql` in Supabase SQL editor
   - Check if tables exist

---

### Issue: Wrong Gemini model name

**Symptoms:**
```
google.api_core.exceptions.NotFound: 404 Model not found
```

**Solution:**

Update `app/config.py`:
```python
GEMINI_MODEL: str = "gemini-1.5-flash"  # or "gemini-1.5-pro"
```

**Valid models:**
- `gemini-1.5-flash` (faster, cheaper)
- `gemini-1.5-pro` (better quality)
- `gemini-2.0-flash-exp` (experimental)

---

## API Errors

### Issue: Port 8000 already in use

**Symptoms:**
```
ERROR: [Errno 48] Address already in use
```

**Solutions:**

**Option 1:** Use different port
```bash
uvicorn app.main:app --reload --port 8080
```

**Option 2:** Kill process using port 8000

**Windows:**
```powershell
netstat -ano | findstr :8000
taskkill /PID <process_id> /F
```

**macOS/Linux:**
```bash
lsof -ti:8000 | xargs kill -9
```

---

### Issue: CORS errors in browser

**Symptoms:**
```
Access to fetch at 'http://localhost:8000' from origin 'http://localhost:3000' has been blocked by CORS policy
```

**Solution:**

Update `app/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Add your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

### Issue: 422 Validation Error

**Symptoms:**
```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "ensure this value has at least 5 characters"
    }
  ]
}
```

**Solution:**

Check request body meets requirements:
- `title`: 5-200 characters
- `description`: max 1000 characters
- All required fields present

**Valid request:**
```json
{
  "title": "My Book Title",
  "description": "A description",
  "target_audience": "readers",
  "preferred_tone": "professional"
}
```

---

## Generation Failures

### Issue: "word_count validation error"

**Symptoms:**
```
ValidationError: word_count Input should be less than or equal to 3000
```

**Cause:** Gemini generated a chapter exceeding word limit

**Solution:**

Already fixed in latest version. If still occurring:

1. **Update `app/models.py`:**
   ```python
   word_count: int = Field(..., ge=1500, le=3000)  # Increased from 2500
   ```

2. **Adjust prompt to request shorter chapters** in `app/prompts/chapter_prompts.py`

---

### Issue: Generation stuck at "generating_outline"

**Symptoms:**
- Progress stays at 5%
- Status remains "generating_outline" for >5 minutes

**Solutions:**

1. **Check server logs:**
   ```bash
   # Look for errors in terminal running uvicorn
   ```

2. **Verify Gemini API is responding:**
   ```python
   from langchain_google_genai import ChatGoogleGenerativeAI
   from app.config import get_settings
   
   settings = get_settings()
   llm = ChatGoogleGenerativeAI(
       model=settings.GEMINI_MODEL,
       google_api_key=settings.GEMINI_API_KEY
   )
   
   response = llm.invoke("Hello")
   print(response)
   ```

3. **Check API quota:**
   - Visit Google Cloud Console
   - Check Gemini API usage
   - Verify quota limits

4. **Restart generation:**
   - Cancel current job
   - Start new generation

---

### Issue: "JSON parsing error"

**Symptoms:**
```
ValueError: Invalid JSON response: Expecting value: line 1 column 1
```

**Cause:** Gemini returned non-JSON response

**Solutions:**

1. **Check prompt formatting** in `app/prompts/`
2. **Increase temperature** for more creative responses
3. **Retry** - transient issue
4. **Check model** - ensure using correct model name

---

### Issue: Generation fails with "Rate limit exceeded"

**Symptoms:**
```
google.api_core.exceptions.ResourceExhausted: 429 Quota exceeded
```

**Solutions:**

1. **Wait and retry:**
   - Free tier has rate limits
   - Wait 1 minute and try again

2. **Enable billing:**
   - Visit Google Cloud Console
   - Enable billing for higher quotas

3. **Reduce concurrent requests:**
   - Generate one eBook at a time
   - Add delays between requests

---

## Database Issues

### Issue: "Table does not exist"

**Symptoms:**
```
PostgrestAPIError: relation "ebooks" does not exist
```

**Solution:**

Run database schema:
1. Open Supabase dashboard
2. Go to SQL Editor
3. Copy contents of `database_schema.sql`
4. Execute the script

---

### Issue: Row Level Security blocking inserts

**Symptoms:**
```
PostgrestAPIError: new row violates row-level security policy
```

**Solutions:**

1. **Disable RLS for testing:**
   ```sql
   ALTER TABLE ebooks DISABLE ROW LEVEL SECURITY;
   ALTER TABLE chapters DISABLE ROW LEVEL SECURITY;
   ALTER TABLE outlines DISABLE ROW LEVEL SECURITY;
   ```

2. **Fix RLS policies:**
   ```sql
   -- Allow service role to bypass RLS
   CREATE POLICY "Service role can do anything"
   ON ebooks
   FOR ALL
   TO service_role
   USING (true)
   WITH CHECK (true);
   ```

3. **Use service role key:**
   - Update `.env` with service role key instead of anon key
   - **Warning:** Only for backend, never expose to frontend

---

### Issue: Storage bucket not found

**Symptoms:**
```
StorageException: Bucket 'ebooks' not found
```

**Solution:**

Create bucket in Supabase:
1. Go to Storage in Supabase dashboard
2. Click "New bucket"
3. Name: `ebooks`
4. Public: Yes
5. Click "Create bucket"

Or run SQL:
```sql
INSERT INTO storage.buckets (id, name, public)
VALUES ('ebooks', 'ebooks', true);
```

---

## Performance Problems

### Issue: Generation takes too long (>60 minutes)

**Causes:**
- Slow network connection
- API rate limiting
- Large word count requirements

**Solutions:**

1. **Use faster model:**
   ```python
   GEMINI_MODEL = "gemini-1.5-flash"  # Instead of gemini-1.5-pro
   ```

2. **Reduce token limit:**
   ```python
   MAX_TOKENS = 4000  # Instead of 8000
   ```

3. **Check network:**
   ```bash
   ping google.com
   ```

4. **Monitor API latency:**
   - Check Google Cloud Console
   - Look for API response times

---

### Issue: High memory usage

**Symptoms:**
- Server becomes slow
- Out of memory errors

**Solutions:**

1. **Clear vector store:**
   ```bash
   Remove-Item -Recurse -Force data\chroma  # Windows
   rm -rf data/chroma  # macOS/Linux
   ```

2. **Restart server regularly:**
   ```bash
   # After each generation or every few hours
   ```

3. **Limit concurrent jobs:**
   - Process one eBook at a time
   - Implement job queue

---

### Issue: Vector store errors

**Symptoms:**
```
chromadb.errors.ChromaError: Collection already exists
```

**Solution:**

Delete and recreate vector store:
```bash
# Windows
Remove-Item -Recurse -Force data\chroma
New-Item -ItemType Directory -Path data\chroma

# macOS/Linux
rm -rf data/chroma
mkdir -p data/chroma

# Restart server
```

---

## PDF Generation Issues

### Issue: PDF file not found

**Symptoms:**
```
HTTPException: PDF file not found
```

**Solutions:**

1. **Check output directory exists:**
   ```bash
   # Windows
   New-Item -ItemType Directory -Force -Path output\pdfs
   
   # macOS/Linux
   mkdir -p output/pdfs
   ```

2. **Check write permissions:**
   ```bash
   # Windows
   icacls output\pdfs
   
   # macOS/Linux
   ls -la output/
   ```

3. **Check disk space:**
   ```bash
   # Windows
   Get-PSDrive C
   
   # macOS/Linux
   df -h
   ```

---

### Issue: PDF generation fails with encoding error

**Symptoms:**
```
UnicodeEncodeError: 'latin-1' codec can't encode character
```

**Solution:**

Update `app/services/pdf_generator.py` to use UTF-8:
```python
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Register Unicode font
pdfmetrics.registerFont(TTFont('Unicode', 'path/to/unicode-font.ttf'))
```

---

### Issue: PDF formatting looks wrong

**Symptoms:**
- Text overlapping
- Missing content
- Poor layout

**Solutions:**

1. **Check ReportLab version:**
   ```bash
   python -c "import reportlab; print(reportlab.Version)"
   ```

2. **Update ReportLab:**
   ```bash
   pip install --upgrade reportlab
   ```

3. **Adjust PDF settings** in `app/config.py`:
   ```python
   PAGE_WIDTH = 612  # Letter size
   PAGE_HEIGHT = 792
   MARGIN = 72
   ```

---

## Debugging Tips

### Enable Debug Logging

Update `app/main.py`:
```python
logging.basicConfig(
    level=logging.DEBUG,  # Changed from INFO
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

---

### Check Server Logs

**Terminal output:**
- Watch the terminal where uvicorn is running
- Look for ERROR or WARNING messages

**Save logs to file:**
```bash
uvicorn app.main:app --reload 2>&1 | tee server.log
```

---

### Test Individual Components

**Test Gemini API:**
```python
from app.chains.outline_chain import OutlineChain

chain = OutlineChain()
outline = await chain.generate_outline(
    title="Test",
    description="Test book"
)
print(outline)
```

**Test Supabase:**
```python
from app.storage.supabase_client import SupabaseClient

client = SupabaseClient()
# Try operations
```

**Test Vector Store:**
```python
from app.services.vector_store import VectorStoreService

vs = VectorStoreService()
vs.add_chapter_content("test", "Test content")
```

---

## Getting Help

If you're still experiencing issues:

1. **Check logs** for detailed error messages
2. **Search GitHub issues** for similar problems
3. **Create new issue** with:
   - Error message
   - Steps to reproduce
   - Environment details (OS, Python version)
   - Relevant logs

4. **Contact support** with job_id and error details

---

## Common Error Messages Reference

| Error | Cause | Solution |
|-------|-------|----------|
| `GEMINI_API_KEY field required` | Missing API key | Add to `.env` file |
| `404 Model not found` | Wrong model name | Use `gemini-1.5-flash` |
| `429 Quota exceeded` | Rate limit hit | Wait or enable billing |
| `relation does not exist` | Missing database table | Run `database_schema.sql` |
| `Address already in use` | Port 8000 occupied | Use different port or kill process |
| `word_count validation error` | Chapter too long | Update model validation |
| `PDF file not found` | Output directory missing | Create `output/pdfs` |
| `Connection refused` | Supabase unreachable | Check URL and network |

---

**For more help, see [SETUP_GUIDE.md](SETUP_GUIDE.md) or [API_REFERENCE.md](API_REFERENCE.md)**
