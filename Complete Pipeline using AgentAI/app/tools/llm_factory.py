"""
LLM factory — returns a ChatOpenAI or ChatGroq model based on env config.
"""
from __future__ import annotations

import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv(override=True)


@lru_cache(maxsize=1)
def get_llm():
    provider = os.getenv("LLM_PROVIDER", "groq").lower()

    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                'LLM_PROVIDER is "openai" but OPENAI_API_KEY is not set. '
                "Set it in your environment or .env file."
            )
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            api_key=api_key,
            temperature=0.2,
        )
    else:  # groq (default)
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                'LLM_PROVIDER is "groq" but GROQ_API_KEY is not set. '
                "Set it in your environment or .env file."
            )
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            api_key=api_key,
            temperature=0.2,
        )
