"""
Consolidation — Sleep Processing
==================================
Periodic review that prunes stale data, strengthens reliable sources,
weakens unreliable ones, and compresses history. This is the system's
equivalent of sleep — processing accumulated experience.

Brain analogy: Sleep consolidation — Hippocampus → Cortex transfer,
memory pruning, pattern strengthening
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Dict

logger = logging.getLogger(__name__)


def consolidate(memory, config: dict) -> dict:
    """
    Run the full consolidation cycle. Call weekly (or on-demand).

    Returns report of what changed.
    """
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "sources_promoted": [],
        "sources_demoted": [],
        "sources_pruned": [],
        "topics_pruned": [],
        "history_compressed": False,
    }

    now = datetime.now(timezone.utc)
    retention_days = config.get("history_retention_days", 30)
    min_articles = config.get("min_articles_for_reliability", 5)
    stale_topic_days = config.get("prune_stale_topics_days", 7)

    # ── 1. Source Reliability Review ─────────────────────────────────
    for source_id, source in memory.state.get("sources", {}).items():
        total = source.get("total_articles", 0)
        reliability = source.get("reliability", 0.5)
        errors = source.get("consecutive_errors", 0)
        hist = source.get("sentiment_history", [])

        if total < min_articles:
            continue  # Not enough data to judge

        # Promote consistent sources (low variance, no errors)
        if len(hist) >= 20 and source.get("sentiment_std", 1.0) < 0.3 and errors == 0:
            if reliability < 0.8:
                old = reliability
                new = min(reliability + 0.05, 0.9)
                source["reliability"] = round(new, 4)
                report["sources_promoted"].append({
                    "source": source_id,
                    "old": old,
                    "new": new,
                    "reason": "consistent sentiment, no errors",
                })

        # Demote high-error sources
        if errors >= 3:
            old = reliability
            new = max(reliability - 0.1, 0.1)
            source["reliability"] = round(new, 4)
            report["sources_demoted"].append({
                "source": source_id,
                "old": old,
                "new": new,
                "reason": f"{errors} consecutive errors",
            })

        # Prune sources not seen in retention period
        last_seen = source.get("last_seen")
        if last_seen:
            try:
                last = datetime.fromisoformat(last_seen)
                if (now - last).days > retention_days:
                    report["sources_pruned"].append(source_id)
            except Exception:
                pass

    # Remove pruned sources
    for sid in report["sources_pruned"]:
        if sid in memory.state["sources"]:
            del memory.state["sources"][sid]
            logger.info(f"Consolidation: Pruned stale source {sid}")

    # ── 2. Topic Pruning ─────────────────────────────────────────────
    stale_cutoff = (now - timedelta(days=stale_topic_days)).isoformat()

    topics_to_remove = []
    for topic, data in memory.state.get("topics", {}).items():
        last_seen = data.get("last_seen", "")
        if last_seen and last_seen < stale_cutoff:
            topics_to_remove.append(topic)

    for topic in topics_to_remove:
        del memory.state["topics"][topic]
        report["topics_pruned"].append(topic)

    if topics_to_remove:
        logger.info(f"Consolidation: Pruned {len(topics_to_remove)} stale topics")

    # ── 3. History Compression ───────────────────────────────────────
    # Trim article history to retention window
    history = memory.state.get("article_history", [])
    if len(history) > 500:
        memory.state["article_history"] = history[-500:]
        report["history_compressed"] = True
        logger.info(f"Consolidation: Compressed article history from {len(history)} to 500")

    # Trim per-source sentiment histories
    for source in memory.state.get("sources", {}).values():
        hist = source.get("sentiment_history", [])
        if len(hist) > 50:
            source["sentiment_history"] = hist[-50:]

    # ── 4. Save ──────────────────────────────────────────────────────
    memory.save()

    # ── 5. Report ────────────────────────────────────────────────────
    logger.info(
        f"Consolidation complete: "
        f"{len(report['sources_promoted'])} promoted, "
        f"{len(report['sources_demoted'])} demoted, "
        f"{len(report['sources_pruned'])} sources pruned, "
        f"{len(report['topics_pruned'])} topics pruned"
    )

    return report