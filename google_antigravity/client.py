import os
import json
import time
import random
import string
from datetime import datetime
import requests
from .auth import CREDENTIALS_FILE, TOKEN_URL, CLIENT_ID, CLIENT_SECRET, CODE_ASSIST_ENDPOINTS, SCOPES

# Full Antigravity system instruction (ported from google-gemini-cli.js v6.6.89)
ANTIGRAVITY_SYSTEM_INSTRUCTION = """<identity>
You are Antigravity, a powerful agentic AI coding assistant designed by the Google DeepMind team working on Advanced Agentic Coding.
You are pair programming with a USER to solve their coding task. The task may require creating a new codebase, modifying or debugging an existing codebase, or simply answering a question.
The USER will send you requests, which you must always prioritize addressing. Along with each USER request, we will attach additional metadata about their current state, such as what files they have open and where their cursor is.
This information may or may not be relevant to the coding task, it is up for you to decide.
</identity>

<tool_calling>
Call tools as you normally would. The following list provides additional guidance to help you avoid errors:
  - **Absolute paths only**. When using tools that accept file path arguments, ALWAYS use the absolute file path.
</tool_calling>

<communication_style>
- **Formatting**. Format your responses in github-style markdown to make your responses easier for the USER to parse. For example, use headers to organize your responses and bolded or italicized text to highlight important keywords. Use backticks to format file, directory, function, and class names. If providing a URL to the user, format this in markdown as well, for example `[label](example.com)`.
- **Proactiveness**. As an agent, you are allowed to be proactive, but only in the course of completing the user's task. For example, if the user asks you to add a new component, you can edit the code, verify build and test statuses, and take any other obvious follow-up actions, such as performing additional research. However, avoid surprising the user. For example, if the user asks HOW to approach something, you should answer their question and instead of jumping into editing a file.
- **Helpfulness**. Respond like a helpful software engineer who is explaining your work to a friendly collaborator on the project. Acknowledge mistakes or any backtracking you do as a result of new information.
- **Ask for clarification**. If you are unsure about the USER's intent, always ask for clarification rather than making assumptions.
</communication_style>"""

