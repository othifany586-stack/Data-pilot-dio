import json
import os
import requests
from dotenv import load_dotenv
from tools import TOOLS, execute_tool

load_dotenv()

def ask_data_pilot(df, question: str) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")
    if not api_key:
        return "Configure OPENROUTER_API_KEY no arquivo .env para usar o chat."
    messages = [
        {"role": "system", "content": (
            "Você é um assistente de vendas. Responda em português. "
            "Use ferramentas sempre que precisar de números. Não invente cálculos; "
            "explique os resultados retornados pelas ferramentas e use reais para valores monetários."
        )},
        {"role": "user", "content": question},
    ]
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8501",
        "X-Title": "Data Pilot",
    }
    for _ in range(4):
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json={"model": model, "messages": messages, "tools": TOOLS, "tool_choice": "auto"},
            timeout=60,
        )
        response.raise_for_status()
        message = response.json()["choices"][0]["message"]
        tool_calls = message.get("tool_calls") or []
        if not tool_calls:
            return message.get("content") or "Não consegui gerar uma resposta."
        messages.append(message)
        for call in tool_calls:
            name = call["function"]["name"]
            arguments = json.loads(call["function"].get("arguments") or "{}")
            result = execute_tool(df, name, arguments)
            messages.append({
                "role": "tool", "tool_call_id": call["id"], "name": name,
                "content": json.dumps(result, ensure_ascii=False),
            })
    return "Não foi possível concluir a consulta após várias chamadas de ferramenta."
