# 🏗️ Architecture Overview - eBook Generator

Technical architecture and system design documentation.

---

## System Architecture

```mermaid
graph TB
    Client[Client/User] --> API[FastAPI Server]
    API --> Routes[API Routes]
    Routes --> Service[eBook Service]
    
    Service --> OutlineChain[Outline Chain]
    Service --> ChapterChain[Chapter Chain]
    Service --> PolishChain[Polish Chain]
    Service --> PDFGen[PDF Generator]
    
    OutlineChain --> Gemini[Google Gemini API]
    ChapterChain --> Gemini
    PolishChain --> Gemini
    
    ChapterChain --> VectorStore[Chroma Vector DB]
    PolishChain --> VectorStore
    
    Service --> Supabase[Supabase Storage]
    PDFGen --> FileSystem[Local File System]
    
    style API fill:#4CAF50
    style Gemini fill:#FF9800
    style VectorStore fill:#2196F3
    style Supabase fill:#9C27B0
```

---

## Component Overview

### 1. **API Layer** (`app/api/`)
- **FastAPI Application**: RESTful API server
- **Routes**: Endpoint definitions and request handling
- **Dependencies**: Shared dependencies and middleware

### 2. **Service Layer** (`app/services/`)
- **eBook Service**: Main orchestration logic
- **Vector Store Service**: RAG and context management
- **PDF Generator**: PDF creation and formatting
- **LLM Service**: Language model interactions

### 3. **Chain Layer** (`app/chains/`)
- **Outline Chain**: Book structure generation
- **Chapter Chain**: Content generation with context
- **Polish Chain**: Content refinement and quality checks

### 4. **Storage Layer** (`app/storage/`)
- **Supabase Client**: Database and file storage
- **File Storage**: Local file management

### 5. **Utilities** (`app/utils/`)
- **Retry Logic**: Exponential backoff for API calls
- **Validation**: Input validation helpers
- **Memory**: Context window management

---

## Data Flow

### Complete eBook Generation Pipeline

```mermaid
sequenceDiagram
    participant User
    participant API
    participant Service
    participant OutlineChain
    participant ChapterChain
    participant PolishChain
    participant PDFGen
    participant Supabase
    participant Gemini

    User->>API: POST /api/v1/generate
    API->>Service: generate_ebook(request, job_id)
    API-->>User: {job_id, status: "pending"}
    
    Service->>OutlineChain: generate_outline()
    OutlineChain->>Gemini: Generate structure
    Gemini-->>OutlineChain: Outline JSON
    OutlineChain-->>Service: Validated outline
    Service->>Supabase: Save outline
    
    loop For each chapter
        Service->>ChapterChain: generate_chapter()
        ChapterChain->>Gemini: Generate content
        Gemini-->>ChapterChain: Chapter text
        ChapterChain->>VectorStore: Store for context
        ChapterChain-->>Service: Chapter content
        Service->>Supabase: Save chapter
    end
    
    loop For each chapter
        Service->>PolishChain: polish_chapter()
        PolishChain->>Gemini: Refine content
        Gemini-->>PolishChain: Polished text
        PolishChain-->>Service: Final chapter
    end
    
    Service->>PDFGen: generate_pdf()
    PDFGen-->>Service: PDF path
    Service->>Supabase: Upload PDF
    Supabase-->>Service: PDF URL
    Service->>Supabase: Save complete eBook
    
    User->>API: GET /api/v1/status/{job_id}
    API-->>User: {status: "completed", progress: 100}
    
    User->>API: GET /api/v1/download/{job_id}
    API-->>User: PDF file
```

---

## Core Components

### FastAPI Application (`app/main.py`)

**Responsibilities:**
- HTTP server setup
- CORS configuration
- Route registration
- Global exception handling
- Health checks

**Key Features:**
- Auto-generated OpenAPI docs
- Async request handling
- Background task processing

---

### eBook Service (`app/services/ebook_service.py`)

**Main Orchestrator** - Coordinates the entire generation pipeline.

