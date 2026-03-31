"""
Pattern Detection — Proactive Insight
=======================================
Detects sentiment shifts, emerging topics, and cross-source anomalies.
Instead of only noticing things when asked, this layer actively
monitors for things that are unusual or noteworthy.

Brain analogy: Pattern recognition cortex — "something is different"
"""

import logging
from typing import List, Dict
from collections import Counter, defaultdict

logger = logging.getLogger(__name__)


def detect_sentiment_shifts(articles: list, memory, threshold_std: float = 2.0) -> List[dict]:
    """
    Detect when a topic's sentiment has shifted significantly
    from its historical baseline.
    """
    shifts = []

    # Group articles by topic
    topic_sentiments = defaultdict(list)
    for article in articles:
        for topic in article.topics:
            topic_sentiments[topic].append(article.sentiment_polarity)

    for topic, sentiments in topic_sentiments.items():
        baseline = memory.get_topic_baseline(topic)

        if baseline["count"] < 10:  # Not enough history
            continue

        current_avg = sum(sentiments) / len(sentiments)
        deviation = abs(current_avg - baseline["avg"]) / max(baseline["std"], 0.01)

        if deviation >= threshold_std:
            direction = "positive" if current_avg > baseline["avg"] else "negative"
            shift = {
                "type": "sentiment_shift",
                "topic": topic,
                "direction": direction,
                "current_avg": round(current_avg, 4),
                "baseline_avg": round(baseline["avg"], 4),
                "deviation_std": round(deviation, 2),
                "articles_count": len(sentiments),
                "description": (
                    f"'{topic}' sentiment shifted {direction} by {deviation:.1f}σ "
                    f"(now {current_avg:+.3f} vs baseline {baseline['avg']:+.3f})"
                ),
            }
            shifts.append(shift)
            logger.info(f"Pattern: {shift['description']}")

    return shifts


def detect_emerging_topics(articles: list, threshold: int = 3) -> List[dict]:
    """
    Detect topics that appear across multiple sources — suggests
    something is breaking or trending.
    """
    topic_sources = defaultdict(set)
    topic_articles = defaultdict(list)

    for article in articles:
        for topic in article.topics:
            topic_sources[topic].add(article.source_id)
            topic_articles[topic].append(article.title)

    emerging = []
    for topic, sources in topic_sources.items():
        if len(sources) >= threshold:
            emerging.append({
                "type": "emerging_topic",
                "topic": topic,
                "source_count": len(sources),
                "sources": list(sources),
                "sample_headlines": topic_articles[topic][:3],
                "description": (
                    f"'{topic}' appearing across {len(sources)} sources: "
                    f"{', '.join(sorted(sources))}"
                ),
            })

    if emerging:
        emerging.sort(key=lambda x: x["source_count"], reverse=True)
        for e in emerging:
            logger.info(f"Pattern: {e['description']}")

    return emerging


def detect_source_divergence(articles: list) -> List[dict]:
    """
    Detect when sources disagree about the same topic — one is
    very positive while another is very negative. Suggests a
    controversial or contested narrative.
    """
    topic_source_sentiment = defaultdict(dict)

    for article in articles:
        for topic in article.topics:
            sid = article.source_id
            if sid not in topic_source_sentiment[topic]:
                topic_source_sentiment[topic][sid] = []
            topic_source_sentiment[topic][sid].append(article.sentiment_polarity)

    divergences = []
    for topic, sources in topic_source_sentiment.items():
        if len(sources) < 2:
            continue

        # Average sentiment per source for this topic
        source_avgs = {}
        for sid, sentiments in sources.items():
            source_avgs[sid] = sum(sentiments) / len(sentiments)

        # Check for divergence (max vs min > 0.5)
        if source_avgs:
            max_source = max(source_avgs, key=source_avgs.get)
            min_source = min(source_avgs, key=source_avgs.get)
            spread = source_avgs[max_source] - source_avgs[min_source]

            if spread > 0.5:
                divergences.append({
                    "type": "source_divergence",
                    "topic": topic,
                    "spread": round(spread, 4),
                    "positive_source": max_source,
                    "positive_sentiment": round(source_avgs[max_source], 4),
                    "negative_source": min_source,
                    "negative_sentiment": round(source_avgs[min_source], 4),
                    "description": (
                        f"'{topic}' divergence: {max_source} ({source_avgs[max_source]:+.3f}) "
                        f"vs {min_source} ({source_avgs[min_source]:+.3f}) — spread {spread:.3f}"
                    ),
                })

    if divergences:
        divergences.sort(key=lambda x: x["spread"], reverse=True)
        for d in divergences[:3]:
            logger.info(f"Pattern: {d['description']}")

    return divergences


def detect_all(articles: list, memory, config: dict) -> dict:
    """Run all pattern detection and return consolidated results."""
    shifts = detect_sentiment_shifts(
        articles, memory,
        threshold_std=config.get("sentiment_shift_std", 2.0)
    )

    emerging = detect_emerging_topics(
        articles,
        threshold=config.get("emerging_topic_threshold", 3)
    )

    divergences = detect_source_divergence(articles)

    total = len(shifts) + len(emerging) + len(divergences)
    logger.info(
        f"Patterns: {len(shifts)} shifts, {len(emerging)} emerging, "
        f"{len(divergences)} divergences ({total} total)"
    )

    return {
        "sentiment_shifts": shifts,
        "emerging_topics": emerging,
        "source_divergences": divergences,
        "total_patterns": total,
    }
