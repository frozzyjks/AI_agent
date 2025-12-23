from typing import List

def visible_text_summary(elements: List[dict], max_chars: int = 3000) -> str:
    parts = []
    for e in elements:
        txt = e.get('text','').strip()
        if not txt:
            continue
        snippet = txt.replace('\n',' ').strip()
        if len(snippet) > 300:
            snippet = snippet[:300].rsplit(' ',1)[0] + '...'
        parts.append(f"<{e.get('tag','')}> {snippet} (xpath:{e.get('xpath')})")
        if sum(len(p) for p in parts) > max_chars:
            break
    return '\n'.join(parts)