**Methods:**
- `generate_ebook()` - Complete pipeline
- `generate_outline_only()` - Outline preview
- `generate_single_chapter()` - Chapter regeneration
- `_generate_all_chapters()` - Sequential chapter creation
- `_polish_all_chapters()` - Content refinement
- `_update_job_status()` - Progress tracking

**State Management:**
- In-memory job tracking
- Progress updates
- Error handling

---

### LangChain Chains

#### Outline Chain (`app/chains/outline_chain.py`)

**Purpose:** Generate structured book outline

**Process:**
1. Prompt construction with user requirements
2. LLM invocation (Gemini)
3. JSON parsing and cleaning
4. Pydantic validation
5. Auto-fixing common issues
6. Quality validation

**Output:** `OutlineSchema` with 10-12 chapters

---

#### Chapter Chain (`app/chains/chapter_chain.py`)

**Purpose:** Generate chapter content with context awareness

**Process:**
1. Retrieve previous chapter context from vector store
2. Build comprehensive prompt with:
   - Book outline
   - Chapter structure
   - Previous chapter summaries
   - Tone guidelines
3. Generate content (1,500-3,000 words)
4. Store in vector database for future context
5. Validate word count and structure

**Context Window Management:**
- Uses RAG (Retrieval Augmented Generation)
- Maintains narrative consistency
- Tracks terminology and themes

---

#### Polish Chain (`app/chains/polish_chain.py`)

**Purpose:** Refine and improve chapter quality

**Process:**
1. Analyze tone consistency
2. Check coherence with previous chapters
3. Improve clarity and flow
4. Fix grammar and style issues
5. Validate quality metrics

**Quality Checks:**
- Tone consistency score (0-1)
- Grammar validation
- Flow assessment
- Terminology consistency

---

### Vector Store Service (`app/services/vector_store.py`)

**Technology:** ChromaDB with sentence-transformers

**Purpose:**
- Store chapter embeddings
- Retrieve relevant context
- Maintain consistency across chapters

**Features:**
- Persistent storage in `./data/chroma`
- Semantic search
- Context retrieval for RAG

**Embedding Model:** `all-MiniLM-L6-v2`

---

### PDF Generator (`app/services/pdf_generator.py`)

**Technology:** ReportLab

**Features:**
- Professional formatting
- Table of contents
- Headers and footers
- Custom styling
- Page numbering

**Output:** PDF files in `./output/pdfs/`

---

### Supabase Client (`app/storage/supabase_client.py`)

**Purpose:** Database and file storage

**Operations:**
- Save/retrieve outlines
- Save/retrieve chapters
- Save complete eBooks
- Upload PDF files
- Query user history

**Tables:**
- `outlines` - Book structures
- `chapters` - Individual chapters
- `ebooks` - Complete books with metadata

**Storage:**
- `ebooks` bucket for PDF files

---

## Data Models

### Pydantic Schemas (`app/models.py`)

**Key Models:**

```python
# Request/Response
EbookRequest
EbookResponse
JobStatus

# Content Structure
OutlineSchema
Chapter
SubSection
ChapterContent
PolishedChapter
CompleteEbook

# Enums
GenerationStatus
```

**Validation:**
- Type checking
- Field constraints
- Custom validators
- Auto-conversion

---

## Configuration (`app/config.py`)

**Settings Management:**
- Environment variables via `.env`
- Pydantic Settings for validation
- Cached configuration with `@lru_cache`

**Key Settings:**
- API keys (Gemini, Supabase)
- Model parameters (temperature, tokens)
- Generation constraints (chapters, words)
- Retry configuration

---

## Prompts (`app/prompts/`)

**Structured Prompts:**
- `outline_prompts.py` - Outline generation
- `chapter_prompts.py` - Chapter content
- `polish_prompts.py` - Content refinement

**Design:**
- Clear instructions
- JSON schema definitions
- Example outputs
- Tone guidelines

---

## Error Handling

### Retry Logic (`app/utils/retry.py`)

**Strategy:** Exponential backoff with jitter

**Configuration:**
- Max retries: 3
- Initial delay: 2 seconds
- Exponential multiplier: 2

**Handled Errors:**
- API rate limits
- Network timeouts
- Temporary failures

---

