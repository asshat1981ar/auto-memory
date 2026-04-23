# Self-Improving SDLC Multi-Agent System

**Date:** 2026-04-23
**Status:** Approved Design

## 1. System Overview

A supervisor-hierarchy multi-agent SDLC system with self-improvement, shared memory, and peer review capabilities. Built on multica orchestration.

## 2. Architecture

```
                        ┌─────────────────────┐
                        │   SUPERVISOR-AGENT  │
                        │   (Human Liaison)   │
                        └──────────┬──────────┘
                                   │ delegates & reviews
           ┌───────────────────────┼───────────────────────┐
           ▼                       ▼                       ▼
    ┌─────────────┐         ┌─────────────┐         ┌─────────────┐
    │ PLANNER     │         │ CODER       │         │ REVIEWER    │
    │ (Strategy)  │         │ (Build)      │         │ (Validate)  │
    └──────┬──────┘         └──────┬──────┘         └──────┬──────┘
           │                        │                        │
           └────────────────────────┼────────────────────────┘
                                    ▼
                          ┌─────────────────────┐
                          │      PEER REVIEW   │
                          │   (Cross-check)    │
                          └──────────┬──────────┘
                                     │
                          ┌──────────┴──────────┐
                          ▼                      ▼
                   ┌─────────────┐        ┌─────────────┐
                   │ ORCHESTRATOR│        │ RESEARCHER  │
                   │(Workstream)│        │ (Explore)   │
                   └──────┬──────┘        └─────────────┘
                          │
                   ┌──────┴──────────────────────────┐
                   │         SHARED MEMORY          │
                   │      (Context Broker)          │
                   └──────────────┬───────────────────┘
                                  ▲
                   ┌──────────────┴──────────────┐
                   ▼                             ▼
            ┌─────────────┐               ┌─────────────┐
            │  META-AGENT │               │  MEMORY     │
            │(Self-Improve)│               │  BROKER     │
            └─────────────┘               └─────────────┘
```

### Authority Hierarchy (Linear)

1. **Supervisor** — Final authority, can override any decision
2. **Planner** — Goal breakdown & sequencing (Orchestrator follows)
3. **Orchestrator** — Task parallelization (reports to Planner)
4. **Coder/Tester/Doc** — Execute tasks (report to Orchestrator)
5. **Reviewer** — Quality gate (independent, reports to Supervisor)
6. **Peer Review** — Cross-validation (spawned per-review, reports to Supervisor)
7. **Meta-Agent** — Pattern detection (triggers Supervisor on gaps)
8. **Memory Broker** — Routes memory (serves all agents)

**Planner/Orchestrator resolution:** Planner decides *what* runs in sequence; Orchestrator decides *how* to parallelize within those constraints. Planner has final say on conflicts.

## 3. Agent Roles

| Agent | Role | Responsibilities | Reports To |
|-------|------|-----------------|------------|
| **Supervisor** | Human liaison | Gate between human & agents, final approval | — (top) |
| **Planner** | Strategy | Breakdown goals, sequence work, estimate | Supervisor |
| **Orchestrator** | Workstream manager | Coordinate parallel tasks, spawn/cancel workstreams | Planner |
| **Coder** | Builder | Write code, tests, docs | Orchestrator |
| **Reviewer** | Validator | Code review, quality checks, final pre-merge gate | Supervisor |
| **Peer Reviewer** | Cross-validator | Independent validation of parallel work, spawned per-review | Supervisor |
| **Researcher** | Investigator | Explore options, find patterns, R&D | Planner |
| **Meta-Agent** | Self-improvement | Gap-filling, pattern detection, prevention rules | Supervisor (triggers) |
| **Memory Broker** | Memory router | Store/retrieve via vector, episodic, semantic stores | All agents |

## 4. Parallel Workstream Lifecycle

