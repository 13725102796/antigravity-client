import os
import json
import socket
import secrets
import hashlib
import base64
import webbrowser
import requests
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs, urlencode

# OAuth constants
CLIENT_ID = "1071006060591-tmhssin2h21lcre235vtolojh4g403ep.apps.googleusercontent.com"
CLIENT_SECRET = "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"
REDIRECT_URI = "http://localhost:51121/oauth-callback"
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
CREDENTIALS_FILE = os.path.expanduser("~/.google_antigravity_credentials.json")

SCOPES = [
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/cclog",
    "https://www.googleapis.com/auth/experimentsandconfigs",
]

CODE_ASSIST_ENDPOINTS = [
    "https://cloudcode-pa.googleapis.com",
    "https://daily-cloudcode-pa.sandbox.googleapis.com",
]

RESPONSE_PAGE = """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>Google Antigravity OAuth</title>
  </head>
  <body>
    <main>
      <h1>Authentication complete</h1>
      <p>You can return to the terminal.</p>
    </main>
  </body>
</html>"""

def generate_pkce():
    verifier = secrets.token_urlsafe(32)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode('ascii')).digest()).decode('ascii').rstrip('=')
    return verifier, challenge

class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.callback_url = self.path
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(RESPONSE_PAGE.encode('utf-8'))

def start_callback_server(port=51121, timeout=300):
    server = HTTPServer(('127.0.0.1', port), CallbackHandler)
    server.timeout = timeout
    return server

def exchange_code(code, verifier):
    data = {
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'code': code,
        'grant_type': 'authorization_code',
        'redirect_uri': REDIRECT_URI,
        'code_verifier': verifier,
    }
    response = requests.post(TOKEN_URL, data=data)
    response.raise_for_status()
    return response.json()

def fetch_project_id(access_token):
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json',
        'User-Agent': 'antigravity',
        'X-Goog-Api-Client': 'google-cloud-sdk vscode_cloudshelleditor/0.1',
    }
    
    # Try endpoints to find project ID
    for endpoint in CODE_ASSIST_ENDPOINTS:
        try:
            url = f"{endpoint}/v1internal:loadCodeAssist"
            payload = {
                "metadata": {
                    "ideType": "IDE_UNSPECIFIED",
                    "platform": "PLATFORM_UNSPECIFIED",
                    "pluginType": "GEMINI",
                }
            }
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                project = data.get('cloudaicompanionProject')
                if isinstance(project, str):
                    return project
                if isinstance(project, dict) and 'id' in project:
                    return project['id']
        except Exception:
            continue
            
    return "rising-fact-p41fc" # Default fallback

def save_credentials(tokens, project_id):
    data = {
        'tokens': tokens,
        'project_id': project_id
    }
    with open(CREDENTIALS_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Credentials saved to {CREDENTIALS_FILE}")

def login():
    verifier, challenge = generate_pkce()
    state = secrets.token_hex(16)
    
    params = {
        'client_id': CLIENT_ID,
        'response_type': 'code',
        'redirect_uri': REDIRECT_URI,
        'scope': ' '.join(SCOPES),
        'code_challenge': challenge,
        'code_challenge_method': 'S256',
        'state': state,
        'access_type': 'offline',
        'prompt': 'consent'
    }
    
    auth_url = f"{AUTH_URL}?{urlencode(params)}"
    
    print(f"Opening browser for authentication: {auth_url}")
    webbrowser.open(auth_url)
    
    server = start_callback_server()
    print("Waiting for callback on localhost:51121...")
    server.handle_request()
    
    if not hasattr(server, 'callback_url'):
        raise Exception("Authentication timeout or failed")
        
    parsed_url = urlparse(server.callback_url)
    query_params = parse_qs(parsed_url.query)
    
    if 'error' in query_params:
        raise Exception(f"OAuth error: {query_params['error'][0]}")
        
    code = query_params.get('code', [None])[0]
    returned_state = query_params.get('state', [None])[0]
    
    if not code:
        raise Exception("No code received")
    if returned_state != state:
        raise Exception("State mismatch")
        
    print("Exchanging code for tokens...")
    tokens = exchange_code(code, verifier)
    
    print("Fetching project ID...")
    project_id = fetch_project_id(tokens['access_token'])
    
    save_credentials(tokens, project_id)
    print("Login successful!")
    return tokens

if __name__ == "__main__":
    login()
