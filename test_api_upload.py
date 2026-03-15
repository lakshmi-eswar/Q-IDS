import requests
import os

def test_analyze_endpoint():
    url = "http://localhost:8000/api/traffic/analyze"
    file_path = "d:/Projects/Q-IDS/data/sample_traffic.csv"
    
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return

    print(f"Testing endpoint {url} with file {file_path}...")
    
    try:
        with open(file_path, "rb") as f:
            files = {"file": f}
            response = requests.post(url, files=files)
            
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ Analysis successful!")
                print(f"Filename: {result.get('filename')}")
                print(f"Total Flows: {result.get('total_flows')}")
                print(f"Threats Detected: {result.get('threats_detected')}")
                print("\nSample Results (First 3):")
                for r in result.get('results', [])[:3]:
                    print(f"  - Flow {r['id']}: {r['severity']} ({r['attack_type']}) - Confidence: {r['confidence']:.2%}")
            else:
                print(f"❌ Analysis failed: {result.get('error')}")
        else:
            print(f"❌ Server returned error status: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    test_analyze_endpoint()
