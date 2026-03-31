"""
News Tracker — Configuration
==============================
RSS feeds, scoring thresholds, and cognitive layer settings.
"""

# ── RSS Feeds (Tech-focused) ────────────────────────────────────────
FEEDS = {
    "hackernews": {
        "url": "https://hnrss.org/frontpage",
        "label": "Hacker News",
        "category": "tech_community",
    },
    "techcrunch": {
        "url": "https://techcrunch.com/feed/",
        "label": "TechCrunch",
        "category": "tech_news",
    },
    "ars_technica": {
        "url": "https://feeds.arstechnica.com/arstechnica/index",
        "label": "Ars Technica",
        "category": "tech_deep",
    },
    "the_verge": {
        "url": "https://www.theverge.com/rss/index.xml",
        "label": "The Verge",
        "category": "tech_consumer",
    },
    "wired": {
        "url": "https://www.wired.com/feed/rss",
        "label": "Wired",
        "category": "tech_culture",
    },
    "mit_tech_review": {
        "url": "https://www.technologyreview.com/feed/",
        "label": "MIT Tech Review",
        "category": "tech_research",
    },
    "lobsters": {
        "url": "https://lobste.rs/rss",
        "label": "Lobsters",
        "category": "tech_community",
    },
    "dev_to": {
        "url": "https://dev.to/feed",
        "label": "DEV Community",
        "category": "developer",
    },
}

# ── Significance Scoring ─────────────────────────────────────────────
SCORING = {
    "sentiment_weight": 0.3,        # How much raw sentiment matters
    "source_reliability_weight": 0.4,  # How much source track record matters
    "cross_source_weight": 0.3,     # Bonus for multi-source coverage
    "min_significance": 0.4,        # Below this = noise
}

# ── Amygdala Thresholds ──────────────────────────────────────────────
AMYGDALA = {
    "min_reliability_for_trust": 0.3,   # Below this = suspend source
    "consecutive_error_limit": 5,        # 5 fetch failures = suspend
    "suspension_hours": 24,              # How long to suspend
    "spam_threshold": 50,                # More than 50 articles in 1 fetch = spam
}

# ── Pattern Detection ────────────────────────────────────────────────
PATTERNS = {
    "sentiment_shift_std": 2.0,     # Flag shifts > 2 std deviations from baseline
    "emerging_topic_threshold": 3,  # Topic in 3+ sources = emerging
    "min_history_for_baseline": 10, # Need 10+ data points for reliable baseline
}

# ── Consolidation ────────────────────────────────────────────────────
CONSOLIDATION = {
    "history_retention_days": 30,    # Keep 30 days of article history
    "min_articles_for_reliability": 5,  # Need 5+ articles to rate a source
    "prune_stale_topics_days": 7,   # Topics not seen in 7 days get pruned
}

# ── Paths ────────────────────────────────────────────────────────────
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
