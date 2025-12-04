# 💡 Usage Examples - eBook Generator

Practical examples and use cases for the eBook Generator API.

---

## Quick Start Examples

### Example 1: Generate a Simple eBook

```bash
curl -X POST "http://localhost:8000/api/v1/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Introduction to Python",
    "description": "A beginner-friendly guide to Python programming",
    "target_audience": "programming beginners",
    "preferred_tone": "conversational",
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

---

### Example 2: Check Generation Progress

```bash
curl "http://localhost:8000/api/v1/status/a1b2c3d4-e5f6-7890-abcd-ef1234567890"
```

**Response (In Progress):**
```json
{
  "job_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "generating_chapters",
  "progress": 45.5,
  "current_step": "generating_chapters",
  "error": null
}
```

**Response (Completed):**
```json
{
  "job_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "completed",
  "progress": 100.0,
  "current_step": "completed",
  "error": null
}
```

---

### Example 3: Download the PDF

```bash
curl "http://localhost:8000/api/v1/download/a1b2c3d4-e5f6-7890-abcd-ef1234567890" \
  -o my_python_ebook.pdf
```

---

## Use Cases

### Use Case 1: Educational Content

Generate a comprehensive course textbook.

```json
{
  "title": "Web Development Fundamentals",
  "description": "Complete guide covering HTML, CSS, JavaScript, and modern frameworks",
  "target_audience": "aspiring web developers",
  "preferred_tone": "educational",
  "user_id": "instructor_123"
}
```

**Expected Output:**
- 10-12 chapters covering core topics
- ~70-80 pages
- Professional formatting
- Clear explanations

---

### Use Case 2: Business Guide

Create a business strategy handbook.

```json
{
  "title": "Startup Success Strategies",
  "description": "Proven strategies for launching and scaling a successful startup",
  "target_audience": "entrepreneurs and founders",
  "preferred_tone": "professional",
  "user_id": "business_001"
}
```

**Expected Output:**
- Strategic frameworks
- Case studies
- Actionable advice
- Professional tone

---

### Use Case 3: Fitness Guide

Generate a comprehensive fitness manual.

```json
{
  "title": "Complete Fitness Transformation",
  "description": "Science-based approach to achieving your fitness goals",
  "target_audience": "fitness enthusiasts",
  "preferred_tone": "motivational",
  "user_id": "trainer_456"
}
```

**Expected Output:**
- Exercise routines
- Nutrition guidance
- Progress tracking
- Motivational content

---

### Use Case 4: Technical Documentation

Create technical documentation for a product.

```json
{
  "title": "API Integration Guide",
  "description": "Complete guide to integrating our payment API",
  "target_audience": "software developers",
  "preferred_tone": "technical",
  "user_id": "company_tech"
}
```

**Expected Output:**
- Code examples
- API references
- Best practices
- Troubleshooting

---

## Advanced Workflows

### Workflow 1: Preview Before Generation

**Step 1:** Generate outline only
```bash
curl -X POST "http://localhost:8000/api/v1/outline" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Machine Learning Basics",
    "description": "Introduction to ML concepts and algorithms",
    "target_audience": "data science beginners",
    "preferred_tone": "educational"
  }'
```

**Step 2:** Review the outline structure

**Step 3:** If satisfied, generate full eBook
```bash
curl -X POST "http://localhost:8000/api/v1/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Machine Learning Basics",
    "description": "Introduction to ML concepts and algorithms",
    "target_audience": "data science beginners",
    "preferred_tone": "educational",
    "user_id": "ml_student"
  }'
```

---

### Workflow 2: Batch Generation

Generate multiple eBooks programmatically.

```python
import requests
import time

books = [
    {
        "title": "Python for Beginners",
        "description": "Start your Python journey",
        "target_audience": "beginners",
        "preferred_tone": "friendly"
    },
    {
        "title": "Advanced Python Techniques",
        "description": "Master advanced Python",
        "target_audience": "experienced developers",
        "preferred_tone": "technical"
    }
]

