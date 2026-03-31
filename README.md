# Cognitive Architecture for AI Assistants

A living experiment in building brain-inspired cognitive infrastructure for AI systems. This project explores how mapping human cognitive processes — memory, perception, learning, and self-regulation — onto AI assistant architectures can create more capable, continuous, and self-improving systems.

## The Problem

AI assistants today are stateless. Every conversation starts from zero — no memory of past experiences, no awareness of what happened between sessions, no ability to learn from outcomes. They're powerful but amnesiac.

## The Hypothesis

By implementing cognitive layers inspired by the human brain, we can build AI systems that:
- **Remember** across sessions (not just facts, but experiences)
- **Perceive** their environment between conversations
- **Learn** from the outcomes of their decisions
- **Self-regulate** to avoid repeated failures
- **Improve** over time through feedback loops

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│              EXECUTIVE FUNCTION                          │
│   Priorities, planning, attention weighting              │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  WORKING MEMORY          LONG-TERM MEMORY                │
│  (Context Window)        ┌──────────────────┐            │
│                          │ Declarative       │ Atlas      │
│                          │ (facts, paths)    │            │
│                          ├──────────────────┤            │
│                          │ Episodic          │ Sessions   │
│                          │ (experiences)     │            │
│                          ├──────────────────┤            │
│                          │ Procedural        │ Runbooks   │
│                          │ (learned skills)  │            │
│                          └──────────────────┘            │
│                                                          │
├─────────────────────────────────────────────────────────┤
│  SENSORY AWARENESS          PATTERN DETECTION            │
│  (situation reports)         (anomaly detection)          │
├─────────────────────────────────────────────────────────┤
│  AMYGDALA                   CONSOLIDATION                │
│  (risk gating,              (weekly review,               │
│   circuit breakers)          prune, strengthen)           │
└─────────────────────────────────────────────────────────┘
```

## Cognitive Layers

### 1. Declarative Memory (Atlas System)
Structured reference files that map physical locations, data flows, and measured state. Eliminates the "scavenger hunt" that starts every new conversation.

**Implementation:** Markdown files with tables, paths, line references. Read on demand.

### 2. Episodic Memory (Session Summaries)
Narrative records of what happened in each session — not just facts, but what surprised us, what the emotional context was, and what changed.

**Implementation:** Per-session markdown files + semantic search via vector DB.

### 3. Executive Function (Current Priorities)
A ranked list of what matters NOW, read at the start of every conversation. Provides the urgency weighting that AI assistants otherwise lack.

**Implementation:** A single file, updated at the end of every session that shifts priorities.

### 4. Sensory Awareness (Situation Reports)
Between conversations, automated scripts generate reports on system state. When the AI wakes up, it reads these first — arriving already oriented.

**Implementation:** Cron jobs that generate JSON reports; AI reads them at conversation start.

### 5. Amygdala (Risk Gating)
Self-preservation instincts: circuit breakers that prevent the system from acting in environments where it consistently fails.

**Implementation:** Rules-based gates + rolling performance monitoring + auto-suspension.

### 6. Pattern Recognition (Proactive Detection)
Instead of only noticing things when asked, the system continuously monitors for anomalies and degradation.

**Implementation:** Automated analysis crons that flag issues before humans discover them.

### 7. Consolidation (Sleep)
Periodic processing that prunes stale memories, merges related findings, and strengthens important connections.

**Implementation:** Weekly review job that audits and updates the memory system.

## First Implementation: CSO (Cognitive Signal Orchestrator)

The first real-world test of this architecture is a financial signal orchestrator that:
- **Perceives** market conditions via 13 intelligence state engines (sensory layer)
- **Remembers** which signal methods work in which market regimes (episodic memory)
- **Decides** which signals to act on using quality scoring (executive function)
- **Self-regulates** by suspending methods that underperform (amygdala)
- **Captures gaps** when no signal qualifies, creating research datasets (pattern recognition)
- **Learns** via a meta-model trained on graded decision outcomes (consolidation)

See [`implementations/cso/`](implementations/cso/) for the full implementation.

## Project Structure

```
cognitive-architecture/
├── README.md                    # This file
├── DESIGN.md                    # Full architecture design document
├── EVOLUTION.md                 # Changelog of architectural decisions
├── layers/                      # Per-layer design docs
│   ├── declarative-memory.md
│   ├── episodic-memory.md
│   ├── executive-function.md
│   ├── sensory-awareness.md
│   ├── amygdala.md
│   ├── pattern-recognition.md
│   └── consolidation.md
├── implementations/             # Real-world implementations
│   └── cso/                     # Cognitive Signal Orchestrator
│       ├── README.md
│       └── *.py
└── experiments/                 # Evaluation results and learnings
    └── 2026-03-30-cso-v1.md
```

## Origin

This architecture emerged from a collaborative exploration between a human (Aries) and an AI (Claude) while trying to solve a practical problem: delivering reliable trading signals. The signal quality problem led to a signal orchestration design, which led to the realization that the orchestrator needed the same cognitive capabilities the AI-human collaboration was missing. The architecture is both the solution and the framework for improving the collaboration itself.

## Status

**Active experiment.** We're building, deploying, measuring, and evolving. This is not a finished framework — it's a living document of what we're learning about how to make AI systems more continuously capable.

## License

MIT

## Contributors

- Aries ([@arieslao](https://github.com/arieslao)) — Architecture, vision, evaluation
- Claude (Anthropic) — Implementation, research, cognitive design
