from openai import OpenAI
from config.config import OPENAI_API_KEY, OPENAI_MODEL

_client = None


def get_client():
    global _client
    if _client is None:
        _client = OpenAI(api_key=OPENAI_API_KEY)
    return _client


def chat_completion(system_prompt: str, user_prompt: str) -> str:
    """
    Simple helper for chat completions.
    """
    client = get_client()
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.4,
    )
    return response.choices[0].message.content