### Validation (`app/utils/validation.py`)

**Pydantic Validation:**
- Request validation
- Response validation
- Auto-fixing common issues

**Custom Validators:**
- Chapter count (10-12)
- Word count (1,500-3,000)
- Subsection count (2-6)

---

## Performance Considerations

### Async Processing

**Background Tasks:**
- eBook generation runs asynchronously
- Non-blocking API responses
- Job status tracking

**Concurrency:**
- Async/await for I/O operations
- Parallel processing where possible

---

### Caching

**Current:**
- Configuration caching (`@lru_cache`)
- Vector store persistence

**Future Improvements:**
- Redis for job status
- Prompt template caching
- Response caching for common requests

---

### Scalability

**Current Architecture:**
- Single server deployment
- In-memory job tracking
- Local file storage

**Production Recommendations:**
1. **Distributed Task Queue:** Use Celery + Redis
2. **Database:** PostgreSQL for job tracking
3. **File Storage:** S3 or cloud storage
4. **Load Balancing:** Multiple API instances
5. **Monitoring:** Prometheus + Grafana

---

## Security

### Current Implementation

**Environment Variables:**
- API keys in `.env`
- Not committed to version control

**Supabase:**
- Row Level Security (RLS)
- Authenticated uploads
- Public downloads

**API:**
- CORS configuration
- Input validation
- Error sanitization

---

### Production Recommendations

1. **Authentication:**
   - JWT tokens
   - API key management
   - Rate limiting per user

2. **Secrets Management:**
   - AWS Secrets Manager
   - Azure Key Vault
   - HashiCorp Vault

3. **Network Security:**
   - HTTPS/TLS
   - Firewall rules
   - VPC configuration

4. **Monitoring:**
   - API usage tracking
   - Error logging
   - Security alerts

---

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation

### AI/ML
- **LangChain** - LLM orchestration
- **Google Gemini** - Language model
- **ChromaDB** - Vector database
- **Sentence Transformers** - Embeddings

### Storage
- **Supabase** - PostgreSQL + Storage
- **Local File System** - PDF output

### PDF Generation
- **ReportLab** - PDF creation
- **Pillow** - Image processing

### Utilities
- **Tenacity** - Retry logic
- **Python-dotenv** - Environment management
- **HTTPX** - Async HTTP client

---

## File Structure

```
ebook-generator/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py
│   │   └── routes.py
│   ├── chains/
│   │   ├── __init__.py
│   │   ├── outline_chain.py
│   │   ├── chapter_chain.py
│   │   └── polish_chain.py
│   ├── prompts/
│   │   ├── __init__.py
│   │   ├── outline_prompts.py
│   │   ├── chapter_prompts.py
│   │   └── polish_prompts.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ebook_service.py
│   │   ├── vector_store.py
│   │   ├── pdf_generator.py
│   │   └── llm_service.py
│   ├── storage/
│   │   ├── __init__.py
│   │   ├── supabase_client.py
│   │   └── file_storage.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── retry.py
│   │   ├── validation.py
│   │   └── memory.py
│   ├── __init__.py
│   ├── config.py
│   ├── main.py
│   └── models.py
├── data/
│   └── chroma/          # Vector store persistence
├── output/
│   └── pdfs/            # Generated PDFs
├── tests/
│   └── ...
├── docs/
│   └── ...
├── .env                 # Environment variables
├── .gitignore
├── database_schema.sql
├── docker-compose.yml
├── Dockerfile
├── README.md
└── requirements.txt
```

---

## Future Enhancements

### Planned Features
1. **Streaming Generation** - Real-time chapter updates
2. **Custom Templates** - User-defined book styles
3. **Multi-language Support** - Generate in different languages
4. **Image Generation** - AI-generated illustrations
5. **Collaborative Editing** - Multiple users, one book

### Technical Improvements
1. **Distributed Processing** - Celery task queue
2. **Caching Layer** - Redis for performance
3. **Monitoring** - Comprehensive logging and metrics
4. **Testing** - Increased test coverage
5. **CI/CD** - Automated deployment pipeline

---

**For implementation details, see the source code and inline documentation.**
