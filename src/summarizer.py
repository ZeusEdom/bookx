from __future__ import annotations

from pathlib import Path
from typing import Iterable

from openai import OpenAI

from src.config import Settings



def _chunk_text(text: str, chunk_size: int = 4000) -> list[str]:
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end
    return chunks



def _read_system_prompt() -> str:
    prompt_path = Path("prompts/system_prompt.txt")
    return prompt_path.read_text(encoding="utf-8")



def _chat(client: OpenAI, model: str, system_prompt: str, user_prompt: str) -> str:
    response = client.chat.completions.create(
        model=model,
        temperature=0.2,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content or ""



def _summarize_chunks(
    client: OpenAI,
    model: str,
    system_prompt: str,
    chunks: Iterable[str],
    output_language: str,
    style: str,
    length: str,
) -> list[str]:
    partials: list[str] = []
    for idx, chunk in enumerate(chunks, start=1):
        user_prompt = f"""
Task: Summarize chunk {idx} of a book.
Language: {output_language}
Style: {style}
Length target: {length}

Book chunk:
{chunk}

Required output:
- 5 to 8 key bullets
- Main ideas only
- No hallucinated details
"""
        partials.append(_chat(client, model, system_prompt, user_prompt))
    return partials



def _reduce_summaries(
    client: OpenAI,
    model: str,
    system_prompt: str,
    partials: list[str],
    output_language: str,
    style: str,
    length: str,
) -> str:
    combined = "\n\n".join([f"Partial {i + 1}:\n{p}" for i, p in enumerate(partials)])

    final_prompt = f"""
You are given partial summaries from a book.
Create one coherent final summary.

Language: {output_language}
Style: {style}
Length target: {length}

Return format:
1) TL;DR (2-3 sentences)
2) Core ideas (bullets)
3) Actionable takeaways (numbered)
4) Memorable quotes or concepts (if present in source text; otherwise say not available)

Partials:
{combined}
"""
    return _chat(client, model, system_prompt, final_prompt)



def summarize_book(
    text: str,
    settings: Settings,
    output_language: str,
    style: str,
    length: str,
) -> str:
    client = OpenAI(api_key=settings.api_key, base_url=settings.base_url)
    system_prompt = _read_system_prompt()

    chunks = _chunk_text(text)
    if len(chunks) == 1:
        direct_prompt = f"""
Summarize the provided book text.
Language: {output_language}
Style: {style}
Length target: {length}

Return format:
1) TL;DR (2-3 sentences)
2) Core ideas (bullets)
3) Actionable takeaways (numbered)
4) Memorable quotes or concepts (if present in source text; otherwise say not available)

Text:
{text}
"""
        return _chat(client, settings.model, system_prompt, direct_prompt)

    partials = _summarize_chunks(
        client=client,
        model=settings.model,
        system_prompt=system_prompt,
        chunks=chunks,
        output_language=output_language,
        style=style,
        length=length,
    )
    return _reduce_summaries(
        client=client,
        model=settings.model,
        system_prompt=system_prompt,
        partials=partials,
        output_language=output_language,
        style=style,
        length=length,
    )
