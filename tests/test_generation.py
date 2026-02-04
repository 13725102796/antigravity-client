import sys
import os
import time

# Ensure we can import the package
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from google_antigravity.client import Client

def test_generation():
    print("=== Testing Model Generation ===")
    
    print("Initializing Client...")
    try:
        client = Client()
    except Exception as e:
        print(f"Failed to initialize client: {e}")
        return

    models_to_try = [
        "gemini-3-pro-high", # Default
        "gemini-3-pro-low",
        "gemini-3-flash",
        "gemini-2.5-flash",
        "gemini-2.5-pro",
        "gemini-2.5-flash-thinking" # Try a thinking model too
    ]

    prompt = "Hello! Please reply with the word 'Confirmed' to verify connectivity."
    
    success = False
    
    for model in models_to_try:
        print(f"\n--------------------\nTesting Model: {model}")
        print(f"Sending Prompt: \"{prompt}\"")
        print("Response Stream:")
        
        try:
            # We need to manually handle the generator to catch errors during iteration
            stream = client.generate_content(prompt, model=model)
            has_content = False
            for chunk in stream:
                print(chunk, end="", flush=True)
                has_content = True
            
            if has_content:
                print("\n\n✅ Generation Successful!")
                success = True
                break # Stop after first success
            else:
                 print("\n⚠️  No content yielded (or 429 inside).")

        except Exception as e:
             print(f"\n❌ ERROR during generation: {e}")
        
        if not success:
            print(f"Model {model} failed. Waiting before next...")
            time.sleep(2) 

    if not success:
        print("\n❌ All models failed.")

if __name__ == "__main__":
    test_generation()
