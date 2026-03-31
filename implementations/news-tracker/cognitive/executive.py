"""
Executive Function — Decision Making
======================================
Evaluates article significance using sentiment, source reliability,
and cross-source agreement. Ranks stories by importance.

Brain analogy: Prefrontal cortex — planning, prioritization, judgment
"""

import logging
from typing import List, Dict, Tuple
from collections import Counter

logger = logging.getLogger(__name__)


def compute_significance(
    article,
    source_reliability: dict,
    topic_baselines: Dict[str, dict],
    cross_source_topics: Dict[str, int],
    weights: dict,
) -> Tuple[float, str]:
    """
    Compute significance score for an article.

    Returns (score 0-1, reasoning string)
    """
    parts = []

    # 1. Sentiment strength (absolute value — both very positive and very negative are notable)
    sentiment_strength = abs(article.sentiment_polarity)
    sentiment_score = min(sentiment_strength * 2, 1.0)  # Scale: 0.5 polarity → 1.0 score
    parts.append(f"sentiment={sentiment_score:.2f}")

    # 2. Source reliability
    reliability = source_reliability.get("reliability", 0.5)
    parts.append(f"source_rel={reliability:.2f}")

    # 3. Cross-source agreement (topic appears in multiple sources)
    cross_score = 0.0
    for topic in article.topics:
        source_count = cross_source_topics.get(topic, 0)
        if source_count >= 3:
            cross_score = 1.0
            parts.append(f"cross_source({topic}={source_count})")
            break
        elif source_count >= 2:
            cross_score = max(cross_score, 0.6)

    if cross_score > 0 and not any("cross_source" in p for p in parts):
        parts.append(f"cross={cross_score:.2f}")

    # 4. Topic novelty bonus (sentiment deviates from baseline)
    novelty_bonus = 0.0
    for topic in article.topics:
        baseline = topic_baselines.get(topic, {})
        if baseline.get("count", 0) >= 5:
            avg = baseline["avg"]
            std = max(baseline["std"], 0.01)
            deviation = abs(article.sentiment_polarity - avg) / std
            if deviation > 2.0:
                novelty_bonus = 0.2
                parts.append(f"novelty({topic} dev={deviation:.1f}σ)")
                break

    # Weighted combination
    w = weights
    score = (
        sentiment_score * w.get("sentiment_weight", 0.3) +
        reliability * w.get("source_reliability_weight", 0.4) +
        cross_score * w.get("cross_source_weight", 0.3) +
        novelty_bonus
    )

    score = round(min(score, 1.0), 4)
    reasoning = f"sig={score:.3f} ({' + '.join(parts)})"

    return score, reasoning


def rank_articles(
    articles: list,
    memory,
    scoring_weights: dict,
    min_significance: float = 0.4,
) -> Tuple[List, List]:
    """
    Rank articles by significance. Returns (significant, noise).

    This is the executive function: deciding what matters.
    """
    # Build cross-source topic map
    topic_sources = {}  # topic → set of source_ids
    for article in articles:
        for topic in article.topics:
            if topic not in topic_sources:
                topic_sources[topic] = set()
            topic_sources[topic].add(article.source_id)

    cross_source_topics = {t: len(sources) for t, sources in topic_sources.items()}

    # Build topic baselines from episodic memory
    all_topics = set()
    for article in articles:
        all_topics.update(article.topics)
    topic_baselines = {t: memory.get_topic_baseline(t) for t in all_topics}

    # Score each article
    significant = []
    noise = []

    for article in articles:
        source_rel = memory.get_source_reliability(article.source_id)

        score, reasoning = compute_significance(
            article, source_rel, topic_baselines,
            cross_source_topics, scoring_weights,
        )

        article.significance_score = score

        if score >= min_significance:
            significant.append((article, reasoning))
        else:
            noise.append((article, reasoning))

    # Sort by significance (highest first)
    significant.sort(key=lambda x: x[0].significance_score, reverse=True)
    noise.sort(key=lambda x: x[0].significance_score, reverse=True)

    logger.info(
        f"Executive: {len(significant)} significant / {len(noise)} noise "
        f"(threshold={min_significance})"
    )

    # Log top topics
    if cross_source_topics:
        top_topics = sorted(cross_source_topics.items(), key=lambda x: x[1], reverse=True)[:5]
        logger.info(f"Executive: Top topics — {', '.join(f'{t}({n})' for t, n in top_topics)}")

    return significant, noise
