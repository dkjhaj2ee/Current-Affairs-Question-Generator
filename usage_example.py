import requests
import json
import time

# Example usage of the Current Affairs Question Generator API

def test_api(base_url="http://localhost:8000"):
    """Test the API with sample requests"""
    
    print("Testing Current Affairs Question Generator API")
    print("=" * 50)
    
    # 1. Health Check
    print("1. Health Check...")
    try:
        response = requests.get(f"{base_url}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Health check failed: {e}")
        return
    
    print("\n" + "=" * 50)
    
    # 2. Model Info
    print("2. Model Information...")
    try:
        response = requests.get(f"{base_url}/model-info")
        print(f"Model Info: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Model info failed: {e}")
    
    print("\n" + "=" * 50)
    
    # 3. Generate Questions - Small batch first
    print("3. Generating 5 sample questions...")
    
    request_data = {
        "topic": "technology",
        "num_questions": 5,
        "difficulty": "medium"
    }
    
    try:
        print("Sending request...")
        start_time = time.time()
        
        response = requests.post(
            f"{base_url}/generate-questions",
            json=request_data,
            timeout=300  # 5 minutes timeout
        )
        
        end_time = time.time()
        print(f"Request completed in {end_time - start_time:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Successfully generated {data['total_questions']} questions")
            print(f"Topic: {data['topic']}")
            print(f"Difficulty: {data['difficulty']}")
            
            # Display first 2 questions as examples
            for i, question in enumerate(data['questions'][:2]):
                print(f"\nQuestion {i+1}:")
                print(f"Q: {question['question']}")
                print("Options:")
                for j, option in enumerate(question['options'], 1):
                    print(f"  {j}. {option}")
                print(f"Correct Answer: {question['correct_answer']}")
                if question.get('explanation'):
                    print(f"Explanation: {question['explanation']}")
        else:
            print(f"Request failed with status {response.status_code}")
            print(f"Error: {response.text}")
            
    except requests.exceptions.Timeout:
        print("Request timed out. This is normal for the first request as the model loads.")
    except Exception as e:
        print(f"Request failed: {e}")

def generate_full_question_set(base_url="http://localhost:8000"):
    """Generate a full set of 50 questions"""
    
    print("\nGenerating Full Question Set (50 questions)")
    print("=" * 50)
    print("⚠️  This will take 3-5 minutes. Please be patient...")
    
    request_data = {
        "topic": "current affairs",
        "num_questions": 50,
        "difficulty": "medium"
    }
    
    try:
        start_time = time.time()
        
        response = requests.post(
            f"{base_url}/generate-questions",
            json=request_data,
            timeout=600  # 10 minutes timeout
        )
        
        end_time = time.time()
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Successfully generated {data['total_questions']} questions")
            print(f"⏱️  Time taken: {end_time - start_time:.2f} seconds")
            
            # Save to file
            filename = f"questions_{int(time.time())}.json"
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"💾 Questions saved to {filename}")
            
            # Show statistics
            print(f"\n📊 Statistics:")
            print(f"Topic: {data['topic']}")
            print(f"Difficulty: {data['difficulty']}")
            print(f"Generated at: {data['generated_at']}")
            
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"Error: {response.text}")
            
    except requests.exceptions.Timeout:
        print("⏰ Request timed out after 10 minutes")
    except Exception as e:
        print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    # For local testing
    # test_api("http://localhost:8000")
    
    # For deployed version on Render (replace with your actual URL)
    # test_api("https://your-app-name.onrender.com")
    
    print("To use this script:")
    print("1. For local testing: test_api('http://localhost:8000')")
    print("2. For Render deployment: test_api('https://your-app-name.onrender.com')")
    print("3. For full question set: generate_full_question_set('your-url')")
    
    # Uncomment the line below to run the test
    test_api("http://localhost:8000")