import requests
import json
import os

# GitHub Actions se API key aayegi
API_KEY = os.getenv("GROQ_API_KEY")

url = "https://api.groq.com/openai/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {API_KEY}", 
    "Content-Type": "application/json"
}

prompt = "Generate 30 multiple-choice trivia questions for a YouTube video about USA History. Return ONLY a JSON array: [{\"question\": \"Who was the first US President?\", \"options\": [\"A) Abraham Lincoln\", \"B) George Washington\", \"C) Thomas Jefferson\"], \"answer\": \"B) George Washington\"}]"

data = {
    "model": "openai/gpt-oss-120b", 
    "messages": [{"role": "user", "content": prompt}]
}

response = requests.post(url, headers=headers, json=data)

if response.status_code == 200:
    result = response.json()
    if 'choices' in result and len(result['choices']) > 0:
        content = result['choices'][0]['message']['content']
        content = content.replace("```json", "").replace("```", "").strip()
        
        with open("quiz_data.json", "w", encoding="utf-8") as f:
            f.write(content)
        print("Mubarak ho! quiz_data.json ban gayi hai.")
    else:
        print("API ne choices nahi bheji. Response:", result)
else:
    print(f"API Error! Status Code: {response.status_code}")
    print("Error Details:", response.text)