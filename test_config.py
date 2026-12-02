import os
from dotenv import load_dotenv

load_dotenv()

provider = os.getenv("LLM_PROVIDER")

if provider:
    print("Configuration loaded successfully!")
    print(f"LLM Provider: {provider}")
else:
    print("Configuration not found.")