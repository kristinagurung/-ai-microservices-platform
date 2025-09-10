#!/usr/bin/env python3
"""
Quick test script to verify the AI Microservices setup
"""

import requests
import json
import base64
import time

API_BASE = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("🔍 Testing health endpoint...")
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.ConnectionError:
        print("❌ Cannot connect to API server. Is it running on port 8000?")
        return False

def test_summarization():
    """Test text summarization"""
    print("🔍 Testing text summarization...")
    
    payload = {
        "text": "Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals. Leading AI textbooks define the field as the study of intelligent agents: any device that perceives its environment and takes actions that maximize its chance of successfully achieving its goals. The term artificial intelligence is often used to describe machines that mimic cognitive functions that humans associate with the human mind, such as learning and problem solving.",
        "max_length": 100,
        "min_length": 30,
        "summary_type": "abstractive"
    }
    
    try:
        response = requests.post(f"{API_BASE}/api/v1/summarize", json=payload)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Summarization successful")
            print(f"   Original length: {result['original_length']} chars")
            print(f"   Summary length: {result['summary_length']} chars")
            print(f"   Summary: {result['summary'][:100]}...")
            return True
        else:
            print(f"❌ Summarization failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Summarization error: {e}")
        return False

def test_document_qa():
    """Test document Q&A"""
    print("🔍 Testing document Q&A...")
    
    # Create a simple test document
    test_content = "Machine learning is a subset of artificial intelligence that focuses on algorithms that can learn from data. It includes supervised learning, unsupervised learning, and reinforcement learning."
    encoded_content = base64.b64encode(test_content.encode()).decode()
    
    # Upload document
    upload_payload = {
        "file_content": encoded_content,
        "file_type": "txt",
        "filename": "ml_test.txt"
    }
    
    try:
        upload_response = requests.post(f"{API_BASE}/api/v1/documents/upload", json=upload_payload)
        if upload_response.status_code == 200:
            doc_info = upload_response.json()
            print(f"✅ Document uploaded: {doc_info['id']}")
            
            # Ask a question
            qa_payload = {
                "question": "What is machine learning?",
                "max_results": 3
            }
            
            qa_response = requests.post(f"{API_BASE}/api/v1/documents/qa", json=qa_payload)
            if qa_response.status_code == 200:
                qa_result = qa_response.json()
                print(f"✅ Q&A successful")
                print(f"   Answer: {qa_result['answer'][:100]}...")
                print(f"   Confidence: {qa_result['confidence_score']:.2f}")
                return True
            else:
                print(f"❌ Q&A failed: {qa_response.status_code}")
                return False
        else:
            print(f"❌ Document upload failed: {upload_response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Document Q&A error: {e}")
        return False

def test_learning_path():
    """Test learning path generation"""
    print("🔍 Testing learning path generation...")
    
    payload = {
        "topic": "Python Programming",
        "skill_level": "beginner",
        "time_commitment": 10,
        "learning_style": "mixed",
        "goals": ["Build web applications", "Learn data analysis"]
    }
    
    try:
        response = requests.post(f"{API_BASE}/api/v1/learning-path", json=payload)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Learning path generated")
            print(f"   Topic: {result['topic']}")
            print(f"   Duration: {result['total_duration']}")
            print(f"   Steps: {len(result['steps'])}")
            return True
        else:
            print(f"❌ Learning path generation failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Learning path error: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 AI Microservices Quick Test Suite")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health),
        ("Text Summarization", test_summarization),
        ("Document Q&A", test_document_qa),
        ("Learning Path", test_learning_path)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{test_name}")
        print("-" * len(test_name))
        result = test_func()
        results.append((test_name, result))
        time.sleep(1)  # Small delay between tests
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 All tests passed! Your AI Microservices setup is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the error messages above.")
        print("💡 Make sure:")
        print("   - Backend server is running (python backend/main.py)")
        print("   - Environment variables are configured (.env file)")
        print("   - All dependencies are installed (pip install -r requirements.txt)")

if __name__ == "__main__":
    main()