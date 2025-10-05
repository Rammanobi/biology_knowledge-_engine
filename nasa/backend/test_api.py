"""
Quick test script to verify backend API functionality
Run this after starting the server with: uvicorn main:app --reload
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_health():
    """Test health check endpoint"""
    print("\n🔍 Testing Health Check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_root():
    """Test root endpoint"""
    print("\n🔍 Testing Root Endpoint...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_search():
    """Test search endpoint"""
    print("\n🔍 Testing Search Endpoint...")
    payload = {
        "query": "muscle atrophy in space",
        "filters": None,
        "session_id": "test-session-123",
        "remember_context": True
    }
    response = requests.post(f"{BASE_URL}/search", json=payload)
    print(f"Status: {response.status_code}")
    results = response.json()
    print(f"Found {len(results)} papers")
    if results:
        print("\nTop result:")
        print(f"  Title: {results[0]['title'][:80]}...")
        print(f"  Year: {results[0].get('year', 'N/A')}")
        print(f"  PMCID: {results[0]['pmcid']}")
        print(f"  Similarity: {results[0].get('similarity_score', 'N/A')}")

def test_chat():
    """Test chat endpoint"""
    print("\n🔍 Testing Chat Endpoint...")
    payload = {
        "query": "What causes bone loss in astronauts?",
        "session_id": "test-session-123",
        "remember_context": True
    }
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"\nAnswer: {result['answer']}")
    print(f"Sources: {len(result['sources'])} papers")

def test_trends():
    """Test trends endpoint"""
    print("\n🔍 Testing Trends Endpoint...")
    response = requests.get(f"{BASE_URL}/trends")
    print(f"Status: {response.status_code}")
    trends = response.json()
    print("\nYearly stats (sample):")
    for year, count in list(trends.get('yearly', {}).items())[:5]:
        print(f"  {year}: {count} papers")
    print("\nOrganism stats (top 5):")
    for organism, count in list(trends.get('organisms', {}).items())[:5]:
        print(f"  {organism}: {count} papers")

def test_paper():
    """Test get paper endpoint"""
    print("\n🔍 Testing Get Paper Endpoint...")
    # Use first paper from search results
    pmcid = "PMC4136787"  # Example PMCID
    response = requests.get(f"{BASE_URL}/paper/{pmcid}")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        paper = response.json()
        print(f"\nTitle: {paper.get('title', 'N/A')}")
        print(f"Year: {paper.get('year', 'N/A')}")
        print(f"Organism: {paper.get('organism', 'N/A')}")
        print(f"Journal: {paper.get('journal', 'N/A')}")
    else:
        print(f"Error: {response.text}")

def main():
    """Run all tests"""
    print("=" * 70)
    print("NASA Space Biology Knowledge Engine - API Test Suite")
    print("=" * 70)
    
    try:
        test_root()
        test_health()
        test_search()
        test_chat()
        test_trends()
        test_paper()
        
        print("\n" + "=" * 70)
        print("✅ All tests completed!")
        print("=" * 70)
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to API")
        print("Make sure the server is running: uvicorn main:app --reload")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")

if __name__ == "__main__":
    main()
