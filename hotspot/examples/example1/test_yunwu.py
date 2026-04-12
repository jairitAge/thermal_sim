import requests

url = "https://yunwu.ai/v1/chat/completions"
headers = {
    "Authorization": "Bearer sk-7mcRI0CyINeNTmd1EGmrGl50Q46fQBOCmaRdBN3gtOQnjjnh",
    "Content-Type": "application/json"
}
data = {
    "model": "gpt-4o-mini",
    "messages": [
        {"role": "user", "content": "Hello from HotSpot project!"}
    ]
}

resp = requests.post(url, headers=headers, json=data)
result = resp.json()

# 提取模型回复
print("=== GPT 回复 ===")
print(result["choices"][0]["message"]["content"])