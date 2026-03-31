#!/usr/bin/env python3
"""
News Sentiment Tracker — Cognitive Architecture Proof of Concept
=================================================================
A self-learning tech news tracker that demonstrates all 6 layers
of the Cognitive Architecture Design (CAD).

Usage:
    python main.py                    # Full cognitive loop
    python main.py --dry-run          # Preview without saving state
    python main.py --consolidate      # Weekly consolidation
    python main.py --status           # Source health + patterns
"""

import json
import os
import sys
import logging
import argparse
from datetime import datetime, timezone

from config import FEEDS, SCORING, AMYGDALA, PATTERNS, CONSOLIDATION, DATA_DIR, OUTPUT_DIR
from cognitive.sensory import perceive
from cognitive.episodic import EpisodicMemory
from cognitive.executive import rank_articles
from cognitive.amygdala import filter_articles
from cognitive.patterns import detect_all
from cognitive.consolidation import consolidate

logger = logging.getLogger("news-tracker")


def run(dry_run: bool = False):
    """
    Full cognitive loop:
    1. Sense  — Fetch feeds, score sentiment
    2. Remember — Load episodic memory, check duplicates
    3. Gate   — Amygdala filters unreliable sources
    4. Evaluate — Executive ranks by significance
    5. Detect — Pattern recognition finds anomalies
    6. Learn  — Update memory with new observations
    7. Output — Report significant stories + patterns
    """
    logger.info("=" * 60)
    logger.info("COGNITIVE LOOP START")
    logger.info("=" * 60)

    # Initialize episodic memory
    memory = EpisodicMemory(DATA_DIR)

    # ── 1. SENSORY: Perceive the news landscape ─────────────────────
    logger.info("\n[1/6] SENSORY — Perceiving news landscape...")
    articles, fetch_errors = perceive(FEEDS)

    # Record fetch results in memory
    for source_id in FEEDS:
        source_articles = [a for a in articles if a.source_id == source_id]
        error = source_id in fetch_errors
        memory.record_fetch(source_id, source_articles, error=error)

    if not articles:
        logger.warning("No articles fetched from any source. Exiting.")
        return

    # ── 2. EPISODIC: Filter duplicates ───────────────────────────────
    logger.info("\n[2/6] EPISODIC — Filtering duplicates...")
    new_articles = []
    dupes = 0
    for article in articles:
        if memory.is_duplicate(article.id):
            dupes += 1
        else:
            new_articles.append(article)
            memory.record_article(article.id)
    logger.info(f"Episodic: {len(new_articles)} new / {dupes} duplicates")

    if not new_articles:
        logger.info("All articles are duplicates. Nothing new to process.")
        if not dry_run:
            memory.save()
        return

    # ── 3. AMYGDALA: Gate unreliable sources ─────────────────────────
    logger.info("\n[3/6] AMYGDALA — Filtering unreliable sources...")
    trusted, blocked, suspensions = filter_articles(new_articles, memory, AMYGDALA)

    # ── 4. EXECUTIVE: Rank by significance ───────────────────────────
    logger.info("\n[4/6] EXECUTIVE — Ranking by significance...")

    # Record topics in memory before ranking
    for article in trusted:
        for topic in article.topics:
            memory.record_topic(topic, article.sentiment_polarity, article.source_id)

    significant, noise = rank_articles(
        trusted, memory, SCORING,
        min_significance=SCORING.get("min_significance", 0.4),
    )

    # ── 5. PATTERN DETECTION: Find anomalies ─────────────────────────
    logger.info("\n[5/6] PATTERNS — Detecting anomalies...")
    patterns = detect_all(trusted, memory, PATTERNS)

    # ── 6. OUTPUT: Report ────────────────────────────────────────────
    logger.info("\n[6/6] OUTPUT — Generating report...")
    report = generate_report(significant, noise, blocked, patterns, memory)

    # Save state
    if not dry_run:
        memory.save()
        save_report(report)
        logger.info(f"State saved to {DATA_DIR}")
    else:
        logger.info("[DRY RUN] State not saved")

    # Print summary
    print_summary(report)

    logger.info("\nCOGNITIVE LOOP COMPLETE")
    return report


