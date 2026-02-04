import requests
import json
from google_antigravity.auth import CREDENTIALS_FILE

def get_token():
    with open(CREDENTIALS_FILE, 'r') as f:
        data = json.load(f)
        return data['tokens']['access_token']

def debug_discovery():
    try:
        token = get_token()
    except:
        token = None
        
    headers = {
        'User-Agent': 'antigravity',
        'X-Goog-Api-Client': 'google-cloud-sdk vscode_cloudshelleditor/0.1',
    }
    if token:
        headers['Authorization'] = f'Bearer {token}'

    # Common discovery patterns
    urls = [
        "https://cloudcode-pa.googleapis.com/$discovery/rest?version=v1internal",
        "https://cloudcode-pa.googleapis.com/discovery/v1/apis/v1internal/rest",
        "https://discovery.googleapis.com/discovery/v1/apis/cloudcode/v1internal/rest",
    ]
    
    for url in urls:
        print(f"Trying discovery: {url} ...")
        try:
            resp = requests.get(url, headers=headers)
            print(f"Status: {resp.status_code}")
            if resp.status_code == 200:
                print("FOUND DISCOVERY DOC!")
                with open("discovery.json", "w") as f:
                    f.write(resp.text)
                print("Saved to discovery.json")
                return
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    debug_discovery()
