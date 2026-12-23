---
name: rtl-coding-style
description: >-
  Enforces strict synthesizable Verilog-2001/2005 RTL coding guidelines, naming
  conventions, synchronous design rules, and architectural standards when
  writing, refactoring, or reviewing Verilog/RTL code, IP modules, FSMs,
  filelists, or harden boundaries. Use this skill whenever generating new
  Verilog (.v) modules, modifying RTL logic, or auditing RTL code style.
---

# RTL Coding Style Guide

Use this skill whenever writing, modifying, or reviewing synthesizable Verilog
RTL code. For **new code**, treat both **MUST** and **SHALL** rules as strictly
mandatory. For **existing code**, enforce all **MUST** rules immediately and
prioritize **SHALL** rules during refactoring.

### Rule Precedence & Deviation Discipline
1. **Precedence**: `Explicit user request in this turn` > `Repository custom
   style/template file (if provided)` > `This skill's default rules`.
2. **No silent deviations**: If a specific hardware constraint requires
   deviating from a `SHALL` rule, document the rule ID and reason in an inline
   English `//` comment or in the file header. Never deviate silently from a
   `MUST` rule unless the user explicitly overrides it.

---

## Mandatory Workflow

### Step 1 — Interface & Context Derivation (Before Coding)
Before generating a new module, derive or confirm concisely:
- **IP prefix** (`NAM-03`): Every submodule in an IP MUST carry a unified
  lowercase prefix (e.g., `<ip_prefix>_<func>`).
- **Module role**: Top-level structural wrapper (`IMP-04`), internal functional
  module, 3-block FSM (`EXP-05`), or harden boundary (`HRD-01`..`HRD-06`).
- **Interface summary**: Briefly list module name, parameters (`UPPER_CASE`),
  and unsigned ports (`lower_case`, clocks/resets first) before writing code.
- **Project placeholders**: Check whether the user/repo defines header
  metadata, macro names, or SRAM wrappers; otherwise use placeholders from
  [abbreviations-and-macros.md](./references/abbreviations-and-macros.md).

### Step 2 — Enforce High-Priority Anti-Drift Rules
LLMs frequently violate these rules by default. Enforce every rule strictly
while writing Verilog (see [anti-patterns.md](./references/anti-patterns.md)
for Bad vs. Good examples):

1. **Pure Verilog-2001/2005, complete code, no forward refs (`SYN-02`/`SYN-03`/`IMP-08`)**
   - Use plain synthesizable Verilog-2001/2005 only (NO `logic`, `always_ff`,
     `always_comb`, `always_latch`, `typedef`, `enum`, `interface`,
     `unique case`, `priority case` unless the user explicitly asks for SV).
   - Declare every `parameter`, `localparam`, `wire`, and `reg` before first
     use; single driver per signal (`SYN-06`).
   - NEVER output `// TODO`, `// FIXME`, `TBD`, or stub/placeholder logic.
2. **One module per file, lowercase matching names (`NAM-01`/`NAM-02`/`FMT-05`)**
   - Exactly one `module` per `.v` file; `module` name and filename MUST match
     and be lowercase (e.g., `ip_arb_ctrl.v` -> `module ip_arb_ctrl`).
   - No empty modules (at least one `input` and one `output`).
3. **English-only `//` comments & file header (`CMT-01`/`CMT-02`/`CMT-05`)**
   - NEVER write Chinese characters or full-width punctuation in RTL comments
     or file headers.
   - Use `//` exclusively; NEVER use `/* ... */` block comments.
   - Include the standard English file header
     ([file_header.v](./examples/file_header.v)).
4. **Strict naming rules (`NAM-04`..`NAM-11`)**
   - Start with a letter; letters, digits, `_` only; no case-only distinction;
     no Verilog or VHDL reserved keywords.
   - `parameter` / `localparam` / macros / named `begin` blocks (`GEN_XXXX`):
     **UPPERCASE**.
   - Signals (`input`/`output`/`wire`/`reg`): **lowercase**, underscore
     separated, and **SHALL NOT end with a digit** (`_1d`/`_1e` are valid;
     avoid `data0`/`con1`).
   - Submodule instances: `u_<name>` or `u_<name>_0`, `u_<name>_1` (0-based).
5. **Prefer clear priority branches (`CLK-12`)**
   - In procedural `always` blocks, express a priority chain by nesting the
     next `if` inside the preceding `else` branch; `else if` remains legal
     Verilog, but nested `if...else` is the team-preferred style. Do not use
     independent runtime `if` statements on the same target when conditions
     can overlap and priority is intended.
   - In a `generate` block, parameter conditions are resolved during
     elaboration rather than at runtime. Independent `generate-if` branches
     are allowed only when their conditions are mutually exclusive, complete,
     and cannot create multiple drivers. Nested `if...else` remains preferred
     when it makes the static alternatives clearer.
6. **Formatting & declaration order (`FMT-08`..`FMT-15`)**
   - Spaces only (4-space indent); NEVER use Tab characters.
   - One statement per line; target <= 80 characters per line.
   - One parameter or signal per line, ordered:
     `parameter` -> ports (`input` -> `inout` -> `output`) -> `localparam` ->
     internal `wire` / `reg`.
   - Descending bit ranges only (`[7:0]`, NEVER `[0:7]`); never declare a
     vector of clocks.
   - Explicit width matching and radix literals everywhere (`1'b0`, `8'd3`,
     `16'h00a3`, `{WIDTH{1'b0}}`); NEVER use bare `0` or `1` in logic.