def generate_report(significant, noise, blocked, patterns, memory) -> dict:
    """Build the output report."""
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "significant_stories": len(significant),
            "noise_filtered": len(noise),
            "blocked_by_amygdala": len(blocked),
            "patterns_detected": patterns["total_patterns"],
        },
        "top_stories": [
            {
                "title": article.title,
                "url": article.url,
                "source": article.source_label,
                "sentiment": round(article.sentiment_polarity, 3),
                "significance": round(article.significance_score, 3),
                "topics": article.topics,
                "reasoning": reasoning,
            }
            for article, reasoning in significant[:10]
        ],
        "patterns": {
            "sentiment_shifts": patterns["sentiment_shifts"],
            "emerging_topics": [
                {"topic": e["topic"], "sources": e["source_count"], "headlines": e["sample_headlines"]}
                for e in patterns["emerging_topics"]
            ],
            "divergences": [
                {"topic": d["topic"], "spread": d["spread"], "description": d["description"]}
                for d in patterns["source_divergences"][:3]
            ],
        },
        "source_health": {
            sid: memory.get_source_reliability(sid)
            for sid in memory.state.get("sources", {})
        },
    }


def save_report(report: dict):
    """Save report to output directory."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    filepath = os.path.join(OUTPUT_DIR, f"report-{today}.json")
    with open(filepath, "w") as f:
        json.dump(report, f, indent=2, default=str)
    logger.info(f"Report saved to {filepath}")


def print_summary(report: dict):
    """Print human-readable summary to stdout."""
    s = report["summary"]
    print(f"\n{'='*60}")
    print(f"  NEWS TRACKER — Cognitive Architecture Report")
    print(f"{'='*60}")
    print(f"  Significant stories: {s['significant_stories']}")
    print(f"  Noise filtered:      {s['noise_filtered']}")
    print(f"  Blocked (amygdala):  {s['blocked_by_amygdala']}")
    print(f"  Patterns detected:   {s['patterns_detected']}")

    if report["top_stories"]:
        print(f"\n  TOP STORIES:")
        for i, story in enumerate(report["top_stories"][:5], 1):
            sentiment_icon = "+" if story["sentiment"] > 0 else "-" if story["sentiment"] < 0 else "~"
            topics_str = ", ".join(story["topics"][:3]) if story["topics"] else "general"
            print(f"  {i}. [{sentiment_icon}{abs(story['sentiment']):.2f}] {story['title'][:70]}")
            print(f"     {story['source']} | {topics_str} | sig={story['significance']:.3f}")

    patterns = report["patterns"]
    if patterns["emerging_topics"]:
        print(f"\n  EMERGING TOPICS:")
        for e in patterns["emerging_topics"][:3]:
            print(f"  - {e['topic']} (across {e['sources']} sources)")

    if patterns["sentiment_shifts"]:
        print(f"\n  SENTIMENT SHIFTS:")
        for s in patterns["sentiment_shifts"][:3]:
            print(f"  - {s['description']}")

    if patterns["divergences"]:
        print(f"\n  SOURCE DIVERGENCES:")
        for d in patterns["divergences"][:2]:
            print(f"  - {d['description']}")

    print(f"\n  Source Health:")
    for sid, health in sorted(report.get("source_health", {}).items()):
        status = "SUSPENDED" if health.get("suspended") else f"rel={health.get('reliability', 0):.2f}"
        articles = health.get("total_articles", 0)
        print(f"    {sid:<20} {status:<15} ({articles} articles)")

    print(f"{'='*60}\n")


def show_status(memory: EpisodicMemory):
    """Show current system status."""
    print(f"\n{'='*60}")
    print(f"  NEWS TRACKER STATUS")
    print(f"{'='*60}")

    print(f"\n  Sources:")
    for sid, source in sorted(memory.state.get("sources", {}).items()):
        rel = source.get("reliability", 0.5)
        total = source.get("total_articles", 0)
        errors = source.get("consecutive_errors", 0)
        suspended = source.get("suspended", False)
        status = "SUSPENDED" if suspended else "active"
        print(f"    {sid:<20} rel={rel:.2f} articles={total:>4} errors={errors} [{status}]")

    print(f"\n  Topics tracked: {len(memory.state.get('topics', {}))}")
    print(f"  Articles in history: {len(memory.state.get('article_history', []))}")
    print(f"  Last updated: {memory.state.get('last_updated', 'never')}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    parser = argparse.ArgumentParser(description="News Sentiment Tracker — CAD Demo")
    parser.add_argument("--dry-run", action="store_true", help="Preview without saving")
    parser.add_argument("--consolidate", action="store_true", help="Run weekly consolidation")
    parser.add_argument("--status", action="store_true", help="Show system status")
    args = parser.parse_args()

    if args.status:
        mem = EpisodicMemory(DATA_DIR)
        show_status(mem)
    elif args.consolidate:
        mem = EpisodicMemory(DATA_DIR)
        report = consolidate(mem, CONSOLIDATION)
        print(json.dumps(report, indent=2, default=str))
    else:
        run(dry_run=args.dry_run)