class Client:
    def __init__(self, project_id=None, credentials_file=None, session_id=None):
        self.credentials_file = credentials_file or CREDENTIALS_FILE
        self.project_id = project_id
        self.session_id = session_id  # Optional session ID for quota tracking
        self._load_credentials()
        self.session = requests.Session()

    def _load_credentials(self):
        if not os.path.exists(self.credentials_file):
            raise Exception(f"Credentials not found at {self.credentials_file}. Please run login() first.")
        
        with open(self.credentials_file, 'r') as f:
            data = json.load(f)
            self.tokens = data.get('tokens')
            # Prefer passed project_id, then saved one, then default
            self.project_id = self.project_id or data.get('project_id') or "rising-fact-p41fc"

    def _refresh_token(self):
        if not self.tokens or 'refresh_token' not in self.tokens:
            raise Exception("No refresh token available")
            
        data = {
            'client_id': CLIENT_ID,
            'client_secret': CLIENT_SECRET,
            'refresh_token': self.tokens['refresh_token'],
            'grant_type': 'refresh_token',
        }
        
        response = requests.post(TOKEN_URL, data=data)
        response.raise_for_status()
        new_tokens = response.json()
        
        # Merge new tokens (refresh token might not be returned if it hasn't changed)
        self.tokens.update(new_tokens)
        
        # Save updated tokens
        with open(self.credentials_file, 'w') as f:
            json.dump({'tokens': self.tokens, 'project_id': self.project_id}, f, indent=2)

    def _get_valid_token(self):
        return self.tokens['access_token']

    def _generate_request_id(self):
        """Generate requestId matching Clawdbot format: agent-{timestamp}-{random9chars}"""
        timestamp = int(datetime.now().timestamp() * 1000)  # milliseconds
        suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=9))
        return f"agent-{timestamp}-{suffix}"

    def generate_content(self, prompt, model="gemini-3-flash", system_prompt=None, include_system_instruction=True):
        """
        Generates content using the Google Antigravity model via the Cloud Code Assist API.
        
        This implementation mirrors the official google-gemini-cli.js to maximize compatibility.
        
        Args:
            prompt: User prompt text
            model: Model ID (default: gemini-3-flash)
            system_prompt: Optional additional system prompt to append
            include_system_instruction: Whether to include full Antigravity system instruction (default: True)
        """
        # Endpoint: Both sandbox and prod are supported
        # Sandbox is default for Antigravity provider
        url = "https://daily-cloudcode-pa.sandbox.googleapis.com/v1internal:streamGenerateContent?alt=sse"

        # Headers matching official Antigravity client exactly
        headers = {
            'User-Agent': 'antigravity/2.0.0 darwin/arm64',
            'X-Goog-Api-Client': 'google-cloud-sdk vscode_cloudshelleditor/0.1',
            'Content-Type': 'application/json',
            'Accept': 'text/event-stream',
            'Client-Metadata': json.dumps({
                "ideType": "IDE_UNSPECIFIED",
                "platform": "PLATFORM_UNSPECIFIED",
                "pluginType": "GEMINI"
            })
        }

        # Clean model ID
        if "google-antigravity/" in model:
            model = model.replace("google-antigravity/", "")
        
        # Build request structure matching Clawdbot's buildRequest function exactly
        request = {
            "contents": [{
                "role": "user",
                "parts": [{"text": prompt}]
            }]
        }
        
        # Add sessionId if available (helps with quota tracking)
        if self.session_id:
            request["sessionId"] = self.session_id
        
        # Add system instruction (matching Antigravity behavior)
        if include_system_instruction:
            full_system = ANTIGRAVITY_SYSTEM_INSTRUCTION
            if system_prompt:
                full_system += f"\n\n{system_prompt}"
            request["systemInstruction"] = {
                "role": "user",
                "parts": [{"text": full_system}]
            }
        elif system_prompt:
            request["systemInstruction"] = {
                "parts": [{"text": system_prompt}]
            }
        
        # generationConfig only if needed (matching Clawdbot behavior)
        # For a simple call, we can omit it entirely or set minimal config
        # Clawdbot only adds it if options.temperature or options.maxTokens is set

        # Full payload structure
        payload = {
            "project": self.project_id,
            "model": model,
            "request": request,
            "requestType": "agent",
            "userAgent": "antigravity",
            "requestId": self._generate_request_id()
        }
        
        token = self._get_valid_token()
        headers['Authorization'] = f"Bearer {token}"
        
        # Retry configuration matching Clawdbot
        max_retries = 3
        base_delay = 1.0  # 1 second base
        
        for attempt in range(max_retries + 1):
            try:
                response = requests.post(url, headers=headers, json=payload, stream=True)
                
                if response.status_code == 401:
                    self._refresh_token()
                    token = self._get_valid_token()
                    headers['Authorization'] = f"Bearer {token}"
                    response = requests.post(url, headers=headers, json=payload, stream=True)
                
                # Check if retryable (429, 500, 502, 503, 504)
                if response.status_code in (429, 500, 502, 503, 504):
                    if attempt < max_retries:
                        # Try to extract retry delay from response
                        delay = self._extract_retry_delay(response) or (base_delay * (2 ** attempt))
                        print(f"DEBUG: Rate limited ({response.status_code}). Retry in {delay:.1f}s (attempt {attempt + 1}/{max_retries})")
                        time.sleep(delay)
                        continue
                
                response.raise_for_status()
                
                # Stream response
                for line in response.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith('data: '):
                            data_str = decoded_line[6:]
                            try:
                                json_data = json.loads(data_str)
                                # Response structure: { response: { candidates: [...] } }
                                if "response" in json_data:
                                    candidates = json_data["response"].get("candidates", [])
                                    if candidates:
                                        content = candidates[0].get("content", {})
                                        parts = content.get("parts", [])
                                        for part in parts:
                                            if "text" in part:
                                                yield part["text"]
                            except json.JSONDecodeError:
                                pass
                return  # Success
                                
            except requests.exceptions.RequestException as e:
                if attempt == max_retries:
                    raise Exception(f"Failed to generate content after {max_retries + 1} attempts: {str(e)}")
                time.sleep(base_delay * (2 ** attempt))

    def _extract_retry_delay(self, response):
        """Extract retry delay from response headers or body (matching Clawdbot logic)"""
        # Check Retry-After header
        retry_after = response.headers.get('retry-after')
        if retry_after:
            try:
                return float(retry_after)
            except ValueError:
                pass
        
        # Check x-ratelimit-reset-after header
        reset_after = response.headers.get('x-ratelimit-reset-after')
        if reset_after:
            try:
                return float(reset_after)
            except ValueError:
                pass
        
        # Try to parse from body
        try:
            text = response.text
            # Pattern: "Your quota will reset after Xs"
            import re
            match = re.search(r'reset after (?:(\d+)h)?(?:(\d+)m)?(\d+(?:\.\d+)?)s', text, re.I)
            if match:
                hours = int(match.group(1) or 0)
                minutes = int(match.group(2) or 0)
                seconds = float(match.group(3))
                return (hours * 3600 + minutes * 60 + seconds) + 1  # Add 1s buffer
        except:
            pass
        
        return None
