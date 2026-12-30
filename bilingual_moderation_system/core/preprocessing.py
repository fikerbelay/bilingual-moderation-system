"""Text preprocessing: whitespace + Amharic Fidel normalization + tokenization."""
import re

# Homophone Fidel normalization (all variants → canonical)
FIDEL_NORMALIZATION = {
    'ሐ': 'ሀ', 'ኀ': 'ሀ', 'ኻ': 'ሀ',
    'ሠ': 'ሰ',
    'ዐ': 'አ',
    'ፀ': 'ጸ',
}

TOKEN_REGEX = re.compile(r'[A-Za-z]+|[ሀ-ፚ]+|[0-9]+')


def normalize_amharic(text: str) -> str:
    if not text:
        return ''
    return ''.join(FIDEL_NORMALIZATION.get(c, c) for c in text)


def normalize_text(text):
    if not text:
        return ''
    from html import unescape
    text = unescape(text)
    text = re.sub(r'&[a-zA-Z]+;', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return normalize_amharic(text)


def tokenize(text: str) -> list:
    if not text:
        return []
    return TOKEN_REGEX.findall(text)


def preprocess(text: str) -> dict:
    original = text
    normalized = normalize_text(text)
    tokens = tokenize(normalized)
    return {
        'original': original,
        'normalized': normalized,
        'tokens': tokens,
        'token_count': len(tokens),
    }