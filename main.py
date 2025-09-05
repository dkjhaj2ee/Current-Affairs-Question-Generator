from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer
import json
import re
import logging
from datetime import datetime
import asyncio
import gc
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Current Affairs Question Generator",
    description="AI-powered service to generate current affairs multiple choice questions",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for model
model = None
tokenizer = None
model_loaded = False

class QuestionRequest(BaseModel):
    topic: str = Field(..., description="Topic for current affairs questions", min_length=3, max_length=100)
    num_questions: int = Field(default=50, description="Number of questions to generate", ge=1, le=50)
    difficulty: str = Field(default="medium", description="Difficulty level: easy, medium, hard")

class QuestionResponse(BaseModel):
    id: int
    question: str
    options: List[str]
    correct_answer: str
    explanation: Optional[str] = None

class GenerateResponse(BaseModel):
    questions: List[QuestionResponse]
    total_questions: int
    topic: str
    difficulty: str
    generated_at: str

def load_model():
    """Load the DistilGPT2 model and tokenizer"""
    global model, tokenizer, model_loaded
    
    try:
        logger.info("Loading DistilGPT2 model...")
        model_name = "distilgpt2"
        
        # Load tokenizer
        tokenizer = GPT2Tokenizer.from_pretrained(model_name)
        tokenizer.pad_token = tokenizer.eos_token
        
        # Load model with memory optimization
        model = GPT2LMHeadModel.from_pretrained(
            model_name,
            torch_dtype=torch.float32,  # Use float32 for CPU
            low_cpu_mem_usage=True
        )
        
        # Set model to evaluation mode
        model.eval()
        
        # Force garbage collection
        gc.collect()
        
        model_loaded = True
        logger.info("Model loaded successfully!")
        
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        model_loaded = False
        raise e

def generate_question_prompt(topic: str, difficulty: str, question_num: int) -> str:
    """Generate a structured prompt for question generation"""
    
    difficulty_instructions = {
        "easy": "basic knowledge and simple facts",
        "medium": "moderate understanding and analysis",
        "hard": "detailed knowledge and complex reasoning"
    }
    
    prompt = f"""Current Affairs Quiz Question #{question_num}

Topic: {topic}
Difficulty: {difficulty} ({difficulty_instructions.get(difficulty, 'moderate understanding')})

Generate a multiple choice question about recent developments in {topic}.

Format:
Question: [Write a clear, specific question about {topic}]
A) [First option]
B) [Second option] 
C) [Third option]
D) [Fourth option]
Correct Answer: [Letter of correct option]
Explanation: [Brief explanation why the answer is correct]

Question:"""
    
    return prompt

def parse_generated_text(text: str, question_id: int) -> Optional[QuestionResponse]:
    """Parse the generated text and extract question components"""
    try:
        lines = text.split('\n')
        question = ""
        options = []
        correct_answer = ""
        explanation = ""
        
        for line in lines:
            line = line.strip()
            if line.startswith("Question:"):
                question = line.replace("Question:", "").strip()
            elif line.startswith(("A)", "B)", "C)", "D)")):
                options.append(line[3:].strip())
            elif line.startswith("Correct Answer:"):
                answer_letter = line.replace("Correct Answer:", "").strip()
                # Map letter to actual answer
                letter_map = {"A": 0, "B": 1, "C": 2, "D": 3}
                if answer_letter in letter_map and len(options) > letter_map[answer_letter]:
                    correct_answer = options[letter_map[answer_letter]]
            elif line.startswith("Explanation:"):
                explanation = line.replace("Explanation:", "").strip()
        
        # Validation
        if question and len(options) >= 3 and correct_answer:
            # Ensure we have exactly 4 options
            while len(options) < 4:
                options.append(f"Option {len(options) + 1}")
            
            return QuestionResponse(
                id=question_id,
                question=question,
                options=options[:4],  # Take only first 4 options
                correct_answer=correct_answer,
                explanation=explanation if explanation else None
            )
        
        return None
        
    except Exception as e:
        logger.error(f"Error parsing question {question_id}: {str(e)}")
        return None

