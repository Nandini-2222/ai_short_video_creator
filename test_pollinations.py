import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("POLLINATIONS_API_KEY")

print("=" * 50)
print("POLLINATIONS IMAGE TEST")
print("=" * 50)

print("API KEY:", "SET" if api_key else "MISSING")

if not api_key:
    raise RuntimeError("POLLINATIONS_API_KEY is missing from .env")

url = (
    "https://gen.pollinations.ai/image/"
    "a%20cute%20green%20cartoon%20dinosaur%20running%20through%20a%20forest"
    "?model=flux&width=512&height=768"
)

headers = {
    "Authorization": f"Bearer {api_key}",
}

print("Generating image...")

try:
    response = requests.get(
        url,
        headers=headers,
        timeout=120,
    )

    print("HTTP:", response.status_code)
    print("Content-Type:", response.headers.get("content-type"))

    if response.status_code != 200:
        print("ERROR:")
        print(response.text[:3000])
        raise SystemExit(1)

    with open("pollinations_test.jpg", "wb") as f:
        f.write(response.content)

    print()
    print("SUCCESS!")
    print("Saved:", os.path.abspath("pollinations_test.jpg"))

except requests.RequestException as exc:
    print("REQUEST FAILED:")
    print(exc)