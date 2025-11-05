"""
Quick test script to validate Portfolio Battle Arena functionality
Run this after starting the app with: uvicorn main:app --reload
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    print(f"✅ Health Check: {response.json()}")
    return response.status_code == 200

def test_writer_status():
    """Test writer status endpoint"""
    response = requests.get(f"{BASE_URL}/debug/writer-status")
    print(f"✅ Writer Status: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def test_trade_submission():
    """Test trade submission"""
    trade_data = {
        "trades": [{
            "username": "TestUser",
            "symbol": "AAPL",
            "action": "BUY",
            "quantity": 100,
            "entry_price": 175.50,
            "writer_type": "mock"
        }]
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/submit-trade",
        json=trade_data
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Trade Submission: Success!")
        print(f"   - Processing Time: {result['performance']['processing_time_ms']}ms")
        print(f"   - Throughput: {result['performance']['throughput_per_sec']} trades/sec")
        print(f"   - Writer: {result['writer_type']}")
        return True
    else:
        print(f"❌ Trade Submission Failed: {response.json()}")
        return False

def test_leaderboard():
    """Test leaderboard endpoint"""
    response = requests.get(f"{BASE_URL}/api/v1/leaderboard")
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Leaderboard: {len(result['leaderboard'])} entries")
        return True
    return False

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("🧪 Portfolio Battle Arena - Test Suite")
    print("=" * 60)
    
    tests = [
        ("Health Check", test_health),
        ("Writer Status", test_writer_status),
        ("Trade Submission", test_trade_submission),
        ("Leaderboard", test_leaderboard)
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\n🔍 Testing: {name}")
        try:
            results.append((name, test_func()))
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("📊 Test Results Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\n🎯 Score: {passed}/{total} tests passed")
    print("=" * 60)

if __name__ == "__main__":
    print("\n⚠️  Make sure the app is running: uvicorn main:app --reload")
    print("Press Enter to start tests...")
    input()
    run_all_tests()