job_ids = []

for book in books:
    book["user_id"] = "batch_user"
    response = requests.post(
        "http://localhost:8000/api/v1/generate",
        json=book
    )
    job_ids.append(response.json()["job_id"])
    print(f"Started: {book['title']} - Job ID: {job_ids[-1]}")
    time.sleep(5)  # Rate limiting

# Monitor all jobs
for job_id in job_ids:
    status = requests.get(
        f"http://localhost:8000/api/v1/status/{job_id}"
    ).json()
    print(f"Job {job_id}: {status['progress']}%")
```

---

### Workflow 3: Regenerate Unsatisfactory Chapter

**Step 1:** Generate eBook and review

**Step 2:** If chapter 5 needs improvement:
```bash
curl -X POST "http://localhost:8000/api/v1/regenerate-chapter/a1b2c3d4-e5f6-7890-abcd-ef1234567890/5"
```

**Step 3:** Download updated PDF

---

## Integration Examples

### Python Client

```python
import requests
import time
from typing import Optional

class EbookClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api/v1"
    
    def generate_ebook(
        self,
        title: str,
        description: str = "",
        target_audience: str = "general readers",
        preferred_tone: str = "professional",
        user_id: Optional[str] = None
    ) -> str:
        """Start eBook generation and return job_id"""
        response = requests.post(
            f"{self.api_url}/generate",
            json={
                "title": title,
                "description": description,
                "target_audience": target_audience,
                "preferred_tone": preferred_tone,
                "user_id": user_id
            }
        )
        response.raise_for_status()
        return response.json()["job_id"]
    
    def get_status(self, job_id: str) -> dict:
        """Get job status"""
        response = requests.get(f"{self.api_url}/status/{job_id}")
        response.raise_for_status()
        return response.json()
    
    def wait_for_completion(
        self,
        job_id: str,
        poll_interval: int = 30,
        timeout: int = 3600
    ) -> bool:
        """Wait for job to complete"""
        elapsed = 0
        while elapsed < timeout:
            status = self.get_status(job_id)
            
            if status["status"] == "completed":
                return True
            elif status["status"] == "failed":
                raise Exception(f"Generation failed: {status.get('error')}")
            
            print(f"Progress: {status['progress']:.1f}% - {status['current_step']}")
            time.sleep(poll_interval)
            elapsed += poll_interval
        
        raise TimeoutError("Generation timed out")
    
    def download_pdf(self, job_id: str, output_path: str):
        """Download generated PDF"""
        response = requests.get(
            f"{self.api_url}/download/{job_id}",
            stream=True
        )
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

# Usage
client = EbookClient()

# Generate
job_id = client.generate_ebook(
    title="Python Mastery",
    description="Advanced Python programming",
    target_audience="experienced developers",
    user_id="dev_001"
)

print(f"Job started: {job_id}")

# Wait for completion
client.wait_for_completion(job_id)

# Download
client.download_pdf(job_id, "python_mastery.pdf")
print("Download complete!")
```

---

### JavaScript/TypeScript Client

```typescript
class EbookClient {
  private baseUrl: string;
  private apiUrl: string;

  constructor(baseUrl: string = 'http://localhost:8000') {
    this.baseUrl = baseUrl;
    this.apiUrl = `${baseUrl}/api/v1`;
  }

