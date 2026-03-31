"""
Sensory Layer — Perception
===========================
Reads RSS feeds and scores sentiment. This is how the system
perceives the current state of the tech news landscape.

Brain analogy: Visual cortex + auditory processing
"""

import logging
import hashlib
from datetime import datetime, timezone
from typing import List, Dict, Optional
from dataclasses import dataclass, field, asdict

import feedparser
from textblob import TextBlob

logger = logging.getLogger(__name__)


@dataclass
class Article:
    """A single perceived article from the news landscape."""
    id: str                          # Hash of URL
    title: str
    url: str
    source_id: str
    source_label: str
    category: str
    published: str                   # ISO timestamp
    summary: str = ""
    sentiment_polarity: float = 0.0  # -1 (negative) to +1 (positive)
    sentiment_subjectivity: float = 0.0  # 0 (objective) to 1 (subjective)
    significance_score: float = 0.0  # Computed by executive layer
    topics: List[str] = field(default_factory=list)
    fetched_at: str = ""

    def to_dict(self):
        return asdict(self)


def _make_id(url: str) -> str:
    """Generate a stable ID from URL."""
    return hashlib.md5(url.encode()).hexdigest()[:12]


def _extract_topics(title: str, summary: str) -> List[str]:
    """Extract topic keywords from title and summary."""
    text = f"{title} {summary}".lower()
    # Simple keyword extraction — could be replaced with NLP
    tech_topics = {
        "ai": ["ai", "artificial intelligence", "machine learning", "llm", "gpt", "claude", "openai", "anthropic", "deep learning", "neural"],
        "crypto": ["crypto", "bitcoin", "ethereum", "blockchain", "web3", "nft"],
        "cloud": ["cloud", "aws", "azure", "gcp", "kubernetes", "docker", "serverless"],
        "security": ["security", "vulnerability", "hack", "breach", "ransomware", "zero-day", "exploit"],
        "mobile": ["iphone", "android", "ios", "mobile", "app store", "google play"],
        "startup": ["startup", "funding", "series a", "series b", "ipo", "valuation", "vc"],
        "open_source": ["open source", "github", "linux", "rust", "golang", "python"],
        "privacy": ["privacy", "gdpr", "surveillance", "encryption", "data protection"],
        "hardware": ["chip", "semiconductor", "nvidia", "amd", "intel", "apple silicon", "gpu"],
        "regulation": ["regulation", "antitrust", "ftc", "eu", "congress", "ban", "lawsuit"],
    }

    found = []
    for topic, keywords in tech_topics.items():
        if any(kw in text for kw in keywords):
            found.append(topic)
    return found


def score_sentiment(text: str) -> tuple:
    """Score sentiment of text using TextBlob. Returns (polarity, subjectivity)."""
    blob = TextBlob(text)
    return blob.sentiment.polarity, blob.sentiment.subjectivity


def fetch_feed(source_id: str, feed_config: dict) -> List[Article]:
    """Fetch and parse a single RSS feed. Returns list of Articles."""
    url = feed_config["url"]
    label = feed_config["label"]
    category = feed_config.get("category", "general")

    try:
        feed = feedparser.parse(url)

        if feed.bozo and not feed.entries:
            logger.warning(f"Feed error for {label}: {feed.bozo_exception}")
            return []

        articles = []
        now = datetime.now(timezone.utc).isoformat()

        for entry in feed.entries[:30]:  # Cap at 30 per feed
            title = entry.get("title", "")
            link = entry.get("link", "")
            summary = entry.get("summary", entry.get("description", ""))[:500]

            # Parse published date
            published = entry.get("published", entry.get("updated", now))
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                try:
                    published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc).isoformat()
                except Exception:
                    pass

            # Score sentiment
            text = f"{title}. {summary}"
            polarity, subjectivity = score_sentiment(text)

            # Extract topics
            topics = _extract_topics(title, summary)

            article = Article(
                id=_make_id(link),
                title=title,
                url=link,
                source_id=source_id,
                source_label=label,
                category=category,
                published=published,
                summary=summary[:200],
                sentiment_polarity=round(polarity, 4),
                sentiment_subjectivity=round(subjectivity, 4),
                topics=topics,
                fetched_at=now,
            )
            articles.append(article)

        logger.info(f"Sensory: {label} → {len(articles)} articles fetched")
        return articles

    except Exception as e:
        logger.error(f"Sensory: Failed to fetch {label}: {e}")
        return []


def perceive(feeds: dict) -> List[Article]:
    """
    Perceive the current tech news landscape.
    Fetches all configured feeds and returns unified article list.
    """
    all_articles = []
    errors = {}

    for source_id, feed_config in feeds.items():
        articles = fetch_feed(source_id, feed_config)
        if articles:
            all_articles.extend(articles)
        else:
            errors[source_id] = "fetch_failed"

    logger.info(
        f"Sensory: Perceived {len(all_articles)} articles from "
        f"{len(feeds) - len(errors)}/{len(feeds)} sources"
    )

    return all_articles, errors
