# 🎯 Partner Product Intelligence

> A smart agent that identifies product gaps and frustrations and translates them into Partner co-innovation opportunities

## 🚀 Live Dashboard

**Deploy to Streamlit Cloud:** Connect this repo at [share.streamlit.io](https://share.streamlit.io)

## 📊 Key Metrics

| Metric | Value |
|--------|-------|
| **Total Feedback** | 881 |
| **🔥 High Priority** | 193 |
| **✅ Safe to Build** | 876 |
| **⚠️ Roadmap Overlap** | 5 |

## ✨ Features

- **🏆 AI Opportunity Scoring** - Scores 0-100 based on revenue, category, product area
- **✅ Safe to Build Indicators** - Cross-references against Shopify's roadmap
- **⚠️ Roadmap Conflicts** - Shows areas where Shopify is already building
- **📥 Export** - Download CSV/JSON with filters

## 🚀 Quick Start

```bash
# Install
pip install -r requirements.txt

# Run
streamlit run app.py

# Import your data
python scripts/import_all_reports.py
python scripts/ai_analyzer.py
```

## 📁 Project Structure

```
├── app.py                      # Streamlit dashboard
├── requirements.txt            # Dependencies
├── .streamlit/config.toml      # Theme
├── scripts/
│   ├── ai_analyzer.py          # AI scoring & roadmap check
│   └── import_all_reports.py   # Import SF reports
└── data/
    └── enriched_feedback.json  # Analyzed data
```

## 🔧 Adding Roadmap Items

Edit `scripts/ai_analyzer.py` and add to `SHOPIFY_ROADMAP`:

```python
SHOPIFY_ROADMAP = {
    "feature keyword": {
        "status": "in_progress",  # or "planned" or "shipped"
        "project": "Project Name",
        "eta": "Q2 2026"
    },
}
```

Then re-run: `python scripts/ai_analyzer.py`

---

*Hack Days Project - Partner Product Intelligence*
