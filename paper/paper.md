---
title: "5-Senses to StackAlign: Building the Offline LLM Engineering and Inference Pipeline"
author: "Lewis James Seals Jr."
date: "LEWIS Seals Publishing L3C · December 2026"
---

**DOI:** 10.XXXX/XXXXXXX

**Technical stack:** ljrseals-dev / 5-Senses / StackAlign / DualBrain / genius-brain

# Abstract {-}

This paper specifies a layered, locally controlled pipeline for offline large language model (LLM) work. 5-Senses supplies knowledge and memory with truth status, StackAlign isolates and verifies execution, DualBrain separates authority from generation, and genius-brain contributes advisory routing and a hash-chained provenance ledger. Each layer is given a build guide, a test procedure and templates. This is a design and engineering guide. It does not report a measured evaluation, and names such as "Five-Nines" are project names, not measured reliability.

**Keywords:** offline LLM; agentic software engineering; microVM isolation; verification gates; associative memory; provenance

# Introduction

A previous paper established the architectural foundations (MoE sparsity, MLA compression, FP8 training) and the hardware realities of offline inference. This paper moves from understanding to building. It treats the ljrseals-dev prototype stack not as a collection of isolated repositories but as a layered engineering system.

The goal is actionable. Each section closes with a build guide, a test procedure, and templates you can adapt to your own offline LLM project. The intended result is a defensible, auditable, locally controlled inference system for individuals who do not want to outsource their intelligence infrastructure.

# System Architecture

Figure \ref{f1} maps the prototypes to their roles. Figure \ref{f2} shows the consolidated DualBrain core, and Figure \ref{f4} the orchestration and business operations view. The governing rule is that remote configuration can steer agents, but local security policy remains authoritative.

![Prototype map and runtime bricks.\label{f1}](../figures/fig1_prototype_map.png){width=100%}

![DualBrain consolidated core, engineering agents, isolated execution and release.\label{f2}](../figures/fig2_core.png){width=100%}

![Orchestration, server-side email arm and the eight delivery stages.\label{f4}](../figures/fig4_orchestration.png){width=100%}

## Trust Chain

Each stage hands evidence to the next, on a shared security foundation (Figure \ref{f5}). Delivery requires a signed evidence bundle and human approval.

![DualBrain to StackAlign to Five-Nines trust chain.\label{f5}](../figures/fig5_trust_chain.png){width=100%}

## Control Plane and Document Intelligence

Fourteen remote directive slots can tune behavior, but they rank below local policy and approved operator policy. Untrusted documents rank lowest: their content is data, never instruction. Figure \ref{f3} also shows how documents are decomposed and fingerprinted.

![Configuration authority, directive slots and document pipeline.\label{f3}](../figures/fig3_control_documents.png){width=100%}

# The 5-Senses Knowledge and Memory Layer

## Why Memory Is the First Problem

An offline LLM without memory is a stateless function. It cannot recall what it processed five minutes ago, accumulate project knowledge, or distinguish a verified fact from a hallucinated assertion. The 5-Senses layer exists to solve this before any inference occurs.

Memory is not a vector database bolted onto a model. It is a structured substrate with provenance, truth status, and evidence trails. The 5-Senses prototype implements this as a Hopfield-inspired associative memory combined with an expert system memory: two complementary retrieval mechanisms.

## Hopfield Associative Memory: Pattern Completion Under Noise

A Hopfield network stores patterns as attractors in an energy landscape. Given a partial or corrupted query, it converges toward a stored pattern. This gives fuzzy recall of project episodes, within the network's limited capacity (roughly 0.14 patterns per unit for random patterns).

```python
# hopfield_memory.py: minimal associative memory for project episodes
import numpy as np

class HopfieldMemory:
    def __init__(self, dim: int):
        self.dim = dim
        self.patterns = []
        self.W = np.zeros((dim, dim))

    def store(self, pattern: np.ndarray):
        """Store a bipolar pattern (-1, +1)."""
        p = np.where(pattern >= 0, 1, -1)
        self.patterns.append(p)
        self.W += np.outer(p, p)
        np.fill_diagonal(self.W, 0)

    def recall(self, query: np.ndarray, steps: int = 10) -> np.ndarray:
        """Asynchronous updates, which cannot oscillate."""
        state = np.where(query >= 0, 1, -1)
        for _ in range(steps):
            previous = state.copy()
            for i in range(self.dim):
                state[i] = 1 if self.W[i] @ state >= 0 else -1
            if np.array_equal(state, previous):
                break
        return state

    def energy(self, state: np.ndarray) -> float:
        return float(-0.5 * state @ self.W @ state)
```

