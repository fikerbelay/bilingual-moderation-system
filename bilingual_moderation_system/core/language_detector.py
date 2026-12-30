"""Language detection: English, Amharic, and Afaan Oromo (filtered out)."""
import re
import unicodedata

AMHARIC_START, AMHARIC_END = 0x1200, 0x137F

# Afaan Oromo markers — Latin script with distinctive vocabulary
OROMO_MARKERS = {
    'fi', 'kan', 'irraa', 'keessaa', 'waaee', 'yeroo', 'bara',
    'dhaabbata', 'mootummaa', 'uummata', 'biyyaa', 'oromiyaa', 'oromia',
    'aanaa', 'godinaa', 'haroo', 'ganda', 'magaalaa', 'tajaajila',
    'barreessaa', 'ogummaa', 'saboota', 'amantii', 'diinagdee',
    'siyaasaa', 'qaamaa', 'hundeessaa', 'fayyaa', 'barnoota', 'qonnaa',
    'daldalaa', 'deeggarsa', 'gargaarsa', 'mirkaneessuu', 'beekamtii',
    'dabalata', 'gaaffii', 'deebii', 'wangeela', 'seenaa', 'duraa',
    'booda', 'hanga', 'keessa', 'alatti', 'irratti', 'gidduu',
}

ENGLISH_COMMON = {
    'the', 'and', 'is', 'to', 'of', 'in', 'that', 'was', 'for', 'on',
    'are', 'with', 'as', 'by', 'at', 'this', 'have', 'from', 'or', 'an',
    'be', 'but', 'not', 'which', 'you', 'were', 'they', 'their', 'will',
    'would', 'there', 'been', 'has', 'more', 'when', 'who', 'what',
    'said', 'than', 'its', 'out', 'into', 'some', 'could', 'them',
    'other', 'about', 'after', 'also', 'new', 'over', 'year', 'years',
    'two', 'had', 'during', 'made', 'while', 'before', 'under', 'between',
}


def _looks_like_oromo(text):
    """Afaan Oromo uses Latin script but a distinctive vocabulary."""
    tokens = re.findall(r"[A-Za-z]+", text.lower())
    if not tokens:
        return False
    token_set = set(tokens)
    oromo_hits = len(token_set & OROMO_MARKERS)
    english_hits = len(token_set & ENGLISH_COMMON)
    if oromo_hits >= 3:
        return True
    if oromo_hits >= 2 and oromo_hits > english_hits:
        return True
    return False


def detect_language(text):
    """Return 'english', 'amharic', 'oromo', or 'unknown'."""
    if not text or not text.strip():
        return 'unknown'

    amharic = latin = 0
    for ch in text:
        if ch.isspace() or unicodedata.category(ch).startswith('P'):
            continue
        cp = ord(ch)
        if AMHARIC_START <= cp <= AMHARIC_END:
            amharic += 1
        elif ('A' <= ch <= 'Z') or ('a' <= ch <= 'z'):
            latin += 1

    if amharic == 0 and latin == 0:
        return 'unknown'
    if amharic > latin:
        return 'amharic'
    if _looks_like_oromo(text):
        return 'oromo'
    return 'english'