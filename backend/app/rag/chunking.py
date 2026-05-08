from __future__ import annotations


def chunk_text(text: str, *, max_chars: int = 1200, overlap_chars: int = 150) -> list[str]:
    cleaned = "\n".join(line.rstrip() for line in text.splitlines()).strip()
    if not cleaned:
        return []

    paragraphs = [p.strip() for p in cleaned.split("\n\n") if p.strip()]
    chunks: list[str] = []

    buffer = ""
    for p in paragraphs:
        if not buffer:
            buffer = p
            continue
        if len(buffer) + 2 + len(p) <= max_chars:
            buffer = buffer + "\n\n" + p
        else:
            chunks.append(buffer)
            buffer = p

    if buffer:
        chunks.append(buffer)

    if overlap_chars <= 0 or len(chunks) <= 1:
        return chunks

    overlapped: list[str] = []
    prev_tail = ""
    for chunk in chunks:
        if prev_tail:
            overlapped.append(prev_tail + chunk)
        else:
            overlapped.append(chunk)
        prev_tail = chunk[-overlap_chars:]

    return overlapped
