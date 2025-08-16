"""
OpenAI API 客户端
"""

import logging
import os
from typing import Any

from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

logger = logging.getLogger(__name__)


class OpenAIClient:
    """OpenAI API 客户端"""

    def __init__(self, api_key: str | None = None, base_url: str | None = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL")

        if not self.api_key:
            raise ValueError("OpenAI API key is required")

        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

        logger.info("OpenAI client initialized")

    async def generate(
        self,
        prompt: str,
        model: str = "gpt-4",
        max_tokens: int = 1000,
        temperature: float = 0.7,
        **kwargs
    ) -> str:
        """生成文本"""
        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=temperature,
                **kwargs
            )

            content = response.choices[0].message.content
            logger.debug(f"Generated response: {content[:100]}...")

            return content

        except Exception as e:
            logger.error(f"Error generating text: {e}")
            raise

    async def generate_with_system_prompt(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str = "gpt-4",
        max_tokens: int = 1000,
        temperature: float = 0.7,
        **kwargs
    ) -> str:
        """使用系统提示词生成文本"""
        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=max_tokens,
                temperature=temperature,
                **kwargs
            )

            content = response.choices[0].message.content
            logger.debug(f"Generated response with system prompt: {content[:100]}...")

            return content

        except Exception as e:
            logger.error(f"Error generating text with system prompt: {e}")
            raise

    async def generate_stream(
        self,
        prompt: str,
        model: str = "gpt-4",
        max_tokens: int = 1000,
        temperature: float = 0.7,
        **kwargs
    ):
        """流式生成文本"""
        try:
            stream = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=temperature,
                stream=True,
                **kwargs
            )

            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error(f"Error in stream generation: {e}")
            raise

    async def embed(self, text: str, model: str = "text-embedding-ada-002") -> list:
        """生成文本嵌入"""
        try:
            response = await self.client.embeddings.create(
                model=model,
                input=text
            )

            embedding = response.data[0].embedding
            logger.debug(f"Generated embedding with {len(embedding)} dimensions")

            return embedding

        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise

    async def moderate(self, text: str) -> dict[str, Any]:
        """内容审核"""
        try:
            response = await self.client.moderations.create(
                input=text
            )

            result = response.results[0]
            moderation_result = {
                "flagged": result.flagged,
                "categories": result.categories.model_dump(),
                "category_scores": result.category_scores.model_dump()
            }

            logger.debug(f"Moderation result: {moderation_result}")

            return moderation_result

        except Exception as e:
            logger.error(f"Error in content moderation: {e}")
            raise
