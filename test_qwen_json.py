from utils.ai_client import generate

prompt = """
Return exactly 10 technology topics.

Return ONLY JSON.

Use this format:

[
  {"title":"Technology Topic 1","score":90},
  {"title":"Technology Topic 2","score":89},
  {"title":"Technology Topic 3","score":88},
  {"title":"Technology Topic 4","score":87},
  {"title":"Technology Topic 5","score":86},
  {"title":"Technology Topic 6","score":85},
  {"title":"Technology Topic 7","score":84},
  {"title":"Technology Topic 8","score":83},
  {"title":"Technology Topic 9","score":82},
  {"title":"Technology Topic 10","score":81}
]
"""

print("Testing Qwen JSON generation...")

result = generate(prompt)

print("\nQWEN RESULT:")
print(result)