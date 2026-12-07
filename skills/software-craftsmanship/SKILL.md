---
name: software-craftsmanship
description: Layered architecture (System Context to Deployment), Clean Code standards, and compiler/debugger-verified review discipline. Use when shaping architectural layers, enforcing clean code craftsmanship, or running build- and debugger-backed verification during code review.
---

# Software Craftsmanship

Three disciplines that close the gap between "code that compiles" and software
that stays intelligible, traceable, and verified from System Context to
Deployment:

1. **Layered Architecture** (Tilak Mitra, *Practical Software Architecture*):
   progressive refinement across System Context, Logical, Runtime, and
   Physical/Deployment views without silent drift.
2. **Clean Coding Standards** (Robert C. Martin, *Clean Code*): readable,
   cohesive, intention-revealing implementation harmonized with
   `codebase-design`'s deep modules.
3. **Compilation & Debugger-Verified Review**: proving risky or low-level
   behavior with strict compiler warnings, sanitizers, and non-interactive
   debugger probes (`gdb`, `lldb`, `pdb`, `pydb`) rather than trusting static
   reading alone.

---

## 1. Layered Architecture: System Context to Deployment

Architecture is a chain of traceable views, not a one-time diagram. Move
through four levels deliberately and keep them aligned:

1. **System Context** — establish business drivers, external actors/systems,
   explicit scope boundaries, and **Architecturally Significant Requirements
   (ASRs / NFRs)**: latency, throughput, availability, security,
   maintainability, and observability targets that constrain design.
2. **Logical / Layered Architecture** — decompose into explicit layers and
   subsystems with clear responsibilities and one-way dependency direction:
   - **Delivery / Presentation** (HTTP, CLI, RPC, UI adapters)
   - **Application / Use-Case** (orchestration, transaction boundaries)
   - **Domain** (core rules, invariants, domain types — zero dependency on
     delivery or infrastructure)
   - **Infrastructure** (databases, queues, external SDKs, filesystem, clock)
   Dependencies point inward toward Domain. Outer layers depend on inner
   abstractions; inner layers never import transport or storage types.
3. **Runtime / Interaction Architecture** — trace control flow, data flow,
   concurrency, and error propagation across processes and threads. Hand off
   distributed failure, backpressure, and wire contracts to `system-design`.
4. **Physical / Deployment Architecture** — map logical components to concrete
   processes, build/packaging targets, containers/nodes, network/security
   zones, and operational telemetry. Hand off rollout mechanics (migrations,
   canaries, rollback) to `deployment-readiness`.

### Traceability gate

Every structural choice must answer two questions:
- **Backward**: which System Context driver or ASR/NFR requires this?
- **Forward**: how does this manifest in build artifacts, runtime processes,
  and deployment topology?

If the code diverges from `CONTEXT.md`'s System model, update the model or fix
the code — never leave an intended architecture contradicting the running one.

---

## 2. Clean Coding Standards

Applied continuously while building (`tdd`) and checked on every diff
(`code-review` against `CODING_STANDARDS.md`):

- **Intention-revealing names**: pronounceable, searchable, and consistent with
  `CONTEXT.md`'s glossary. One word per concept across the codebase; no
  misleading abbreviations or type encodings.
- **Single level of abstraction**: a function reads top-down (Stepdown Rule)
  without mixing high-level policy and low-level parsing, SQL, or bit-twiddling
  in the same block.
- **Command-Query Separation (CQS)**: a function either mutates state
  (command) or returns information (query), not both — and never hides
  unexpected side effects behind a query-like name.
- **Minimal, clear arguments**: avoid boolean or enum flag arguments that split
  a function into two unrelated behaviors; split the function or pass a
  cohesive parameter object instead.
- **Error handling over sentinel codes**: raise/return explicit typed errors
  with context. Do not smuggle `null`/`None` or magic return codes across
  boundaries without an explicit contract.
- **Clean third-party boundaries**: wrap external libraries and SDKs behind
  project-owned adapters so third-party types never leak into domain logic.
  Write small learning tests when third-party behavior is non-obvious.
- **Comments explain *why*, never *what***: record invariants, non-obvious
  constraints, or trade-offs (citing an ADR when applicable). Delete
  commented-out dead code and redundant comments that restate the next line.
