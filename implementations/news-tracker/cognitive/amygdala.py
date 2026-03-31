"""
Amygdala — Self-Preservation
==============================
Suspends unreliable sources, detects spam patterns, and implements
circuit breakers to prevent the system from acting on bad data.

Brain analogy: Amygdala — threat detection, fear response, self-protection
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


def evaluate_source_health(source_id: str, memory, thresholds: dict) -> dict:
    """
    Evaluate whether a source should be trusted.

    Returns:
        {trusted: bool, reason: str, action: str}
    """
    rel = memory.get_source_reliability(source_id)

    # Already suspended?
    if rel.get("suspended"):
        return {
            "trusted": False,
            "reason": "currently suspended",
            "action": "skip",
        }

    # Rule 1: Too many consecutive fetch errors
    if rel["consecutive_errors"] >= thresholds["consecutive_error_limit"]:
        return {
            "trusted": False,
            "reason": f"{rel['consecutive_errors']} consecutive fetch failures",
            "action": "suspend",
        }

    # Rule 2: Reliability score too low (only after enough data)
    if (rel["total_articles"] >= 20 and
            rel["reliability"] < thresholds["min_reliability_for_trust"]):
        return {
            "trusted": False,
            "reason": f"reliability {rel['reliability']:.2f} below threshold {thresholds['min_reliability_for_trust']}",
            "action": "suspend",
        }

    return {
        "trusted": True,
        "reason": "healthy",
        "action": "allow",
    }


def check_spam(articles: list, source_id: str, threshold: int) -> bool:
    """Check if a source returned suspiciously many articles (spam/bot pattern)."""
    count = len([a for a in articles if a.source_id == source_id])
    if count > threshold:
        logger.warning(
            f"Amygdala: SPAM detected — {source_id} returned {count} articles "
            f"(threshold={threshold})"
        )
        return True
    return False


def apply_suspension(source_id: str, reason: str, hours: int, memory):
    """Suspend a source for a period."""
    if source_id in memory.state["sources"]:
        memory.state["sources"][source_id]["suspended"] = True
        memory.state["sources"][source_id]["suspended_reason"] = reason
        memory.state["sources"][source_id]["suspended_until"] = (
            datetime.now(timezone.utc) + timedelta(hours=hours)
        ).isoformat()

        logger.warning(
            f"Amygdala: SUSPENDED {source_id} for {hours}h — {reason}"
        )


def check_expired_suspensions(memory):
    """Resume sources whose suspension has expired."""
    now = datetime.now(timezone.utc)
    resumed = []

    for source_id, source in memory.state.get("sources", {}).items():
        if not source.get("suspended"):
            continue

        until_str = source.get("suspended_until")
        if not until_str:
            continue

        try:
            until = datetime.fromisoformat(until_str)
            if now >= until:
                source["suspended"] = False
                source["suspended_reason"] = None
                source["suspended_until"] = None
                # Reset on probation — lower reliability slightly
                source["reliability"] = max(source.get("reliability", 0.5) - 0.1, 0.1)
                resumed.append(source_id)
        except Exception:
            continue

    if resumed:
        logger.info(f"Amygdala: Resumed {len(resumed)} sources: {resumed}")

    return resumed


def filter_articles(
    articles: list,
    memory,
    thresholds: dict,
) -> tuple:
    """
    Apply amygdala filtering to articles.
    Returns (trusted_articles, blocked_articles, suspensions)
    """
    # First, check for expired suspensions
    check_expired_suspensions(memory)

    trusted = []
    blocked = []
    suspensions = []

    # Check for spam per source
    source_counts = {}
    for a in articles:
        source_counts[a.source_id] = source_counts.get(a.source_id, 0) + 1

    for source_id, count in source_counts.items():
        if count > thresholds.get("spam_threshold", 20):
            apply_suspension(source_id, f"spam: {count} articles in single fetch",
                           thresholds.get("suspension_hours", 24), memory)
            suspensions.append(source_id)

    # Evaluate each source
    source_health = {}
    for article in articles:
        sid = article.source_id

        if sid not in source_health:
            source_health[sid] = evaluate_source_health(sid, memory, thresholds)

        health = source_health[sid]

        if health["trusted"]:
            trusted.append(article)
        else:
            blocked.append(article)
            if health["action"] == "suspend" and sid not in suspensions:
                apply_suspension(sid, health["reason"],
                               thresholds.get("suspension_hours", 24), memory)
                suspensions.append(sid)

    logger.info(
        f"Amygdala: {len(trusted)} trusted / {len(blocked)} blocked / "
        f"{len(suspensions)} suspensions"
    )

    return trusted, blocked, suspensions
