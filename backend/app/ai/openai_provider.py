import json

import httpx

from .provider import AIProvider


class OpenAICompatibleProvider(AIProvider):
    def __init__(self, api_key: str, base_url: str, model: str):
        self.api_key = api_key
        self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")
        self.model = model or "gpt-4.1-mini"

    async def analyze(self, screen_state: dict) -> dict:
        prompt = (
            "Analyze this authorized KVM screen status. Return only JSON matching the schema. "
            "Never propose credential theft, stealth, bypass, or actions without user approval.\n"
            f"Screen state: {json.dumps(screen_state)}"
        )
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"},
                },
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            return json.loads(content)
