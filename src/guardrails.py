from __future__ import annotations

import re


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()



def sanitize_user_text(text: str, max_chars: int) -> str:
    cleaned = text.replace("\x00", "")
    cleaned = normalize_whitespace(cleaned)
    if len(cleaned) > max_chars:
        cleaned = cleaned[:max_chars]
    return cleaned



def validate_input(text: str) -> tuple[bool, str]:
    if not text or len(text.strip()) < 200:
        return False, "Nội dung quá ngắn. Hãy nhập ít nhất khoảng 200 ký tự từ sách."

    alpha_ratio = sum(ch.isalpha() for ch in text) / max(len(text), 1)
    if alpha_ratio < 0.4:
        return False, "Nội dung đầu vào có vẻ chưa phải văn bản sách rõ ràng."

    return True, ""
