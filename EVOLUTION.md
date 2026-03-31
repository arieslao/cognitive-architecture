# Evolution Log

Tracking how the cognitive architecture evolves through experimentation.

## 2026-03-30 — Genesis

### Context
Attempting to deliver actionable trading signals to subscribers. Signal quality audit revealed all models performing below coin-flip (17-21% WR). 10+ signal generation methods existed but were disconnected.

### Cognitive Insight
The signal pipeline was suffering from the same cognitive gaps as our AI collaboration:
- No sensory awareness (nobody noticed 0% WR in choppy regime for 10 days)
- No episodic memory (each signal generated in isolation, no learning from outcomes)
- No metacognition (confidence scores were inverted — higher confidence = worse results)
- No executive function (all signals treated equally regardless of quality)
- No amygdala (37 consecutive losses in choppy regime with no circuit breaker)

### What We Built
- **Atlas System** — structured reference files for instant codebase navigation
- **Session Summaries** — episodic memory for cross-session continuity
- **Current Priorities** — executive function for attention weighting
- **CSO v1** — first implementation of the full cognitive architecture:
  - Sensory layer (13 intelligence state engines)
  - Episodic memory (rolling method performance by regime)
  - Executive function (quality scoring + tier assignment)
  - Amygdala (circuit breaker + method suspension)
  - Gap detection (snapshot conditions when nothing qualifies)
  - Multi-asset paper trading (Alpaca + OANDA)

### Key Decision
Signal generators are **persistent** — the amygdala subscribes/unsubscribes, never stops them. This preserves data continuity and enables "what would have happened" analysis.

### What We Learned
- The brain analogy isn't just metaphor — each cognitive layer solves a real engineering problem
- "No signal" is the most important signal — it creates research datasets for building new methods
- Quality tiers (65/70/80%) force the system to earn trust before acting

### Open Questions
- Does the quality scoring formula need to be nonlinear?
- Will the CatBoost/XGBoost MoE meta-model outperform the rules-based scorer?
- How quickly does episodic memory adapt to regime shifts?
