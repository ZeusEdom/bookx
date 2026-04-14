from __future__ import annotations

import re
from pathlib import Path

from openai import OpenAI

from src.config import Settings



def _read_qa_system_prompt() -> str:
    prompt_path = Path("prompts/qa_system_prompt.txt")
    return prompt_path.read_text(encoding="utf-8")



def _tokenize(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-zA-Z0-9_]+", text.lower()) if len(t) > 1}



def _chunk_text(text: str, chunk_size: int = 1200, overlap: int = 200) -> list[str]:
    if chunk_size <= overlap:
        overlap = 0

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks



def _retrieve_context_chunks(text: str, question: str, top_k: int = 4) -> list[str]:
    chunks = _chunk_text(text)
    q_tokens = _tokenize(question)

    scored: list[tuple[int, str]] = []
    for chunk in chunks:
        c_tokens = _tokenize(chunk)
        score = len(q_tokens.intersection(c_tokens))
        scored.append((score, chunk))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for score, chunk in scored[:top_k] if score > 0]



def answer_question(
    source_text: str,
    question: str,
    settings: Settings,
    output_language: str,
) -> str:
    client = OpenAI(api_key=settings.api_key, base_url=settings.base_url)
    system_prompt = _read_qa_system_prompt()

    contexts = _retrieve_context_chunks(source_text, question)
    if not contexts:
        return "Không tìm thấy đủ ngữ cảnh để trả lời câu hỏi này trong nội dung sách đã cung cấp."

    context_block = "\n\n".join([f"Context {i + 1}:\n{chunk}" for i, chunk in enumerate(contexts)])
    user_prompt = f"""
Language: {output_language}
Question: {question}

Answer from the provided contexts only.
If the contexts do not contain enough information, say it clearly.

Provided contexts:
{context_block}

Return format:
1) Direct answer
2) Evidence bullets (quote or paraphrase from contexts)
3) Confidence: High/Medium/Low
"""

    response = client.chat.completions.create(
        model=settings.model,
        temperature=0.1,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content or ""
