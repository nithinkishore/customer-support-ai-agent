
import os
from dotenv import load_dotenv
from groq import Groq

# Load API key from .env
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

client = Groq(api_key=api_key)

try:
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": "Introduce yourself as a customer support AI assistant."
            }
        ],
        temperature=0.3,
        max_tokens=150
    )

    print("\nGROQ CONNECTION SUCCESSFUL")
    print(response.choices[0].message.content)

except Exception as e:
    print("\nGROQ CONNECTION FAILED")
    print(type(e).__name__, str(e))
