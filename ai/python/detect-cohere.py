import os

# ruleid: detect-cohere
import cohere

# ok: detect-cohere
import requests

api_key = os.environ["COHERE_API_KEY"]

# ruleid: detect-cohere
client = cohere.ClientV2(api_key=api_key)

# ruleid: detect-cohere
legacy_client = cohere.Client(api_key)

# ruleid: detect-cohere
response = client.chat(
    model="command-r-plus",
    messages=[{"role": "user", "content": "What is the best French cheese?"}],
)

print(response)
