from __future__ import annotations

import re


_RE_VK_LINK = re.compile(r"\[(?:[^\]|]+)\|([^\]]+)\]")
_RE_WS = re.compile(r"[ \t\r\f\v]+")
_RE_SENTENCE_SPLIT = re.compile(r"(?<=[.!?…])\s+")


def clean_vk_text(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    text = _RE_VK_LINK.sub(r"\1", text)
    text = text.replace("\u00a0", " ")
    text = _RE_WS.sub(" ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def smart_excerpt(text: str, *, max_chars: int = 240, max_sentences: int = 2) -> str:
    text = clean_vk_text(text)
    if not text:
        return ""
    if len(text) <= max_chars:
        return text

    sentences = _RE_SENTENCE_SPLIT.split(text)
    picked: list[str] = []
    total = 0
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        candidate_len = total + len(s) + (1 if picked else 0)
        if picked and candidate_len > max_chars:
            break
        picked.append(s)
        total = candidate_len
        if len(picked) >= max_sentences:
            break

    excerpt = " ".join(picked).strip()
    if excerpt and len(excerpt) <= max_chars:
        return excerpt

    truncated = text[: max_chars + 1].rstrip()
    if " " in truncated:
        truncated = truncated.rsplit(" ", 1)[0].rstrip()
    truncated = truncated.rstrip(".,!?:;…")
    return f"{truncated}…"

