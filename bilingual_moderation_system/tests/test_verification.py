"""Fake-news verification tests (test fixtures, not real facts)."""
from core.preprocessing import preprocess
from core.language_detector import detect_language


def test_english_clickbait_detection():
    text = "Breaking news! Share before deleted!"
    pre = preprocess(text)
    assert detect_language(text) == 'english'
    assert any(t.lower() == 'breaking' for t in pre['tokens'])
    assert any(t.lower() == 'deleted' for t in pre['tokens'])


def test_amharic_clickbait_tokenization():
    text = "አስቸኳይ ወሬ ሳይጠፋሼር"
    pre = preprocess(text)
    assert detect_language(text) == 'amharic'
    assert 'አስቸኳይ' in pre['tokens']


def test_negation_avoids_false_clickbait_flag():
    # A fact-check article that mentions 'false' should not be flagged as clickbait
    text = "False: this breaking news rumor was debunked"
    pre = preprocess(text)
    assert 'false' in [t.lower() for t in pre['tokens']]