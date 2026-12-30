"""
Prolog bridge: PySwip communication layer.
All logical inference remains in Prolog; this module only translates
data safely and dispatches queries.
"""
import os

# --- Locate SWI-Prolog on any machine ---
_SWI_CANDIDATES = [
    os.environ.get("SWI_HOME_DIR", ""),
    r"D:\swipl",
    r"C:\Program Files\swipl",
    r"C:\Program Files (x86)\swipl",
    "/usr/lib/swi-prolog",
    "/usr/local/lib/swi-prolog",
    "/opt/homebrew/opt/swi-prolog/lib/swipl",
]

for _cand in _SWI_CANDIDATES:
    if _cand and os.path.isdir(_cand):
        os.environ.setdefault("SWI_HOME_DIR", _cand)
        _dll = os.path.join(_cand, "bin", "libswipl.dll")
        if os.path.exists(_dll):
            os.environ.setdefault("LIBSWIPL_PATH", _dll)
        _bin = os.path.join(_cand, "bin")
        if os.path.isdir(_bin):
            os.environ["PATH"] = _bin + os.pathsep + os.environ.get("PATH", "")
        break
# ----------------------------------------

from pyswip import Prolog

PROLOG_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prolog'
)

_prolog = None


def init_prolog():
    """Load the single combined Prolog file."""
    global _prolog
    if _prolog is None:
        engine = Prolog()
        engine.consult(os.path.join(PROLOG_DIR, 'all_rules.pl'))
        _prolog = engine
    return _prolog


def get_prolog():
    return _prolog if _prolog is not None else init_prolog()


def escape_atom(text):
    if text is None:
        return 'unknown'
    return str(text).replace('\\', '\\\\').replace("'", "\\'")


def to_atom_list(tokens):
    if not tokens:
        return '[]'
    return '[' + ','.join(f"'{escape_atom(t)}'" for t in tokens) + ']'


def assert_verified_fact(subject, attribute, status):
    prolog = get_prolog()
    q = (f"assertz(verified_fact("
         f"'{escape_atom(subject.lower())}', "
         f"'{escape_atom(attribute.lower())}', "
         f"'{escape_atom(status.lower())}'))")
    list(prolog.query(q))


def clear_verified_facts():
    prolog = get_prolog()
    list(prolog.query("retractall(verified_fact(_,_,_))"))


def evaluate_news(language, tokens, source_domain, corroboration_count):
    prolog = get_prolog()
    tokens_str = to_atom_list(tokens)
    domain = escape_atom(source_domain.lower()) if source_domain else 'unknown'
    q = (f"evaluate_news({language}, {tokens_str}, '{domain}', "
         f"{int(corroboration_count)}, Verdict, Reasons)")
    try:
        results = list(prolog.query(q))
    except Exception as e:
        return {'verdict': 'suspicious', 'reasons': [f'Prolog error: {e}']}
    if not results:
        return {'verdict': 'suspicious', 'reasons': []}
    r = results[0]
    return {
        'verdict': str(r.get('Verdict', 'suspicious')),
        'reasons': [str(x) for x in r.get('Reasons', [])],
    }


def evaluate_hate(language, tokens):
    prolog = get_prolog()
    tokens_str = to_atom_list(tokens)
    q = f"evaluate_hate({language}, {tokens_str}, Masked, Severity, Reasons)"
    try:
        results = list(prolog.query(q))
    except Exception as e:
        return {'masked_tokens': tokens, 'severity': 'clean',
                'reasons': [f'Prolog error: {e}']}
    if not results:
        return {'masked_tokens': tokens, 'severity': 'clean', 'reasons': []}
    r = results[0]
    return {
        'masked_tokens': [str(x) for x in r.get('Masked', [])],
        'severity': str(r.get('Severity', 'clean')),
        'reasons': [str(x) for x in r.get('Reasons', [])],
    }