  async generateEbook(params: {
    title: string;
    description?: string;
    targetAudience?: string;
    preferredTone?: string;
    userId?: string;
  }): Promise<string> {
    const response = await fetch(`${this.apiUrl}/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: params.title,
        description: params.description || '',
        target_audience: params.targetAudience || 'general readers',
        preferred_tone: params.preferredTone || 'professional',
        user_id: params.userId
      })
    });

    if (!response.ok) throw new Error('Generation failed');
    
    const data = await response.json();
    return data.job_id;
  }

  async getStatus(jobId: string) {
    const response = await fetch(`${this.apiUrl}/status/${jobId}`);
    if (!response.ok) throw new Error('Status check failed');
    return response.json();
  }

  async waitForCompletion(
    jobId: string,
    pollInterval: number = 30000,
    onProgress?: (progress: number) => void
  ): Promise<void> {
    while (true) {
      const status = await this.getStatus(jobId);
      
      if (onProgress) onProgress(status.progress);
      
      if (status.status === 'completed') return;
      if (status.status === 'failed') {
        throw new Error(`Generation failed: ${status.error}`);
      }
      
      await new Promise(resolve => setTimeout(resolve, pollInterval));
    }
  }

  async downloadPdf(jobId: string): Promise<Blob> {
    const response = await fetch(`${this.apiUrl}/download/${jobId}`);
    if (!response.ok) throw new Error('Download failed');
    return response.blob();
  }
}

// Usage
const client = new EbookClient();

const jobId = await client.generateEbook({
  title: 'JavaScript Mastery',
  description: 'Modern JavaScript techniques',
  targetAudience: 'web developers',
  userId: 'dev_002'
});

console.log(`Job started: ${jobId}`);

await client.waitForCompletion(jobId, 30000, (progress) => {
  console.log(`Progress: ${progress}%`);
});

const pdf = await client.downloadPdf(jobId);
// Save or display PDF
```

---

## Common Patterns

### Pattern 1: Error Handling

```python
import requests
from requests.exceptions import RequestException

def safe_generate_ebook(title: str, **kwargs):
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/generate",
            json={"title": title, **kwargs},
            timeout=30
        )
        response.raise_for_status()
        return response.json()["job_id"]
    
    except RequestException as e:
        print(f"Request failed: {e}")
        return None
    except KeyError:
        print("Unexpected response format")
        return None
```

---

### Pattern 2: Progress Monitoring

```python
def monitor_progress(job_id: str):
    import time
    
    while True:
        status = requests.get(
            f"http://localhost:8000/api/v1/status/{job_id}"
        ).json()
        
        progress = status["progress"]
        current_step = status["current_step"]
        
        print(f"\r{current_step}: {progress:.1f}%", end="", flush=True)
        
        if status["status"] in ["completed", "failed"]:
            print()  # New line
            break
        
        time.sleep(10)
```

---

### Pattern 3: Retry Logic

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10)
)
def generate_with_retry(title: str, **kwargs):
    response = requests.post(
        "http://localhost:8000/api/v1/generate",
        json={"title": title, **kwargs}
    )
    response.raise_for_status()
    return response.json()["job_id"]
```

---

## Testing Examples

### Unit Test Example

```python
import pytest
from app.models import EbookRequest

def test_ebook_request_validation():
    # Valid request
    request = EbookRequest(
        title="Test Book",
        description="A test book",
        target_audience="testers",
        preferred_tone="professional"
    )
    assert request.title == "Test Book"
    
    # Invalid request (title too short)
    with pytest.raises(ValueError):
        EbookRequest(title="Hi")
```

---

### Integration Test Example

```python
import requests
import pytest

@pytest.fixture
def api_url():
    return "http://localhost:8000/api/v1"

def test_outline_generation(api_url):
    response = requests.post(
        f"{api_url}/outline",
        json={
            "title": "Test Book",
            "description": "A test",
            "target_audience": "testers"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "chapters" in data
    assert 10 <= len(data["chapters"]) <= 12
```

---

## Best Practices

1. **Always validate input** before sending requests
2. **Implement retry logic** for network failures
3. **Monitor progress** for long-running jobs
4. **Handle errors gracefully** with user-friendly messages
5. **Store job_ids** for future reference
6. **Use appropriate timeouts** (30-60 minutes)
7. **Rate limit** batch operations
8. **Cache results** when possible

---

**For more details, see [API_REFERENCE.md](API_REFERENCE.md)**
