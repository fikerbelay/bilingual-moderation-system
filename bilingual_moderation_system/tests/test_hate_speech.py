"""Hate speech censorship tests (fixtures, not real verified records)."""
from core.preprocessing import preprocess


def test_english_offensive_word_present():
    text = "you idiot move fast"
    tokens = [t.lower() for t in preprocess(text)['tokens']]
    assert 'idiot' in tokens


def test_amharic_offensive_word_normalized():
    text = "ሐሰት ሰው"  # 'false person' — normalized to ሀሰት
    pre = preprocess(text)
    # Amharic Fidel ሐ normalized to ሀ
    assert 'ሀሰት' in pre['tokens']


def test_clean_text():
    text = "Today is a sunny day."
    tokens = [t.lower() for t in preprocess(text)['tokens']]
    assert 'sunny' in tokens
    assert 'idiot' not in tokens


def test_severe_phrase_tokenization():
    text = "exterminate the ethnic people"
    tokens = [t.lower() for t in preprocess(text)['tokens']]
    assert 'exterminate' in tokens
    assert 'ethnic' in tokens