- **Clean tests (F.I.R.S.T.)**: Fast, Independent, Repeatable, Self-Validating,
  Timely — testing one logical concept per test through the module's interface.

### Harmonization with `codebase-design`

Clean Code's readability rules govern **internal implementation**;
`codebase-design` governs **module interfaces and seams**. Do not shatter a
deep module into many shallow pass-through functions or classes solely to hit
an arbitrary line-count target. Apply the deletion test: if removing a helper
or wrapper makes complexity vanish rather than reappear across callers, it was
a shallow pass-through, not clean structure.

---

## 3. Compilation & Debugger-Verified Review

Static diff reading catches design and style flaws, not subtle runtime,
memory, or compiler-assumption bugs. During `code-review`, run a three-stage
verification pass whenever a runnable toolchain is present.

### Stage A — Compilation & Static Strictness

Build and check the changed code with elevated warnings and runtime sanitizers
before accepting the diff:

- **C / C++** (`gcc` / `clang`):
  ```bash
  # Strict warnings + debug symbols + Address/UndefinedBehavior sanitizers
  cc -Wall -Wextra -Werror -g -O1 -fsanitize=address,undefined <sources> -o <bin>
  # For concurrent code, run a separate ThreadSanitizer pass:
  cc -Wall -Wextra -Werror -g -O1 -fsanitize=thread <sources> -o <bin_tsan>
  ```
- **Python**:
  ```bash
  # Bytecode compile check + dev mode (ResourceWarning, DeprecationWarning, tracemalloc)
  python3 -m py_compile <changed_files>
  python3 -X dev -W error -m pytest <target_tests>
  ```
- **Other compiled/typed toolchains**: run the project's strict compile,
  static-analysis, and typecheck commands with warnings treated as errors.
  Never suppress a compiler or sanitizer warning without documenting the root
  cause.

### Stage B — Non-Interactive Debugger Inspection

Trigger targeted, scripted debugger probes when the diff touches complex state
machines, pointer/memory ownership, concurrency, boundary parsing, numeric edge
cases, or subtle control flow:

- **C / C++ (`gdb` / `lldb`)**:
  ```bash
  # GDB batch inspection: breakpoint, run, stack trace, locals, expression check
  gdb -batch \
    -ex "set pagination off" \
    -ex "break <file>:<line>" \
    -ex "run <args>" \
    -ex "bt" \
    -ex "info locals" \
    -ex "print <expr>" \
    ./<bin>

  # LLDB batch equivalent
  lldb -b \
    -o "breakpoint set --file <file> --line <line>" \
    -o "run <args>" \
    -o "bt" \
    -o "frame variable" \
    -o "expr <expr>" \
    ./<bin>
  ```
- **Python (`pdb` / `pydb`)**:
  ```bash
  # Standard library pdb scripted check
  python3 -m pdb \
    -c "b <file>:<line>" \
    -c "c" \
    -c "w" \
    -c "p <expr>" \
    -c "q" \
    <script_or_test_runner>

  # pydb batch equivalent (when pydb is installed)
  pydb --batch -x <commands_file> <script>
  ```

Record the exact probe command and observed invariant in the review output. If
no runnable toolchain exists in the environment, state `"Static-only: <reason>"`
explicitly rather than skipping silently.

### Stage C — Debug & Build Hygiene Gate

Before approving any diff, verify:
- Zero leftover interactive debug hooks (`breakpoint()`, `pdb.set_trace()`,
  `pydb`, `debugger;`, `__asm__("int3")`, stray `printf`/`print` probes).
- No debug-only build flags (`-O0`, disabled assertions/bounds checks,
  hardcoded debug toggles) leaking into release build configurations.
- Production build retains the symbol/observability posture expected by
  `deployment-readiness` (stripped vs. split debug symbols intentional, not
  accidental).

---

## Handoffs

- **Distributed boundaries, slow dependencies, backpressure** → `system-design`.
- **Module interface depth and seams** → `codebase-design` (or
  `improve-architecture` for existing code).
- **Hard bugs needing a red-capable repro and hypothesis loop** →
  `diagnosing-bugs`.
- **Migrations, version skew, canary, rollback** → `deployment-readiness`.
