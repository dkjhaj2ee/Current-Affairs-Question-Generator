# Current Affairs Question Generator API

A FastAPI-based web service that generates current affairs multiple-choice questions using DistilGPT2. Optimized for deployment on Render's free tier.

## Features

- 🤖 AI-powered question generation using DistilGPT2
- 📝 Multiple-choice format with 4 options per question
- 🎯 Customizable topics and difficulty levels
- 🚀 Memory-optimized for 512MB deployment
- 📊 Generates up to 50 questions per request
- 🔧 RESTful API with automatic documentation

## API Endpoints

### POST `/generate-questions`
Generate current affairs questions based on topic and difficulty.

**Request Body:**
```json
{
  "topic": "technology",
  "num_questions": 50,
  "difficulty": "medium"
}
```

**Response:**
```json
{
  "questions": [
    {
      "id": 1,
      "question": "What is the latest development in AI technology?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_answer": "Option C",
      "explanation": "Brief explanation..."
    }
  ],
  "total_questions": 50,
  "topic": "technology",
  "difficulty": "medium",
  "generated_at": "2024-01-15T10:30:00"
}
```

### GET `/health`
Health check endpoint for monitoring.

### GET `/model-info`
Information about the loaded AI model.

### GET `/`
Root endpoint with basic API information.

## Quick Start

### Local Development

1. **Clone and install dependencies:**
```bash
git clone <repository-url>
cd current-affairs-api
pip install -r requirements.txt
```

2. **Run the application:**
```bash
python main.py
```

3. **Test the API:**
```bash
python usage_example.py
```

4. **Access documentation:**
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## Deployment on Render

### Option 1: Using render.yaml (Recommended)

1. **Fork/Clone this repository to your GitHub account**

2. **Connect to Render:**
   - Go to [Render Dashboard](https://dashboard.render.com/)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Render will automatically detect the `render.yaml` file

3. **Deploy:**
   - Click "Create Web Service"
   - Deployment will take 5-10 minutes (model downloading)

### Option 2: Manual Setup

1. **Create new Web Service on Render**

2. **Configure settings:**
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python main.py`
   - **Plan:** Free
   - **Health Check Path:** `/health`

3. **Environment Variables:**
   ```
   PORT=10000
   PYTHONUNBUFFERED=1
   TRANSFORMERS_CACHE=/tmp/transformers_cache
   ```

4. **Deploy and wait for first startup (5-10 minutes)**

## Usage Examples

### Using curl
```bash
# Health check
curl https://your-app-name.onrender.com/health

# Generate 5 questions
curl -X POST https://your-app-name.onrender.com/generate-questions \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "politics",
    "num_questions": 5,
    "difficulty": "medium"
  }'
```

### Using Python requests
```python
import requests

url = "https://your-app-name.onrender.com"

# Generate questions
response = requests.post(f"{url}/generate-questions", json={
    "topic": "economy",
    "num_questions": 10,
    "difficulty": "hard"
})

if response.status_code == 200:
    questions = response.json()
    print(f"Generated {len(questions['questions'])} questions")
else:
    print(f"Error: {response.status_code}")
```

## Performance Expectations

### Memory Usage
- **Model Loading:** ~350MB
- **Runtime:** ~450-480MB total
- **Free Tier Limit:** 512MB ✅

### Response Times
- **First Request:** 30-60 seconds (model loading)
- **Subsequent Requests:** 2-4 minutes for 50 questions
- **Per Question:** 2-3 seconds average

### Limitations
- **Concurrent Requests:** Limited to 1 (memory constraints)
- **Model Knowledge:** Training data cutoff limitations
- **Fact Accuracy:** Generated content requires verification

## Supported Topics

The API works best with these topic categories:
- Politics & Government
- Economy & Business
- Technology & Innovation
- International Relations
- Social Issues
- Environment & Climate
- Health & Medicine
- Education & Culture

## Difficulty Levels

- **Easy:** Basic knowledge and simple facts
- **Medium:** Moderate understanding and analysis
- **Hard:** Detailed knowledge and complex reasoning

## Troubleshooting

### Common Issues

1. **503 Service Unavailable**
   - Model is still loading (wait 1-2 minutes)
   - Check `/health` endpoint for status

2. **Request Timeout**
   - Normal for first request (model loading)
   - Increase client timeout to 5-10 minutes

3. **Memory Issues**
   - Reduce `num_questions` in request
   - Wait between requests

4. **Poor Question Quality**
   - Try different topics
   - Adjust difficulty level
   - Use more specific topic descriptions

### Monitoring

- **Health Check:** GET `/health`
- **Model Status:** GET `/model-info`
- **Logs:** Check Render dashboard logs

## Technical Details

### Architecture
- **Framework:** FastAPI with async support
- **AI Model:** DistilGPT2 (82M parameters)
- **Memory Management:** Batch processing + garbage collection
- **Deployment:** CPU-only inference on Render

### Model Information
- **Base Model:** distilgpt2 (Hugging Face)
- **Parameters:** 82 million
- **Memory Usage:** ~350MB loaded
- **Inference:** CPU-optimized

### API Features
- Automatic OpenAPI/Swagger documentation
- CORS enabled for web applications
- Structured error handling
- Request validation with Pydantic
- Health monitoring endpoints

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test locally
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review Render logs
3. Open an issue on GitHub

---

**Note:** This service is optimized for Render's free tier. For production use with higher traffic, consider upgrading to a paid plan for better performance and concurrent request handling.