7. **Assignments & `always` blocks (`ASG-01`..`ASG-11`)**
   - NEVER initialize signals at declaration (`reg a = 1'b0;` is forbidden).
   - Sequential `always`: non-blocking `<=` only (`if` may omit `else` to hold).
   - Combinational `always @ *` and `assign`: blocking `=` only; every
     combinational `if` MUST have a complete `else` path to prevent latches
     (`CLK-05`). Prefer the team's explicit final `else` style, with the
     default value assigned there. A leading default assignment is also legal
     when it is clearer.
   - Keep `assign` simple (renaming, `$signed`/`$unsigned`, wire tie-off). Combinational logic with **>= 3 decision conditions** (e.g., >= 3 ternary `?:` branches or >= 3 combined condition checks) is considered complex and MUST be written in an `always @ *` block (`ASG-05`).
   - Group signals with the same conditions, priority, and logic in one
     `always` block. Separate signals whose conditions or logic differ. If an
     `always` assigns multiple variables, every path MUST assign all of them
     (`ASG-07`/`ASG-08`).
   - NEVER assign `'x` or `'z`.
8. **Expressions, FSMs, and Counters (`EXP-01`..`EXP-06`)**
   - Explicit parentheses for operator precedence; explicit logical/comparison
     operators in `if` conditions (`if (en == 1'b1)`).
   - NEVER use `casex`. Every `case` MUST include a `default:` branch.
   - Counter (`cnt`) checks: use `>=` or `<=` instead of `==`.
   - FSMs SHALL separate state registers, combinational next-state logic,
     and output/control logic. The third section may use independent
     `always` blocks per target ([ip_fsm_ctrl.v](./examples/ip_fsm_ctrl.v)).
9. **Ports, Signed Math, Synthesis, Clocking & Macros (`IMP-01`..`IMP-07`, `SYN-01`..`SYN-05`, `CLK-01`..`CLK-11`, `DFT-01`)**
   - All module `input`/`output` ports MUST be **unsigned**. Wrap signed math
     at boundaries with `$signed(...)` and `$unsigned(...)` (and wrap
     sign-extending `{...}` concatenations with `$signed(...)`).
   - Explicit named port connections (`.port(sig)`) with all inputs driven.
   - No internal `inout`/tri-state; top-level wrappers contain instantiations only.
   - Single clock edge per module; unified **async-reset, sync-release**; never
     mix multiple resets in one `always`. Document which upstream reset
     controller synchronizes release for each clock domain. An asynchronous
     sensitivity list alone cannot guarantee synchronous release.
     Never generate clocks/resets or add
     clock/reset buffers internally; use ICG cells for clock gating; never route
     clock/reset to a DFF `D` input (`DFT-01`).
   - Parameter branching MUST use `generate` with UPPERCASE `GEN_...` labels
     (never mix parameter and runtime signal checks in the same `if`).
   - No `initial`, `disable`, `specify`, `===`, `!==`, `fork`/`join`, `while`,
     `repeat`, `forever`, `deassign`, `force`/`release`, `event`, `#` delays in
     `assign`, `trireg`/`tri0`/`tri1`/`triand`/`trior`, driving `supply0`/`1`,
     or unguarded `$...` tasks.
   - Never place `` `timescale `` or local `` `define `` of global build/env
     macros inside RTL files. Guard assertions with `` `ifdef <EDA_ASSERTION_ON> ``.

### Step 3 — Consult Detailed References On Demand
- Full rule catalog with IDs: [references/coding-rules.md](./references/coding-rules.md)
- Bad vs. Good LLM traps: [references/anti-patterns.md](./references/anti-patterns.md)
- IP design, SRAM wrappers & harden rules: [references/ip-and-harden.md](./references/ip-and-harden.md)
- Abbreviations & configurable macro placeholders: [references/abbreviations-and-macros.md](./references/abbreviations-and-macros.md)
- Compliant reference templates:
  [file_header.v](./examples/file_header.v),
  [ip_fsm_ctrl.v](./examples/ip_fsm_ctrl.v),
  [ip_data_proc.v](./examples/ip_data_proc.v)

### Step 4 — Verify before delivery

- Run `python scripts/check_rtl_style.py --strict <path>` when Python is available; use `--coverage` to see the manual/EDA boundary.
- Run Verilator or Icarus when installed. If unavailable, state that EDA lint was not run.
- Before presenting generated RTL, report this compact self-check:
  - `[PASS/FAIL]` Verilog-2001/2005, complete code, no TODO/stub.
  - `[PASS/FAIL]` Module/file name, IP prefix, naming, and English file header/comments.
  - `[PASS/FAIL]` Clear priority branches, complete combinational assignment, and `case default` branches.
  - `[PASS/FAIL]` Sequential/non-blocking and combinational/blocking assignment rules; multi-variable paths complete.
  - `[PASS/FAIL/N/A]` Unsigned ports, signed conversion boundaries, parameter `generate`, and named connections.
  - `[PASS/FAIL/N/A]` FSM structure, counter comparisons, clock/reset/CDC requirements.
  - `[PASS/NOT RUN]` Static checker and Verilator/Icarus status.

---

## Code Review Output Format

When reviewing existing RTL code, group findings by severity and cite the exact
rule ID, file/line, and compliant fix:
- **MUST (Blocking)**: `[RULE-ID] file:line — description & fix`
- **SHALL (Required for New / High Priority)**: `[RULE-ID] file:line — description & fix`
- **RECOMMENDED (Advisory)**: `[RULE-ID] file:line — suggestion`
