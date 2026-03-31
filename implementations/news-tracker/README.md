# News Sentiment Tracker — CAD Proof of Concept

A self-learning news sentiment tracker that demonstrates all 6 layers of the Cognitive Architecture Design (CAD). Monitors public RSS feeds, scores sentiment, learns which sources are reliable, detects emerging patterns, and self-regulates when sources become unreliable.

## Cognitive Layers in Action

| Layer | What it does here |
|-------|------------------|
| **Sensory** | Reads RSS feeds, extracts articles, scores sentiment via TextBlob |
| **Episodic** | Tracks per-source accuracy, remembers past sentiment by topic |
| **Executive** | Ranks stories by significance (cross-source agreement + sentiment strength) |
| **Amygdala** | Suspends sources with high error rates, circuit-breaks on spam patterns |
| **Pattern Detection** | Detects sudden sentiment shifts, emerging topics, cross-source divergence |
| **Consolidation** | Weekly: prunes stale sources, promotes reliable ones, compresses history |

## Quick Start

```bash
pip install -r requirements.txt
python main.py                    # Run full cognitive loop
python main.py --dry-run          # Preview without saving state
python main.py --consolidate      # Run weekly consolidation
python main.py --status           # Show source health + recent patterns
```

## How It Works

1. **Sense**: Fetch latest articles from configured RSS feeds
2. **Remember**: Look up each source's reliability history
3. **Evaluate**: Score each article's significance (sentiment × source reliability × cross-source agreement)
4. **Gate**: Skip articles from suspended sources (amygdala)
5. **Detect**: Flag sentiment shifts > 2 standard deviations from source baseline
6. **Decide**: Rank significant articles, output top stories with reasoning
7. **Learn**: After 24h, check if flagged stories were picked up by other sources (validation)
8. **Consolidate**: Weekly review of source reliability, topic trends, prediction accuracy

## No External APIs Required

- RSS feeds are free and public
- Sentiment scoring via TextBlob (local, no API key)
- All state stored in local JSON files
- Zero credentials, zero secrets

## License

MIT
