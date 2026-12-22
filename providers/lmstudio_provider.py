
import os
from openai import OpenAI

from providers.base import BaseAIProvider


class LMStudioProvider(BaseAIProvider):

    provider_name = "lmstudio"

    def __init__(self, api_key=None):

        self.api_key = (
            api_key
            or os.getenv("LMSTUDIO_API_KEY")
            or "lm-studio"
        )

        self.base_url = os.getenv(
            "LMSTUDIO_BASE_URL",
            "http://host.docker.internal:1234/v1"
        )

        self.client = OpenAI(
            base_url=self.base_url,
            api_key=self.api_key,
            timeout=60,
            max_retries=0,
        )

    def generate_response(
        self,
        system_prompt,
        messages,
        model="qwen3.5-4b",
        temperature=0.7,
        max_tokens=500,
    ):

        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                *messages,
            ],
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False,
        )

        content = response.choices[0].message.content

        if not content or not content.strip():
            raise ValueError(
                "LM Studio returned an empty response."
            )

        return content.strip()