```
┌──────────────────────────────────────────────────────────────────┐
│                      WORKSTREAM LIFECYCLE                        │
│                                                                   │
│  1. GOAL ──► 2. PLAN ──► 3. BUILD ──► 4. REVIEW ──► 5. MERGE    │
│      │            │            │            │            │        │
│      │            ▼            ▼            ▼            │        │
│      │      ┌──────────┐ ┌──────────┐ ┌──────────┐      │        │
│      │      │PARALLEL  │ │PARALLEL  │ │PARALLEL  │      │        │
│      └───►  │CODER x N │ │TESTER x N│ │DOC x N   │◄─────┘        │
│             └──────────┘ └──────────┘ └──────────┘               │
│                  │             │             │                     │
│                  └──────────┬──┴─────────────┘                     │
│                             ▼                                       │
│                    ┌─────────────────┐                             │
│                    │   PEER REVIEW   │                             │
│                    │  (Cross-check)  │                             │
│                    └────────┬────────┘                              │
│                             ▼                                       │
│                    ┌─────────────────┐                             │
│                    │  SUPERVISOR    │                             │
│                    │  (Human Gate)  │                             │
│                    └─────────────────┘                             │
└──────────────────────────────────────────────────────────────────┘
```

## 5. Self-Correction & Gap-Filling Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       SELF-CORRECTION PATTERNS                               │
│                                                                              │
│  REACT Loop (per agent):                                                     │
│    Think → Act → Observe → Reflect ──┐                                      │
│         ↑                           │ (Reflect feeds back to Think)         │
│         └───────────────────────────┘                                       │
│    State maintained in agent's working memory, not shared                   │
│    Reflect step writes to Memory Broker on completion                        │
│                                                                              │
│  Self-Prompting:  "What am I missing?" → Search Memory → Apply              │
│  Reflection:      "Why did X fail?" → Root cause → Prevention rule          │
│  Meta-Cognition:  Monitor reasoning → Expose uncertainty via flag message   │
│                                                                              │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                      │
│  │   FAILURE   │───►│   ROOT CAUSE│───►│  PREVENTION │                      │
│  │   TRIGGER   │    │   ANALYSIS  │    │   RULE ADD  │                      │
│  └─────────────┘    └─────────────┘    └──────┬──────┘                      │
│         │                                      │                             │
│         │              CONSENSUS MODEL          │                             │
│         ▼         ┌────────────────────────┐    │                             │
│  ┌─────────────┐  │ Domain-weighted voting │    │                             │
│  │  PROACTIVE  │  │ Coder: 0.85 (build)    │    │                             │
│  │  DETECTION  │─►│ Reviewer: 0.90 (quality)│───►│  APPLY + STORE RULE       │
│  │  (Meta-Agnt)│  │ Threshold: 0.80        │    │  in Memory Broker          │
│  └─────────────┘  └────────────────────────┘    └─────────────────────────────┘
└─────────────────────────────────────────────────────────────────────────────┘
```

### Consensus Model Specification

| Aspect | Specification |
|--------|---------------|
| **Trigger** | Any agent flags confidence < threshold OR meta-agent detects pattern |
| **Voting** | Domain-weighted: agents vote only on relevant expertise areas |
| **Confidence** | Per-decision, 0.0-1.0 scale, exposed via `confidence` field in messages |
| **Threshold** | Default 0.80, adjustable per decision type |
| **Resolution** | Weighted average; if < threshold, escalate to Supervisor |
| **Conflict** | Domain expert agent's vote counts 2x; Supervisor breaks ties |

### Meta-Cognition Mechanism

| Signal | Agent Action | Memory Broker Response |
|--------|-------------|----------------------|
| **Low confidence** (< 0.6) | Emit `UNCERTAINTY_FLAG` message to Supervisor | Log flag, increment uncertainty counter |
| **Pattern detected** | Meta-Agent emits `GAP_DETECTED` with evidence | Store pattern in semantic graph |
| **Rule triggered** | All agents receive `RULE_UPDATE` message | Update local rule cache |

### Error Propagation

| Error Type | Behavior | Escalation Path |
|------------|----------|-----------------|
| **Agent failure** | Retry 3x with exponential backoff | → Orchestrator → Planner → Supervisor |
| **Consensus fail** | Pause workstream, notify Supervisor | → Supervisor decides retry/abort |
| **Memory unavailable** | Fallback to agent-local only | → Log to Memory Broker for repair |

## 6. Memory Architecture (Hybrid)

```
┌─────────────────────────────────────────────────────────────────┐
│                    MEMORY SYSTEM (HYBRID)                       │
│                                                                  │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐ │
│  │    VECTOR       │  │   EPISODIC      │  │   SEMANTIC      │ │
│  │    STORE        │  │   LOG          │  │   GRAPH         │ │
│  │ (embeddings)    │  │ (session logs) │  │ (knowledge KB)  │ │
│  │                 │  │                 │  │                 │ │
│  │ Embed past      │  │ Store events   │  │ Build concept   │ │
│  │ experiences     │  │ with metadata  │  │ relationships   │ │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘ │
│           │                     │                     │          │
│           └──────────────────┬─┴─────────────────────┘          │
│                              ▼                                   │
│                    ┌─────────────────┐                          │
│                    │  MEMORY BROKER  │                          │
│                    │ (retrieve/route)│                          │
│                    └────────┬────────┘                          │
│                             │                                    │
│        ┌────────────────────┼────────────────────┐               │
│        ▼                    ▼                    ▼               │
│  ┌───────────┐        ┌───────────┐        ┌───────────┐       │
│  │ AGENT     │        │ SUPERVISOR│        │ META-AGENT│        │
│  │ CONTEXT   │        │ MILESTONES │        │ LEARNING  │        │
│  └───────────┘        └───────────┘        └───────────┘       │
└─────────────────────────────────────────────────────────────────┘
```

### Memory Operations

| Operation | Trigger | Action |
|-----------|---------|--------|
| **Store** | Task complete | Embed outcome to Vector, log event to Episodic, update Semantic Graph |
| **Retrieve** | New task | Query all 3 stores, Memory Broker ranks and merges results |
| **Consolidate** | Every 10 tasks OR when semantic graph node exceeds threshold | Summarize & merge similar memories, write merged summary to Vector |
| **Prune** | Vector store > 80% capacity OR episodic log > 1000 entries | Remove entries with lowest relevance score (TTL-based + usage-weighted) |

### Memory Consistency Rules

| Rule | Implementation |
|------|----------------|
| **Write ordering** | Events written to Episodic first (append-only), Vector embedding is async |
| **Conflict resolution** | Most recent write wins for same task_id; Supervisor arbitrates semantic conflicts |
| **Consistency check** | Memory Broker pings stores every 5 minutes; unavailable store flagged to Meta-Agent |
| **Agents bypass** | Agents MUST go through Memory Broker; direct store access prohibited |

## 7. Multica Integration

### Agent Mapping to Multica Runtimes

| Agent | Multica Runtime | Rationale |
|-------|-----------------|-----------|
| Supervisor | copilot | Human liaison, familiar interface |
| Planner | claude | Strong reasoning, complex planning |
| Orchestrator | opencode | Workstream coordination |
| Coder | codex | Code generation expertise |
| Reviewer | gemini | Quality validation |
| Peer Reviewer | kimi | Fresh perspective, spawned per-review |
| Researcher | hermes | Deep research capabilities |
| Meta-Agent | openclaw | Self-improvement, pattern detection |

### Message Types (Multica Protocol)

| Message Type | Fields | Purpose |
|--------------|--------|---------|
| `TASK` | id, type, payload, deadline, confidence? | Work assignment |
| `RESULT` | task_id, outcome, confidence | Task completion |
| `UNCERTAINTY_FLAG` | agent_id, topic, confidence, evidence | Low confidence signal |
| `GAP_DETECTED` | pattern, evidence, recommendation | Meta-Agent finding |
| `RULE_UPDATE` | rule_id, rule_text, scope | Prevention rule change |
| `CONSENSUS_REQUEST` | decision_id, options, voting_deadline | Voting round |
| `CONSENSUS_RESULT` | decision_id, chosen_option, confidence | Voting outcome |

## 9. Key Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Orchestration | Supervisor-hierarchy | Clear authority, human in loop |
| Self-improvement | Meta-agent + consensus | Dedicated agent for gap-filling |
| Quality gate | Peer review + Supervisor | Dual validation before merge |
| Memory | Hybrid (vector + episodic + semantic) | Best of all memory types |
| Parallel workstreams | Via Orchestrator | Efficiency + isolation |
| Error handling | ReAct + Reflection + retry | Proven patterns for self-correction |
| Agent access | Memory Broker required | Prevents store corruption |

## 10. Success Criteria

- [ ] Parallel workstreams execute independently
- [ ] Self-correction triggers on failures
- [ ] Meta-agent identifies and fills gaps
- [ ] Memory retrieved relevantly for new tasks
- [ ] Peer review validates all changes
- [ ] Supervisor provides human oversight
- [ ] Self-improvement loop evolves system over time
