
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from backend.ai_service import AIService

def main():
    print("Initializing AI Service...")
    try:
        service = AIService()
        print(f"Service initialized with model: {service.model}")
        
        print("Testing model connection with a simple prompt...")
        response = service._call_model([{"role": "user", "content": "Say hello in one word."}])
        
        print("\n--- Model Response ---")
        print(response)
        print("---------------------")
        
        if "Error calling AI model" in response:
            print("FAILED: Model call returned an error.")
            sys.exit(1)
        else:
            print("SUCCESS: Model responded.")
            
    except Exception as e:
        print(f"FAILED: Exception occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