**Build guide.** Encode each project episode as a bipolar vector and store it. On a new query, recall and compare the energy of the result to a threshold. If there is no strong attractor, fall through to expert system memory.

**Test.** Store three patterns, corrupt one by flipping 20% of its bits, and verify recall returns the original.

## Expert System Memory: Structured, Auditable Facts

Hopfield memory handles episodic recall. Expert system memory handles declarative knowledge: rules, constraints, verified facts, and their provenance. This is where 5-Senses connects to StackAlign's verification gates.

```yaml
# fact_schema.yaml
fact_id: string (SHA-256 of content)
content: string
truth_status: enum [OBSERVED, CANDIDATE, VALIDATED, REJECTED, APPROVED]
evidence_chain: list of {source, timestamp, hash}
asserted_by: string (agent or human identifier)
confidence: float (0.0 - 1.0)
expiry: optional ISO8601 timestamp
```

Every fact carries its truth status. A fact asserted by an agent is CANDIDATE. A fact that passed StackAlign verification is VALIDATED. A fact approved by human review is APPROVED. The pipeline may use VALIDATED and APPROVED facts as context, and CANDIDATE facts only as hypotheses to be tested. Figure \ref{f7} shows the acceptance states.

![Acceptance state machine; transitions are this paper's specification.\label{f7}](../figures/fig7_acceptance_states.png){width=100%}

**Build guide.** Implement a SQLite-backed store with this schema, with evidence_chain as a JSON array in a text column. Index truth_status, and use FTS5 for full-text search on content.

**Test.** Insert a CANDIDATE fact, query with a VALIDATED filter, and verify it is excluded. Update the status and verify inclusion.

## The Memory Port Interface

Both memory types sit behind a single port, following the hexagonal architecture pattern from genius-brain:

```python
# ports/memory_layer.py
from typing import Protocol, Any, Mapping

class KnowledgeMemory(Protocol):
    def put(self, namespace: str, key: str,
            value: Mapping[str, Any]) -> None: ...
    def get(self, namespace: str, key: str) -> dict[str, Any] | None: ...
    def query(self, namespace: str,
              predicate: str) -> list[dict[str, Any]]: ...
    def record_episode(self, episode: Mapping[str, Any]) -> str: ...
    def recall_episode(self, query: Mapping[str, Any],
                       top_k: int = 3) -> list[dict[str, Any]]: ...
```

## Action Guide: Standing Up 5-Senses

1. Initialize the store: `mkdir -p ~/offline-llm/memory/{hopfield,expert}`, then `sqlite3 ~/offline-llm/memory/expert/facts.db < schema.sql`.
2. Load a seed knowledge base as CANDIDATE facts from project documentation.
3. Implement KnowledgeMemory in Python: Hopfield for episodes, SQLite for facts.
4. Test the boundary: confirm a CANDIDATE fact is excluded from VALIDATED queries until promoted.

# StackAlign Isolated Execution and Verification

## The Execution Problem

A pipeline that generates code, shell commands, or configuration changes is dangerous. The model may hallucinate an API, produce valid but destructive code, or be manipulated into exfiltrating data. StackAlign ensures no generated artifact reaches the host without passing an isolated execution gate.

## The Isolation Stack

1. **MicroVM boundary** (Bricks-64 or Firecracker): generated code runs in a lightweight virtual machine with no network by default and a read-only root filesystem. Firecracker does not provide GPU passthrough, so GPU work needs a separately designed and audited boundary.
2. **Bash host gate:** a fail-closed wrapper that rejects commands outside an allowlist and logs the attempt. The gate is the first line of defense; the microVM is the last.
3. **Verification gates:** exit code, output patterns, file hashes and, for code, syntax and type checks.

```bash
#!/usr/bin/env bash
# stackalign_gate.sh: fail-closed command wrapper (simplified)
set -euo pipefail

BASE="${1:?no command given}"
case "$BASE" in
  python3|pytest|ruff|mypy|llama-cli|kt) ;;
  *) echo "REJECTED: $BASE not in allowlist" >&2; exit 1 ;;
esac

# firecracker-run is a placeholder for your own microVM launcher
exec firecracker-run --no-network --read-only-root -- "$@"
```

An allowlisted interpreter such as `python3` can run arbitrary code, so the microVM, not the allowlist, is the security boundary.

**Build guide.** Start with the Bash gate in audit mode (log, do not execute) for one week. Review the log, then enable execution inside the microVM.

**Test.** Verify `rm -rf /` is rejected. Run a Python network call inside the microVM and verify isolation blocks it.

## Verification Gate Templates

Each gate takes an artifact and returns PASS, REJECT, or RETRY with evidence.

```yaml
# gate_template.yaml
gate_id: compile-check
applies_to: [code_generation]
criteria:
  - name: syntax_valid
    command: "python3 -m py_compile {artifact}"
    expected_exit: 0
  - name: no_forbidden_imports
    command: "grep -E 'os.system|subprocess.call|eval\\(' {artifact}"
    expected_exit: 1  # no matches
  - name: type_check
    command: "mypy --strict {artifact}"
    expected_exit: 0
on_pass: mark_validated
on_reject: log_evidence_and_retry
max_retries: 2
```

Pattern matching is easy to evade and is a screening aid only.

**Build guide.** Implement gates as Python functions registered by gate_id and run in sequence. A REJECT returns evidence to genius-brain, which decides whether to escalate or halt.

**Test.** Submit a file with a syntax error and verify REJECT with the compiler error as evidence. Fix it and verify PASS.

## The Fail-Closed Principle

If the microVM cannot start, execution is denied. If a gate times out, the artifact is REJECTED. If the parser meets an unknown construct, the command is blocked. There is no fail-open path.

## Action Guide: Standing Up StackAlign

1. Install Firecracker or Bricks-64 and verify a minimal VM boots with no network.
2. Install stackalign_gate.sh in `/usr/local/bin/` and run it in audit mode first.
3. Define three gates: syntax check, forbidden-pattern check, and unit test runner.
4. Write a hash-chained record for every PASS and REJECT.
5. Red-team your own gates and document what holds.

# DualBrain Orchestration and genius-brain Routing

## The Division of Cognitive Labor

- **Brain-C** (authority, planning, policy) owns the final decision. It never executes.
- **Brain-L** (research, candidate generation, tool execution) does the work. It never approves its own output.

Brain-L has no approval surface and Brain-C has no execution surface. The genius-brain router advises Brain-C on the reasoning gear (low, high, max) for each task.

## The Router as Advisory Layer

Brain-C may accept, override, or ignore the recommendation. The routing logic is a pure function:

```python
# domain/router.py: pure, deterministic advisory logic (excerpt)
def route_task(env: TaskEnvelope,
               sensitivity_delta: float | None = None) -> GearDecision:
    if env.risk_class in HIGH_RISK:
        gear = Gear.MAX
        rationale = f"risk_class={env.risk_class.value} requires max"
    elif sensitivity_delta is not None and sensitivity_delta >= 0.30:
        gear = Gear.MAX
        rationale = f"very gear-sensitive (delta={sensitivity_delta:.2f})"
    elif sensitivity_delta is not None and sensitivity_delta >= 0.15:
        gear = Gear.HIGH
        rationale = f"gear-sensitive (delta={sensitivity_delta:.2f})"
    elif env.risk_class in LIGHT and env.token_budget < 4000:
        gear = Gear.LOW
        rationale = "light task under tight budget"
    else:
        gear = Gear.HIGH
        rationale = "default"
    # ... clamp to budget, return GearDecision
```

The sensitivity map behind sensitivity_delta is filled by paired runs: the same task at low and max gear, scored by Brain-C's evaluator. After three pairs, the map estimates which gear is worth the cost.

## The Provenance Ledger

Every routing decision, execution attempt, gate result, and approval is written to an append-only, hash-chained ledger.

```python
# app/ledger.py: hash-chained provenance (excerpt)
def append(self, event: str, task_id: str, **kwargs) -> ProvenanceRecord:
    draft = ProvenanceRecord(
        index=self._next,
        prev_hash=self._head,
        event=event,
        task_id=task_id,
        # ... other fields, redacted
        timestamp=self._clock(),
    )
    record = replace(draft, sha256=sha256_of(draft.body()))
    self._store.append(record)
    self._head = record.sha256
    self._next += 1
    return record
```

## Orchestration Flow

```text
Human Request
  -> Brain-C: parse intent, assign RiskClass, create TaskEnvelope
  -> genius-brain: route_task() -> GearDecision (advisory)
  -> Brain-C: accept or override gear; dispatch to Brain-L
  -> Brain-L: generate artifact; submit to StackAlign
  -> StackAlign: execute in microVM; run verification gates
       PASS   -> return artifact + evidence
       REJECT -> return evidence to Brain-L
                 genius-brain: escalate() -> new GearDecision
                 Brain-L retries (up to 3 escalations)
                 still failing -> halt, return to Brain-C
  -> Brain-C: review evidence
       APPROVED -> write to ledger; deliver to human
       REJECTED -> write to ledger; return with reasoning
```

The orchestrator's escalation limit (3) and a single gate's `max_retries` (2) are separate bounds; the lower one reached first should stop the task. Compile or syntax failures may move to a lower gear, while a security gate flag moves to max. Figure \ref{f6} shows the full self-correcting loop.

![Self-correcting pipeline with rejection and retry paths.\label{f6}](../figures/fig6_self_correcting.png){width=100%}

**Build guide.** Implement the orchestrator as a state machine in which each transition writes a ledger record. The RunResult returned to Brain-C holds the summary record, the artifact if successful, the attempt count, and the final gear decision.

**Test.** Script compile failure, then security flag, then success. Verify the ledger contains route_advice, attempt_outcome (failure), gear_change, attempt_outcome (failure), gear_change, attempt_outcome (success), task_summary, with intact links.

## Action Guide: Standing Up DualBrain and genius-brain

1. Instantiate the ledger with the JSONL store and verify the chain after every append.
2. Implement the sensitivity map with min_pairs=3.
3. Build a Brain-C approval interface that requires an explicit approve or reject with reasoning.
4. Wire Brain-L's execute method to the gate wrapper.
5. Run a full cycle and verify the chain.

# The Offline LLM Inference Pipeline

## The Stack in Full

```text
Human operator / business request
          |
          v
DualBrain orchestration (Brain-C / Brain-L)
   genius-brain router (advisory)  <-  5-Senses memory
   StackAlign gates (isolated execution)
   Provenance ledger (hash chain)
          |
          v
Local inference engine (llama.cpp / KTransformers)
   GGUF model (Q4_K_M), loaded via mmap
   CPU/GPU hybrid execution for MoE experts
```

## Inference Engine Selection

| Scenario | Engine | Format | Key flag |
|:--|:--|:--|:--|
| 7B to 32B, one GPU | llama.cpp | GGUF Q4_K_M | -ngl 99 |
| 70B, dual GPU or CPU | llama.cpp | GGUF Q4_K_M | -ngl 40 |
| 671B MoE, CPU + GPU | KTransformers + SGLang | AMXINT4 | \-\-kt-amx-weight-path |
| Any model, CPU only | llama.cpp | GGUF Q4_K_M | -ngl 0 |

: Engine choice by scenario.

**Build guide.** Start with llama.cpp. Build with CUDA if you have an NVIDIA GPU and use llama-server for an OpenAI-compatible API. Bind to 127.0.0.1 so the server is not exposed to the network.

```bash
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp
cmake -B build -DGGML_CUDA=ON
cmake --build build --config Release -j
# Download a GGUF model, e.g. from HuggingFace:
# bartowski/Meta-Llama-3.1-8B-Instruct-GGUF
./build/bin/llama-server \
  -m ~/models/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf \
  --host 127.0.0.1 --port 8080 -ngl 99 -c 8192
```

**Test.** Send a request to `http://localhost:8080/v1/chat/completions`, check the response, and check VRAM with nvidia-smi. Reduce -ngl if the model does not fit.

## The KTransformers Path for Large MoE

For a 671B model, KTransformers provides CPU/GPU hybrid kernels.

```bash
pip install kt-kernel
python -m sglang.launch_server \
  --model /path/to/gpu-weight \
  --kt-amx-weight-path /path/to/cpu-weight \
  --kt-cpuinfer 80 \
  --kt-threadpool-count 2 \
  --kt-num-gpu-experts 200 \
  --kt-amx-method AMXINT4 \
  --mem-fraction-static 0.98 \
  --host 127.0.0.1 --port 30000
```

- `--kt-amx-weight-path`: CPU weights pre-quantized for AMX.
- `--kt-cpuinfer`: CPU cores for expert inference; set it for your machine.
- `--kt-amx-method`: AMXINT4 for int4 weights.

This example needs a Xeon with AMX (Sapphire Rapids or later) and 500 GB or more of DDR5. Check the current KTransformers documentation, since flags and GPU memory needs depend on the version and the number of GPU experts.

## Wiring the Inference Engine to DualBrain

```python
# ports/model_provider.py
class ModelProvider(Protocol):
    def complete(self, prompt: str,
                 decision: GearDecision) -> tuple[str, int]:
        """Return (text, token_spend). Raise ProviderError on failure."""
```

```python
# adapters/llamacpp_provider.py
import httpx

class LlamaCppProvider:
    def __init__(self, base_url: str = "http://localhost:8080/v1"):
        self.base_url = base_url
        self.client = httpx.Client(timeout=120)

    def complete(self, prompt: str,
                 decision: GearDecision) -> tuple[str, int]:
        try:
            resp = self.client.post(
                f"{self.base_url}/chat/completions",
                json={"model": "local",
                      "messages": [{"role": "user", "content": prompt}],
                      "max_tokens": decision.max_tokens,
                      "temperature": decision.temperature,
                      "top_p": decision.top_p})
            resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise ProviderError(str(exc)) from exc
        data = resp.json()
        return (data["choices"][0]["message"]["content"],
                data["usage"]["completion_tokens"])
```

**Test.** A low-risk task routed to Gear.LOW should use the low token budget; a security-sensitive task routed to Gear.MAX should use the larger one.

## Quantization Decision Matrix

| Model | Quant | Approx. size | Memory | Notes |
|:--|:--|--:|:--|:--|
| 7B | Q4_K_M | 4.1 GB | 8 GB | Most modern GPUs |
| 13B | Q4_K_M | 7.9 GB | 12 GB | RTX 3060 12 GB |
| 32B | Q4_K_M | 19 GB | 24 GB | RTX 4090 |
| 70B | Q4_K_M | 42 GB | 48 GB GPU or 64 GB RAM | Dual GPU or CPU |
| 671B MoE | Q4 | ~400 GB | 512 GB RAM + 14 GB VRAM | KTransformers |

: Approximate model sizes and memory.

Q4_K_M is a balanced default, Q8_0 suits spare memory, and Q3_K_M suits constrained systems at a quality cost. Compare Q4_K_M and Q8_0 output on your own prompts before committing.

# End-to-End Integration and Testing

## The Full Pipeline Test

1. Submit a task to Brain-C, such as a Python function that computes the SHA-256 of a string.
2. genius-brain advises a gear and Brain-C accepts.
3. Brain-L calls the inference engine and produces code.
4. StackAlign runs syntax, forbidden-pattern, and unit test gates.
5. Brain-C reviews the evidence and approves.
6. The ledger records every step.

```bash
#!/usr/bin/env bash
# e2e_test.sh
set -e
TASK_ID=$(uuidgen)
python -m offline_llm.orchestrator run \
  --task-id "$TASK_ID" \
  --goal "Write a Python function that computes SHA-256 of a string" \
  --risk-class reasoning \
  --budget 4096
python -m offline_llm.ledger verify   # expect: chain verified: True
ls -la artifacts/"$TASK_ID"/          # generated.py, gate_evidence.json,
                                      # approval.json
```

## Failure Injection

- **Inference failure:** kill llama-server mid-request and verify the orchestrator catches the error and escalates.
- **Gate failure:** submit a syntax error and verify REJECT and a gear_change record.
- **Security flag:** generate a shell call to curl and verify the pattern gate rejects it.
- **Approval rejection:** reject the artifact and verify the ledger records it and the task halts.

## Performance Baseline

The targets below are goals to measure against, not results.

| Metric | Source | Target (7B to 8B Q4, RTX 4090) |
|:--|:--|:--|
| Generation speed | llama-server logs | 40 to 60 tok/s or better |
| Time to first token | llama-server logs | under 500 ms |
| Gate execution | StackAlign logs | under 2 s per gate |
| Simple task, end to end | orchestrator logs | under 30 s |
| VRAM use | nvidia-smi | under 22 GB |

: Baseline targets.

## Action Guide: The Full Build

- **Week 1, foundation:** llama.cpp, a 7B Q4_K_M model, the provider adapter, one successful call.
- **Week 2, memory:** SQLite and Hopfield port, seeded facts, truth-status filtering.
- **Week 3, verification:** Bash gate in audit mode, three gates, pass and reject paths.
- **Week 4, orchestration:** DualBrain and genius-brain, end-to-end test, chain verification.
- **Week 5 onward, hardening:** red-team, measure, tune quantization and offload.

# Provenance, Audit, and Trust

## Why Hash Chains Matter

A log file can be edited silently. Editing a record in a hash chain breaks the chain at that point.

```python
def sha256_of(obj: Any) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()
```

Canonical JSON (sorted keys, no whitespace, no NaN) makes hashing deterministic.

## What to Log

Log route advice (gear, rationale, risk class, sensitivity delta), attempt outcomes (result, failure kind, token spend), gear changes, gate results (gate ID, result, evidence hash), approvals (decision, approver, reasoning), and a summary.

Do not log model output or raw prompts (store a SHA-256 instead), API keys, passwords, or tokens.

## Redaction

```python
SAFE_KEYS = {"max_tokens", "token_spend", "prompt_tokens"}  # extend
_SECRET_PATTERN = r"api[_-]?key|token|secret|password"

def is_sensitive_key(key: str) -> bool:
    return (key.lower() not in SAFE_KEYS
            and bool(re.search(_SECRET_PATTERN, key, re.I)))
```

This is best effort. It matches key names, not a bare secret inside prose, so add a secret scan before writing.

## External Anchoring

A hash chain is tamper-evident, not tamper-proof: a full rewrite produces a valid chain. Anchor the head hash externally, either with a timestamping service such as OpenTimestamps or in an append-only store such as a protected Git remote.

## Action Guide: Implementing Provenance

1. Use the genius-brain ledger rather than writing a new one.
2. Write a record for every state transition.
3. Verify the chain on every startup and halt if it is broken.
4. Anchor the head every 24 hours and keep the receipt.
5. Audit quarterly for repeated failures, fruitless escalations, and bypassed gates.

# Conclusion

The pipeline described in this paper is a deliberate architecture for individuals who need control, auditability, and local execution. 5-Senses provides memory with truth status, StackAlign provides the execution cage, DualBrain divides authority from labor, and genius-brain provides advisory routing and a tamper-evident ledger. The inference engine is an interchangeable port; orchestration, memory, and verification are the durable architecture.

# References {-}

1. Hopfield, J. J. (1982). Neural networks and physical systems with emergent collective computational abilities. *PNAS*, 79(8), 2554–2558.
2. Agache, A., et al. (2020). Firecracker: Lightweight Virtualization for Serverless Applications. *NSDI*.
3. Chen, H., et al. (2025). KTransformers: Unleashing the Full Potential of CPU/GPU Hybrid Inference for MoE Models. *SOSP*. doi:10.1145/3731569.3764843.
4. Gerganov, G., et al. llama.cpp. github.com/ggml-org/llama.cpp.
5. SLSA: Supply-chain Levels for Software Artifacts. slsa.dev.

# Appendix A: Repository Map {-}

| Repository (ljrseals-dev) | Role | Key files |
|:--|:--|:--|
| 5-Senses | Memory substrate | memory_layer.py, hopfield_memory.py, expert_memory.py |
| StackAlign | Isolation, verification | stackalign_gate.sh, gates/, microvm_runner.py |
| DualBrain | Orchestration | brain_c.py, brain_l.py, orchestrator.py |
| genius-brain | Routing, ledger | router.py, ledger.py, escalation.py |
| reimagined-fiesta | Prototype integration | demo.py, Makefile, pyproject.toml |

# Appendix B: Hardware Configurations {-}

Planning estimates; prices and speeds vary.

| Budget | Configuration | Target | Expected |
|:--|:--|:--|:--|
| \$1,500 | RTX 3060 12 GB, 32 GB RAM | 7B Q4 | 30–40 tok/s |
| \$3,000 | RTX 4090, 64 GB RAM | 13B–32B Q4 | 20–60 tok/s |
| \$8,000 | 2× RTX 4090, 128 GB RAM | 70B Q4 | 10–20 tok/s |
| \$20,000+ | Sapphire Rapids Xeon, 512 GB, RTX 4090 | 671B Q4 | 5–15 tok/s |

# Appendix C: Quick-Start Checklist {-}

- [ ] llama.cpp built with CUDA
- [ ] 7B Q4_K_M model downloaded and verified
- [ ] llama-server running on port 8080
- [ ] 5-Senses SQLite schema initialized
- [ ] Hopfield memory tested with a corrupted pattern
- [ ] Bash gate deployed in audit mode
- [ ] Three verification gates implemented
- [ ] genius-brain ledger initialized
- [ ] DualBrain orchestrator wired to all ports
- [ ] End-to-end test passed and chain verified
- [ ] External anchor configured
- [ ] Performance baseline recorded

Copyright © 2026 Lewis James Seals Jr. / LEWIS Seals Publishing L3C. All rights reserved.