def generate_single_question(topic: str, difficulty: str, question_num: int) -> Optional[QuestionResponse]:
    """Generate a single question using the model"""
    global model, tokenizer
    
    if not model_loaded:
        return None
    
    try:
        prompt = generate_question_prompt(topic, difficulty, question_num)
        
        # Tokenize input
        inputs = tokenizer.encode(prompt, return_tensors='pt', max_length=512, truncation=True)
        
        # Generate text
        with torch.no_grad():
            outputs = model.generate(
                inputs,
                max_new_tokens=200,
                min_new_tokens=50,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                top_k=50,
                pad_token_id=tokenizer.eos_token_id,
                repetition_penalty=1.1,
                no_repeat_ngram_size=2
            )
        
        # Decode generated text
        generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        generated_text = generated_text.replace(prompt, "").strip()
        
        # Parse the generated text
        question = parse_generated_text(generated_text, question_num)
        
        # Force garbage collection after each generation
        del outputs, inputs
        gc.collect()
        
        return question
        
    except Exception as e:
        logger.error(f"Error generating question {question_num}: {str(e)}")
        return None

def create_fallback_question(topic: str, question_num: int) -> QuestionResponse:
    """Create a fallback question if generation fails"""
    fallback_questions = {
        "politics": {
            "question": f"What is a key aspect of current political developments in {topic}?",
            "options": [
                "Economic policy changes",
                "Electoral reforms", 
                "International relations",
                "Social welfare programs"
            ],
            "correct": "Electoral reforms"
        },
        "economy": {
            "question": f"Which factor significantly impacts current economic trends in {topic}?",
            "options": [
                "Inflation rates",
                "Employment levels",
                "Market volatility", 
                "Trade policies"
            ],
            "correct": "Inflation rates"
        },
        "technology": {
            "question": f"What is a major development in current {topic} trends?",
            "options": [
                "Artificial Intelligence advancement",
                "Cybersecurity measures",
                "Data privacy regulations",
                "Digital transformation"
            ],
            "correct": "Artificial Intelligence advancement"
        }
    }
    
    # Use topic-specific fallback or default to politics
    fallback = fallback_questions.get(topic.lower(), fallback_questions["politics"])
    
    return QuestionResponse(
        id=question_num,
        question=fallback["question"],
        options=fallback["options"],
        correct_answer=fallback["correct"],
        explanation=f"This is related to current developments in {topic}."
    )

@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    try:
        load_model()
        logger.info("Application startup complete")
    except Exception as e:
        logger.error(f"Startup failed: {str(e)}")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Current Affairs Question Generator API", 
        "status": "active",
        "model_loaded": model_loaded
    }

@app.get("/health")
async def health_check():
    """Health check for Render"""
    return {
        "status": "healthy", 
        "model_loaded": model_loaded,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/generate-questions", response_model=GenerateResponse)
async def generate_questions(request: QuestionRequest):
    """Generate current affairs questions"""
    
    if not model_loaded:
        raise HTTPException(status_code=503, detail="Model not loaded. Please try again later.")
    
    try:
        logger.info(f"Generating {request.num_questions} questions for topic: {request.topic}")
        
        questions = []
        successful_generations = 0
        
        # Generate questions in small batches to manage memory
        batch_size = 5
        for i in range(0, request.num_questions, batch_size):
            batch_end = min(i + batch_size, request.num_questions)
            
            for j in range(i, batch_end):
                question_num = j + 1
                
                # Try to generate question
                question = generate_single_question(request.topic, request.difficulty, question_num)
                
                if question:
                    questions.append(question)
                    successful_generations += 1
                else:
                    # Use fallback question
                    fallback = create_fallback_question(request.topic, question_num)
                    questions.append(fallback)
                
                # Small delay to prevent overheating
                await asyncio.sleep(0.1)
            
            # Garbage collection after each batch
            gc.collect()
            logger.info(f"Completed batch {i//batch_size + 1}/{(request.num_questions-1)//batch_size + 1}")
        
        logger.info(f"Generation complete. Success rate: {successful_generations}/{request.num_questions}")
        
        return GenerateResponse(
            questions=questions,
            total_questions=len(questions),
            topic=request.topic,
            difficulty=request.difficulty,
            generated_at=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error generating questions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating questions: {str(e)}")

@app.get("/model-info")
async def model_info():
    """Get information about the loaded model"""
    return {
        "model_name": "distilgpt2",
        "model_loaded": model_loaded,
        "parameters": "82M",
        "memory_usage": "~350MB",
        "supported_languages": ["English"]
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
