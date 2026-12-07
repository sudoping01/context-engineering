# Coding Standards

`code-review`'s Standards axis reads this file in full on top of its fixed
Fowler smell baseline (Mysterious Name, Duplicated Code, Feature Envy, Data
Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent
Change, Speculative Generality, Message Chains, Middle Man, Refused
Bequest). Entries here are judged the same way: a labelled heuristic to
flag in a diff, not an automatic hard fail. A documented ADR accepting one
of these tradeoffs deliberately suppresses the flag; cite the ADR instead
of re-raising it every review.

## Risk-surface smells

- **Unbounded Exposure**: a new network-facing endpoint with no visible auth
  check and no visible rate limit. Flag even if "internal for now" — that's
  a decision to surface, not a default to accept silently.
- **Trust-on-Read**: logic assuming clock, filesystem, or config is
  uncontrolled by the code's own operator, where the operator plausibly
  controls it (offline license checks, client-side entitlement, anything
  shipped to end-user hardware).
- **Recompute-Over-Maintain**: a scheduled loop, publish cycle, or handler
  that reconstructs a derived value from full source data every run, when
  the source data changes far less often than the loop runs.
- **Implied Protection**: a comment, name, or doc claiming something is
  "secured" or "hidden" by a mechanism (bytecode compilation, minification,
  obfuscation) that doesn't structurally provide that property.
- **Silent Convention Deviation**: new infra duplicating the shape of an
  existing pattern elsewhere in the repo or a sibling repo, without reusing
  or referencing it.

## Design smells (see `skills/codebase-design/SKILL.md` for the vocabulary)

- **Shallow Module**: an interface nearly as complex as its implementation
  — mostly a pass-through. Apply the deletion test before flagging: does
  complexity vanish if this is deleted, or reappear across every caller?
- **Leaky Seam**: a module whose seam doesn't actually contain what varies
  — callers reach past the interface to get real work done, or two
  supposedly-independent adapters silently share mutable state.

## Clean Code smells (see `skills/software-craftsmanship/SKILL.md` for the discipline)

- **Flag Argument**: a boolean or enum control parameter that splits a function
  into two distinct behaviors. Split into intention-revealing functions instead.
- **Mixed Levels of Abstraction**: high-level business policy interleaved with
  low-level parsing, SQL, IO, or bit manipulation in the same function. Keep
  each function at one level of abstraction without creating shallow
  pass-through modules.
- **Command-Query Violation**: a function that both mutates state and returns a
  query value, or triggers hidden side effects behind a query-like name.
- **Unwrapped Third-Party Boundary**: external SDK, ORM, or library types
  leaking directly into domain logic instead of staying behind a project-owned
  adapter.
- **Commented-Out Code / Noise Comments**: dead code left in comments, or
  comments restating *what* the code does instead of explaining *why*
  (invariants, constraints, or ADR trade-offs).
- **Null / Sentinel Smuggling**: passing or returning `null`/`None` or magic
  error codes across a boundary without an explicit contract, forcing defensive
  checks at every caller.
- **Layer Violation**: an inner layer (domain/application) importing or
  depending on an outer layer (delivery/transport or infrastructure/storage).

## Build & Debug Hygiene smells (see `skills/software-craftsmanship/SKILL.md` and `skills/code-review/SKILL.md`)

- **Leftover Debug Hook**: interactive or ad-hoc debugging artifacts left in
  the diff (`breakpoint()`, `pdb.set_trace()`, `pydb`, `debugger;`,
  `__asm__("int3")`, stray `printf`/`print` probes).
- **Suppressed Compiler/Sanitizer Warning**: silencing compiler diagnostics,
  type errors, or sanitizer findings (ASan/UBSan/TSan) without fixing or
  documenting the root cause.
- **Debug/Release Build Leak**: debug-only flags (`-O0`, disabled assertions or
  security checks, hardcoded debug toggles) leaking into release build configs,
  or unintentional symbol stripping that breaks production post-mortems.

## System smells (see `skills/system-design/SKILL.md` for the vocabulary)

- **Unbounded Wait**: a call across a process or network boundary with no
  timeout. The default in most clients is to wait forever, which turns a
  slow dependency into a stalled caller and then into a stalled system.
- **Blind Retry**: a retry with no backoff, no cap, or on an operation
  whose idempotency nobody established. Retrying a struggling dependency
  harder is how a slowdown becomes an outage.
- **Unbounded Buffer**: a queue, list, cache, or accumulating attribute
  with a producer and a consumer running at independent rates, and no
  stated bound, eviction, or rejection path. "It won't grow that fast" is
  a capacity assumption, and it belongs in the record as one.
- **Shared Write Site**: two components writing the same state with the
  boundary between them described as if only one owned it. Flag the claim,
  not just the code.
- **Unversioned Contract**: a payload, wire format, stored representation,
  or topic/queue name changing shape with no version marker and no stated
  reader on the far side. Related to Version Skew Blind Spot below, which
  is about the rollout; this is about the contract itself.

## Deployment smells

- **Migration Without Rollback**: a schema or data migration with no stated
  down-migration or reversal plan, or one that's irreversible without data
  loss and nobody flagged it as such.
- **Version Skew Blind Spot**: a change to a shared contract (API shape,
  message format, queue payload) with no consideration of whether the
  previous version's code is still running somewhere during rollout.
- **Config Drift**: a new required env var, secret, or config value
  referenced in code with no corresponding update to environment
  provisioning docs or IaC, so it works locally and breaks on deploy.
- **All-or-Nothing Cutover**: a change with meaningful blast radius shipped
  as a single atomic switch, with no flag, canary, or staged rollout, and no
  stated reason a staged rollout wasn't warranted.
- **Silent Observability Gap**: a new failure mode introduced with no
  corresponding log, metric, or alert that would surface it in production
  before a user reports it.
