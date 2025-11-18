#!/usr/bin/env python3
"""
Test script for webhook endpoints.
This script demonstrates how to send requests to the webhook endpoints.
"""

import requests
import json
import time
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:8000"
TEXT_WEBHOOK_URL = f"{BASE_URL}/webhook/text"
VOICE_WEBHOOK_URL = f"{BASE_URL}/webhook/voice"

def test_text_webhook():
    """Test the text processing webhook endpoint."""
    print("Testing Text Webhook...")
    
    payload = {
        "status": "completed",
        "step": "analysis",
        "result": {
            "confidence": 0.95,
            "category": "support",
            "sentiment": "positive",
            "keywords": ["help", "issue", "resolution"],
            "entities": [
                {"type": "person", "value": "John Doe"},
                {"type": "organization", "value": "Customer Service"}
            ]
        },
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "correlation_id": f"test-text-{int(time.time())}",
        "metadata": {
            "source": "nlp_service",
            "version": "1.0",
            "model": "bert-base"
        }
    }
    
    headers = {
        "Content-Type": "application/json",
        "X-Request-Id": f"test-text-{int(time.time())}"
    }
    
    try:
        response = requests.post(TEXT_WEBHOOK_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        print(f"✅ Text webhook successful: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return True
        
    except requests.RequestException as e:
        print(f"❌ Text webhook failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Error response: {e.response.text}")
        return False

def test_voice_webhook():
    """Test the voice processing webhook endpoint."""
    print("\nTesting Voice Webhook...")
    
    payload = {
        "status": "completed",
        "step": "transcription",
        "result": {
            "transcription": "Hello, I need help with my account. Can you assist me with billing questions?",
            "confidence": 0.92,
            "language": "en-US",
            "duration": 3.45,
            "segments": [
                {"start": 0.0, "end": 1.5, "text": "Hello, I need help with my account."},
                {"start": 1.5, "end": 3.45, "text": "Can you assist me with billing questions?"}
            ]
        },
        "audio_file": "customer_call_12345.wav",
        "transcription_id": f"trans_{int(time.time())}",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "correlation_id": f"test-voice-{int(time.time())}",
        "metadata": {
            "model": "whisper-turbo",
            "quality": "high",
            "sample_rate": 16000,
            "channels": 1
        }
    }
    
    headers = {
        "Content-Type": "application/json",
        "X-Request-Id": f"test-voice-{int(time.time())}"
    }
    
    try:
        response = requests.post(VOICE_WEBHOOK_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        print(f"✅ Voice webhook successful: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return True
        
    except requests.RequestException as e:
        print(f"❌ Voice webhook failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Error response: {e.response.text}")
        return False

def test_invalid_payload():
    """Test webhook with invalid payload to verify error handling."""
    print("\nTesting Invalid Payload...")
    
    # Missing required fields
    invalid_payload = {
        "status": "completed"
        # Missing 'step' and 'result' fields
    }
    
    headers = {
        "Content-Type": "application/json",
        "X-Request-Id": f"test-invalid-{int(time.time())}"
    }
    
    try:
        response = requests.post(TEXT_WEBHOOK_URL, json=invalid_payload, headers=headers, timeout=30)
        
        if response.status_code == 400:
            print("✅ Invalid payload correctly rejected: 400 Bad Request")
            print(f"Error response: {json.dumps(response.json(), indent=2)}")
            return True
        else:
            print(f"❌ Expected 400, got {response.status_code}")
            return False
            
    except requests.RequestException as e:
        print(f"❌ Invalid payload test failed: {e}")
        return False

def test_server_availability():
    """Test if the server is running and accessible."""
    print("Testing Server Availability...")
    
    try:
        response = requests.get(f"{BASE_URL}/", timeout=10)
        response.raise_for_status()
        print("✅ Server is running and accessible")
        return True
    except requests.RequestException as e:
        print(f"❌ Server not accessible: {e}")
        print("Make sure the backend server is running on http://localhost:8000")
        return False

def main():
    """Run all webhook tests."""
    print("🚀 Starting Webhook Tests")
    print("=" * 50)
    
    # Test server availability first
    if not test_server_availability():
        print("\n❌ Server not available. Please start the backend server first.")
        print("Run: cd src/backend && python -m uvicorn app.main:app --reload")
        return
    
    # Run webhook tests
    tests = [
        ("Text Webhook", test_text_webhook),
        ("Voice Webhook", test_voice_webhook),
        ("Invalid Payload", test_invalid_payload),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        success = test_func()
        results.append((test_name, success))
    
    # Summary
    print(f"\n{'='*50}")
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{test_name}: {status}")
        if success:
            passed += 1
    
    print(f"\nPassed: {passed}/{len(results)} tests")
    
    if passed == len(results):
        print("🎉 All tests passed!")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")

if __name__ == "__main__":
    main()
