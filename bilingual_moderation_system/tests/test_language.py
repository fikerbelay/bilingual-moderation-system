"""Language detection + normalization tests."""
from core.language_detector import detect_language
from core.preprocessing import normalize_amharic, tokenize, normalize_text


def test_english_detection():
    assert detect_language("Breaking news: earthquake today") == 'english'


def test_amharic_detection():
    assert detect_language("ዛሬ በአዲስ አበባ የተሰማ ወሬ") == 'amharic'


def test_empty_input():
    assert detect_language("") == 'unknown'
    assert detect_language("   ") == 'unknown'


def test_mixed_prefers_majority():
    assert detect_language("Hello world ዓለም") == 'english'
    assert detect_language("ዓለም ሰላም hello") == 'amharic'


def test_homophone_normalization():
    assert normalize_amharic("ሐሰት") == "ሀሰት"
    assert normalize_amharic("ዐለም") == "አለም"
    assert normalize_amharic("ፀሐይ") == "ጸሀይ"


def test_tokenization():
    toks = tokenize("Hello ዓለም 2024")
    assert len(toks) == 3