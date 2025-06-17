#!/usr/bin/env python3
"""
Test script to verify ai-central setup and basic functionality.
Run this after starting the services to check if everything is working.
"""

import requests
import sys
import time
from pathlib import Path

# Service URLs
MCP_SERVER = "http://localhost:8000"
AGENT_SERVER = "http://localhost:8001"
STREAMLIT_UI = "http://localhost:8501"
NEO4J_HTTP = "http://localhost:7474"

def test_service_health(name, url):
    """Test if a service is healthy."""
    try:
        response = requests.get(f"{url}/health", timeout=5)
        if response.status_code == 200:
            print(f"✅ {name} is healthy")
            return True
        else:
            print(f"❌ {name} returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ {name} is not accessible at {url}")
        return False
    except Exception as e:
        print(f"❌ {name} error: {e}")
        return False

def test_profiles():
    """Test profile loading."""
    try:
        response = requests.get(f"{MCP_SERVER}/profiles", timeout=5)
        if response.status_code == 200:
            profiles = response.json()["profiles"]
            print(f"✅ Found {len(profiles)} profiles:")
            for profile in profiles:
                print(f"   - {profile['name']} ({profile['id']})")
            return True
        else:
            print(f"❌ Profile endpoint returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Profile test error: {e}")
        return False

def test_end_to_end():
    """Test end-to-end functionality."""
    try:
        # Test invoke endpoint
        payload = {
            "profile_id": "physicist-001",
            "llm_model": "gpt-3.5-turbo",
            "user_query": "What is quantum mechanics?",
            "chat_history": []
        }
        
        response = requests.post(f"{MCP_SERVER}/invoke", json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            print("✅ End-to-end test successful")
            print(f"   Response preview: {result['response'][:100]}...")
            return True
        else:
            print(f"❌ Invoke endpoint returned status {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ End-to-end test error: {e}")
        return False

def test_profiles_exist():
    """Test that profile files exist."""
    profiles_dir = Path("assets/profiles")
    if not profiles_dir.exists():
        print(f"❌ Profiles directory not found: {profiles_dir}")
        return False
    
    profile_files = list(profiles_dir.glob("*.json"))
    if not profile_files:
        print("❌ No profile files found")
        return False
    
    print(f"✅ Found {len(profile_files)} profile files:")
    for file in profile_files:
        print(f"   - {file.name}")
    return True

def main():
    """Run all tests."""
    print("🦛 ai-central Setup Test")
    print("=" * 50)
    
    # Wait a moment for services to be ready
    print("Waiting for services to start...")
    time.sleep(2)
    
    all_passed = True
    
    # Test local files
    print("\n📁 Testing local files...")
    all_passed &= test_profiles_exist()
    
    # Test service health
    print("\n🏥 Testing service health...")
    all_passed &= test_service_health("MCP Server", MCP_SERVER)
    all_passed &= test_service_health("Agent Server", AGENT_SERVER)
    
    # Test Neo4j (different health check)
    try:
        response = requests.get(NEO4J_HTTP, timeout=5)
        if response.status_code == 200:
            print("✅ Neo4j is accessible")
        else:
            print("❓ Neo4j may not be ready yet")
    except:
        print("❓ Neo4j connection test failed (may still be starting)")
    
    # Test Streamlit (different approach)
    try:
        response = requests.get(f"{STREAMLIT_UI}/_stcore/health", timeout=5)
        if response.status_code == 200:
            print("✅ Streamlit UI is healthy")
        else:
            print("❓ Streamlit UI health check inconclusive")
    except:
        print("❓ Streamlit UI connection test failed (may still be starting)")
    
    # Test functionality
    print("\n🔧 Testing functionality...")
    all_passed &= test_profiles()
    all_passed &= test_end_to_end()
    
    # Summary
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! ai-central is ready to use.")
        print(f"🌐 Access the UI at: {STREAMLIT_UI}")
        print(f"📚 MCP API docs: {MCP_SERVER}/docs")
        print(f"🤖 Agent API docs: {AGENT_SERVER}/docs")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        print("💡 Make sure all services are running: docker-compose up")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())