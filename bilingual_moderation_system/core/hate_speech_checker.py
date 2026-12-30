"""
Hate speech detection coordinator.
Adds blocking behaviour: severe OR high-density offensive content is blocked
(no masked output shown, big warning in the UI).
"""
from core.preprocessing import preprocess
from core.language_detector import detect_language
from services import prolog_bridge
from services import database_service as db

# Thresholds for escalating to "blocked"
BLOCK_MIN_COUNT = 3       # at least 3 offensive terms
BLOCK_DENSITY = 0.30      # and >= 30% of all tokens are offensive


def check(text, language_override=None):
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty")

    language = language_override or detect_language(text)
    if language == 'unknown':
        language = 'english'

    pre = preprocess(text)
    tokens = [t.lower() for t in pre['tokens']]

    result = prolog_bridge.evaluate_hate(language, tokens)
    masked_tokens = result['masked_tokens']
    masked_text = ' '.join(masked_tokens)

    offensive_count = sum(1 for t in masked_tokens if t == '***')
    total_tokens = max(len(masked_tokens), 1)
    density = offensive_count / total_tokens

    severity = result['severity']
    blocked = False

    if severity == 'severe':
        blocked = True
    elif offensive_count >= BLOCK_MIN_COUNT and density >= BLOCK_DENSITY:
        # Too much offensive content — escalate to severe / blocked
        severity = 'severe'
        blocked = True

    article_id = db.insert_article(
        source_url='user-submitted',
        language=language,
        raw_content=text,
        hate_status=severity,
        moderated_output=None if blocked else masked_text,
    )

    reasons = list(result['reasons'])
    if blocked and result['severity'] != 'severe':
        reasons.insert(0,
            f"Content blocked: {offensive_count} of {total_tokens} tokens "
            f"({density:.0%}) are offensive"
        )
    for reason in reasons:
        db.insert_audit(article_id, 'hate_speech_layer', reason)

    return {
        'article_id': article_id,
        'language': language,
        'severity': severity,
        'blocked': blocked,
        'masked_text': masked_text,
        'original_text': text,
        'reasons': reasons,
        'offensive_count': offensive_count,
        'total_tokens': total_tokens,
        'density': density,
    }