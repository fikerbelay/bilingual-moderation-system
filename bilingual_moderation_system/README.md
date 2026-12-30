# Bilingual Fake News Identification and Hate Speech Moderation System

A logic-based expert system for English and Amharic content moderation.
Uses Python, SWI-Prolog, SQLite, and Streamlit.

**Course:** Introduction to Artificial Intelligence
**Course project:** Bilingual Fake News Identification and Hate Speech Moderation System

---

## What it does

- Ingests English and Amharic headlines from BBC, Reuters (via Google News),
  ENA, and Addis Standard via RSS.
- Detects the language of incoming text (English / Amharic / Afaan Oromo).
- Normalizes Amharic Fidel character variants before rule evaluation.
- Runs a four-layer fake-news check in SWI-Prolog:
  1. Factual contradiction against manually verified facts
  2. Cross-source corroboration from stored articles
  3. Source-credibility check against trusted domains
  4. Linguistic / clickbait indicators (with negation suppression)
- Detects and censors hate speech (masks slurs, blocks severe content).
- Provides a Streamlit interface with a dashboard, verification page,
  hate-speech page, news desk, and history.
- Every verdict is explainable — reasons come from Prolog rules and are
  shown in a modal report alongside the highlighted phrases that triggered
  them.

---

## Requirements

### Software you must install first

| Software | Minimum | Tested |
|---|---|---|
| Python | 3.10 | 3.13 |
| SWI-Prolog | 9.x | 11.0.4 |

**SWI-Prolog is not a Python package** — it must be installed separately
from https://www.swi-prolog.org/Download.html

> Important: SWI-Prolog **8.0.x does not work** with PySwip 0.3.3.
> Use 9.x or newer.

### Python packages

Listed in `requirements.txt`:

```
streamlit==1.69.0
pyswip==0.3.3
feedparser==6.0.14
```

---

## Installation

### 1. Install SWI-Prolog

- **Windows:** download the MSI installer from
  https://www.swi-prolog.org/Download.html and run it. Default path is
  `C:\Program Files\swipl`. Tick **"Add SWI-Prolog to PATH"** when offered.
- **macOS:** `brew install swi-prolog`
- **Linux (Debian/Ubuntu):** `sudo apt install swi-prolog`

Verify the install:

```
swipl --version
```

You should see something like `SWI-Prolog version 9.x.x` or `11.x.x`.

### 2. Get the project

```
git clone <repository-url>
cd bilingual_moderation_system
```

### 3. Create a virtual environment and install Python dependencies

**Windows:**

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux:**

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Verify PySwip can reach SWI-Prolog

```
python -c "from services.prolog_bridge import init_prolog; init_prolog(); print('OK')"
```

If this prints `OK`, PySwip is working and you can proceed.

If it raises `SwiPrologNotFoundError`, SWI-Prolog is not on the PATH that
Python sees. The bridge auto-detects common install locations
(`D:\swipl`, `C:\Program Files\swipl`, `/usr/lib/swi-prolog`,
`/usr/local/lib/swi-prolog`, `/opt/homebrew/opt/swi-prolog/lib/swipl`).
If your install is elsewhere, set the environment variable yourself:

```
# Windows
set SWI_HOME_DIR=C:\path\to\swipl

# macOS / Linux
export SWI_HOME_DIR=/path/to/swipl
```

---

## Running the application

```
streamlit run app.py
```

The browser opens at http://localhost:8501

### First-run flow

1. **Dashboard** appears. If the database is empty, a banner shows a
   **"Fetch news via RSS"** button.
2. Click it. The system fetches ~55–65 articles from BBC, Reuters
   (via Google News), ENA, and Addis Standard. Per-source counts are shown.
3. Go to **News desk** and click **"Analyse all stories"**. Each card gets
   a Fake-news badge and a Hate-speech badge.
4. Click **"View analysis"** on any card to see the highlighted article
   and the reasons behind the verdict.
5. Click **"Verify this story"** to jump to the Verify page with the URL
   and text pre-filled.
6. From the Verify modal, click **"Run hate-speech check on this text"**
   to jump to the Hate Speech page with the same text loaded.

### Optional: run ingestion from the terminal

```
python -m ingestion.pipeline
```

### Optional: run the test suite

```
pip install pytest
pytest tests/
```

---

## How the project is structured

```
bilingual_moderation_system/
├── app.py                  Main entry point
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/config.toml  Dark theme configuration
├── assets/style.css        Custom styling
├── core/                   Language detection, preprocessing, analysis
├── services/               Database, Prolog bridge, moderation orchestration
├── ingestion/              RSS fetching, pipeline, manual fact helper
├── ui/                     Streamlit pages + shared theme helpers
├── prolog/all_rules.pl     Combined knowledge base + rules + entry predicates
├── database/               Schema and DB init (the .db file is not committed)
├── tests/                  Minimal fixture tests
└── docs/                   Project documentation (Word file)
```

---

## Known limitations (for honest reference)

- **Verified facts are entered manually.** No automatic extraction from RSS
  articles — `ingestion/fact_extractor.py` provides a manual helper only.
- **Afaan Oromo is detected but not moderated.** Oromo content is filtered
  out during ingestion and the Verify/Hate pages show a warning.
- **Source credibility** is a trusted-domain allowlist, not a historical
  reputation model.
- **Corroboration** uses token-overlap matching, not semantic similarity.
  Paraphrased claims may score low even if a supporting article exists.
- **Reuters** is fetched through a Google News RSS query because Reuters'
  public RSS was discontinued. The stored URL is a Google News redirect.
- **No measured accuracy** is reported — the current project has no labeled
  evaluation dataset. See the documentation's Section 4.3 for a future
  evaluation plan.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `SwiPrologNotFoundError` | Install SWI-Prolog 9.x or newer; make sure `swipl --version` works in a new terminal |
| `streamlit: command not found` | Activate the venv: `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` |
| Dashboard shows "empty database" | Click **Fetch news via RSS** on the dashboard or News desk |
| News cards have "Not analysed" badges | Go to News desk → **Analyse all stories** |
| `No module named pyswip` | `pip install -r requirements.txt` in the active venv |
| Port 8501 already in use | `streamlit run app.py --server.port 8502` |
| No articles appear after fetch | Check your internet connection; RSS feeds may be temporarily unavailable. Try again. |

---

## Documentation

The full project documentation (Word) is in `docs/`.