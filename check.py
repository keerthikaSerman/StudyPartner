import config, sys, os
from groq import Groq

print("Python:", sys.executable)
print("Model:", config.GROQ_MODEL)
print("Custom base URL:", os.getenv("GROQ_BASE_URL"))
try:
    r = Groq(api_key=config.GROQ_API_KEY).chat.completions.create(
        model=config.GROQ_MODEL,
        messages=[{"role": "user", "content": "Say OK"}])
    print("Reply:", r.choices[0].message.content)
except Exception as e:
    print("Error:", type(e).__name__, e)
    print("Cause:", repr(e.__cause__))