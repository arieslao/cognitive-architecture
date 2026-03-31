"""
Episodic Memory — Learning from Experience
============================================
Tracks per-source reliability, sentiment history, and topic trends.
Remembers what happened before so the system can learn.

Brain analogy: Hippocampus — converting experiences into lasting memory
"""

import json
import os
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional
from collections import defaultdict

logger = logging.getLogger(__name__)


class EpisodicMemory:
    """Persistent memory of source behavior and topic history."""

    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.state_file = os.path.join(data_dir, "episodic_memory.json")
        self.state = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file) as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Episodic: Failed to load state: {e}")
        return {
            "sources": {},        # per-source reliability + history
            "topics": {},         # per-topic sentiment history
            "article_history": [], # recent article IDs (dedup)
            "last_updated": None,
        }

    def save(self):
        self.state["last_updated"] = datetime.now(timezone.utc).isoformat()
        with open(self.state_file, "w") as f:
            json.dump(self.state, f, indent=2, default=str)

    def get_source_reliability(self, source_id: str) -> dict:
        """Get reliability metrics for a source."""
        source = self.state["sources"].get(source_id, {})
        return {
            "reliability": source.get("reliability", 0.5),  # 0-1, starts neutral
            "total_articles": source.get("total_articles", 0),
            "avg_sentiment": source.get("avg_sentiment", 0.0),
            "sentiment_std": source.get("sentiment_std", 0.5),
            "consecutive_errors": source.get("consecutive_errors", 0),
            "last_seen": source.get("last_seen"),
            "suspended": source.get("suspended", False),
        }

    def record_fetch(self, source_id: str, articles: list, error: bool = False):
        """Record the results of fetching a source."""
        if source_id not in self.state["sources"]:
            self.state["sources"][source_id] = {
                "reliability": 0.5,
                "total_articles": 0,
                "avg_sentiment": 0.0,
                "sentiment_history": [],
                "consecutive_errors": 0,
                "last_seen": None,
                "suspended": False,
            }

        source = self.state["sources"][source_id]

        if error:
            source["consecutive_errors"] = source.get("consecutive_errors", 0) + 1
            return

        # Reset error counter on success
        source["consecutive_errors"] = 0
        source["last_seen"] = datetime.now(timezone.utc).isoformat()
        source["total_articles"] = source.get("total_articles", 0) + len(articles)

        # Update sentiment history (rolling window)
        for article in articles:
            source["sentiment_history"] = source.get("sentiment_history", [])
            source["sentiment_history"].append(article.sentiment_polarity)
            # Keep last 100
            source["sentiment_history"] = source["sentiment_history"][-100:]

        # Recompute stats
        hist = source["sentiment_history"]
        if hist:
            source["avg_sentiment"] = round(sum(hist) / len(hist), 4)
            if len(hist) > 1:
                mean = source["avg_sentiment"]
                variance = sum((x - mean) ** 2 for x in hist) / len(hist)
                source["sentiment_std"] = round(variance ** 0.5, 4)

    def record_topic(self, topic: str, sentiment: float, source_id: str):
        """Record a topic sighting with sentiment."""
        if topic not in self.state["topics"]:
            self.state["topics"][topic] = {
                "sentiment_history": [],
                "sources_seen": [],
                "first_seen": datetime.now(timezone.utc).isoformat(),
                "last_seen": None,
                "total_mentions": 0,
            }

        t = self.state["topics"][topic]
        t["sentiment_history"].append(round(sentiment, 4))
        t["sentiment_history"] = t["sentiment_history"][-50:]  # Keep last 50
        t["last_seen"] = datetime.now(timezone.utc).isoformat()
        t["total_mentions"] = t.get("total_mentions", 0) + 1

        if source_id not in t["sources_seen"]:
            t["sources_seen"].append(source_id)
            t["sources_seen"] = t["sources_seen"][-20:]  # Keep last 20 sources

    def get_topic_baseline(self, topic: str) -> dict:
        """Get baseline sentiment for a topic."""
        t = self.state["topics"].get(topic, {})
        hist = t.get("sentiment_history", [])
        if not hist:
            return {"avg": 0.0, "std": 0.5, "count": 0}

        avg = sum(hist) / len(hist)
        std = (sum((x - avg) ** 2 for x in hist) / len(hist)) ** 0.5 if len(hist) > 1 else 0.5

        return {
            "avg": round(avg, 4),
            "std": round(std, 4),
            "count": len(hist),
            "sources": len(t.get("sources_seen", [])),
        }

    def is_duplicate(self, article_id: str) -> bool:
        """Check if we've already processed this article."""
        return article_id in self.state.get("article_history", [])

    def record_article(self, article_id: str):
        """Mark an article as processed."""
        history = self.state.get("article_history", [])
        history.append(article_id)
        self.state["article_history"] = history[-1000:]  # Keep last 1000

    def update_source_reliability(self, source_id: str, delta: float):
        """Adjust source reliability. Called by consolidation layer."""
        if source_id in self.state["sources"]:
            current = self.state["sources"][source_id].get("reliability", 0.5)
            new_val = max(0.0, min(1.0, current + delta))
            self.state["sources"][source_id]["reliability"] = round(new_val, 4)
