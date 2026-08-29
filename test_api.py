from google import genai
from utils.config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

try:
    models = client.models.list()

    print("Available models:\n")

    for model in models:
        print(model.name)

except Exception as e:
    print(e)