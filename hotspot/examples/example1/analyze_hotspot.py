import requests
import json

# 1. 读取 HotSpot 输出文件
with open("steady.out", "r") as f:
    steady_data = f.read()
    
# 温度阈值（摄氏度）
TEMP_LIMIT = 70

# 2. GPT API 设置
url = "https://yunwu.ai/v1/chat/completions"
headers = {
    "Authorization": "Bearer sk-7mcRI0CyINeNTmd1EGmrGl50Q46fQBOCmaRdBN3gtOQnjjnh",
    "Content-Type": "application/json"
}
data = {
    "model": "gpt-4o-mini",
    "messages": [
        {"role": "user", "content": f"""
Here is HotSpot simulation output (temperature in Kelvin):

{steady_data}

Temperature requirement: all modules must be below {TEMP_LIMIT} °C.

Please return ONLY a JSON object with the following fields:
- hottest_module: the name of the module with the highest temperature
- temperature_C: its temperature in Celsius
- exceeds_limit: true/false, whether it exceeds {TEMP_LIMIT} °C
"""}
    ]
}

# 3. 发送请求
resp = requests.post(url, headers=headers, json=data)
result = resp.json()

# 4. 打印 GPT 的分析
try:
    content = result["choices"][0]["message"]["content"].strip()
    if "```" in content:
        content = content.replace("```json", "").replace("```", "").strip()
    analysis = json.loads(content)
    # 只打印 JSON（单行或多行都行）
    print(json.dumps(analysis))
except Exception as e:
    print(json.dumps({"error": str(e), "raw": result}))