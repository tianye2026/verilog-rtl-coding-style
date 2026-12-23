# Detailed RTL Coding Rules

This reference consolidates the complete synthesizable Verilog-2001/2005 RTL
coding standard with unique rule IDs for traceability across code reviews,
deviation notes, and `scripts/check_rtl_style.py`.

Severity levels:
- **MUST**: Mandatory requirement. Enforce strictly on all new code; fix
  promptly in existing code.
- **SHALL**: Strongly required. Enforce strictly on all new code; update
  existing code whenever practical. Any justified deviation in new code MUST
  be documented in a comment.
- **RECOMMENDED**: Best practice. Follow in new code; update existing code as
  appropriate.

---

## 1. Naming Conventions (`NAM`)

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `NAM-01` | MUST | Each file contains exactly one `module`. `module` name and filename MUST match exactly. |
| `NAM-02` | SHALL | Both filename and `module` name are lowercase. |
| `NAM-03` | MUST | Every submodule delivered by an IP MUST carry a unified prefix (e.g., `<ip_prefix>_`) to avoid global name collisions across IPs. |
| `NAM-04` | SHALL | Name instances `u_<name>` or `u_<name>_0`, `u_<name>_1`, `u_<name>_2`; repeated instances MUST be numbered starting from `0`. |
| `NAM-05` | MUST | Identifiers MUST begin with a letter and contain only letters, digits, and `_`. |
| `NAM-06` | SHALL | Signal names SHALL NOT end with a digit (avoid `data0`, `con1`; use `data_a`, `cond_a`, or suffixed `_1d`/`_1e`). |
| `NAM-07` | MUST | Never distinguish two identifiers solely by letter case. |
| `NAM-08` | SHALL | Macros, `parameter`, and `localparam` are `UPPER_CASE`; signals are `lower_case`; separate words with `_`. |
| `NAM-09` | MUST | Never use Verilog or VHDL reserved keywords as identifiers (common VHDL traps: `in`, `out`, `buffer`, `signal`, `variable`, `type`, `array`, `record`, `select`, `loop`, `next`, `exit`, `open`, `port`, `map`, `bus`, `register`, `access`, `after`, `alias`, `all`, `attribute`, `block`, `body`, `component`, `configuration`, `constant`, `disconnect`, `downto`, `entity`, `file`, `generic`, `group`, `guarded`, `impure`, `inertial`, `is`, `label`, `library`, `linkage`, `literal`, `new`, `null`, `of`, `on`, `others`, `package`, `postponed`, `procedure`, `process`, `pure`, `range`, `reject`, `rem`, `report`, `return`, `rol`, `ror`, `severity`, `shared`, `sla`, `sll`, `sra`, `srl`, `subtype`, `then`, `to`, `transport`, `unaffected`, `units`, `until`, `use`, `with`). |
| `NAM-10` | RECOMMENDED | Use standard prefixes/suffixes: `_clk` (clock), `_n` (active-low), `_z` (tri-state), `_en` (enable), `_rst_n` (active-low reset), `_1d` (1-cycle delayed), `_1e` (1-cycle early). See [abbreviations-and-macros.md](./abbreviations-and-macros.md). |
| `NAM-11` | SHALL | Block labels after `begin` are `UPPER_CASE`, e.g., `begin : GEN_LANE_LOOP`. |

---

## 2. Commenting Conventions (`CMT`)

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `CMT-01` | SHALL | Every file has a standard English file header stating filename, functional description, `Referenced Submodules` (if applicable), author, creation date, modification history, and copyright notice. See [examples/file_header.v](../examples/file_header.v). |
| `CMT-02` | SHALL | Use `//` for comments; do not use `/* ... */`. |
| `CMT-03` | RECOMMENDED | Document signals, parameters, ports, modules, functions, and processes clearly. |
| `CMT-04` | RECOMMENDED | Record modification reason, date, and author in the file header history table. |
| `CMT-05` | MUST | **No Chinese comments** or full-width punctuation are allowed in RTL comments and file headers. |

---

## 3. Formatting & Preprocessor Rules (`FMT`)

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `FMT-01` | MUST | Use standardized `` `ifdef ... `else ... `endif `` guards for FPGA vs. ASIC cell/memory replacement, behavioral RAM/stdcell simulation, process track selection, DFT bypass (DFT deliverables only), and assertions. See [abbreviations-and-macros.md](./abbreviations-and-macros.md). |
| `FMT-02` | MUST | Never `` `define `` global build/environment/platform/process/simulation/assertion macros inside RTL source files; pass them via project build/sim/synth scripts. |
| `FMT-03` | SHALL | Do not write `` `timescale `` inside RTL files; configure it globally in the compile/sim/synth environment. |
| `FMT-04` | SHALL / RECOMMENDED | Do not define custom macros outside approved global macros; use `parameter` for hardware configurability. |
| `FMT-05` | MUST | No empty modules: every module MUST have at least one `input` and one `output`. |
| `FMT-06` | MUST | Explicitly connect every port by name during instantiation, e.g., `.ab_ack(ab_ack[1:0])`. |
| `FMT-07` | MUST | Every input port of an instantiated submodule MUST be driven. |
| `FMT-08` | RECOMMENDED | One statement per line; keep lines <= 80 characters and wrap cleanly when longer. |
| `FMT-09` | RECOMMENDED | Order declarations as: `parameter` -> ports (`input`, `inout`, `output`) -> `localparam` -> internal signals (`wire`, `reg`). |
| `FMT-10` | SHALL | Declare each parameter on its own line and each signal on its own line. |
| `FMT-11` | MUST | Always declare vectors descending: `rdata[7:0]`, never `rdata[0:7]`. |
| `FMT-12` | MUST | Never declare a group of clocks as a vector; declare each clock signal separately. |
| `FMT-13` | SHALL | Do not leave unused `parameter`, `localparam`, `wire`, or `reg` declarations. |
| `FMT-14` | SHALL / RECOMMENDED | Match bit widths in declarations, comparisons, and assignments explicitly, e.g., `if (a[2:0] == {1'b0, w1[1:0]})` and `c <= 16'h00a3;`. |
| `FMT-15` | SHALL / RECOMMENDED | Align code with spaces (never Tabs); indent nested blocks by 4 spaces. |

---

## 4. Implementation & Architecture Rules (`IMP`)

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `IMP-01` | MUST / SHALL | Avoid `inout` ports on internal functional modules; handle `inout` centrally in a dedicated top-level pad/IO module. |
| `IMP-02` | MUST | Avoid tri-state logic in internal functional modules (only permissible if guaranteed never consumed by another submodule and routed directly to a top-level I/O pad). |
| `IMP-03` | MUST / SHALL | Never drive an `input` internally (MUST); avoid undriven internal signals (SHALL); never leave an `output` port undriven (MUST). |
| `IMP-04` | MUST | Top-level integration modules MUST contain no combinational logic—only submodule instantiations. |
| `IMP-05` | RECOMMENDED | Implement small memories (e.g., < 1 kb) using registers rather than SRAM macros. |
| `IMP-06` | MUST | All `input` and `output` ports of a `module` MUST be unsigned. |
| `IMP-07` | MUST | Convert unsigned inputs to signed via `assign signed_aaa = $signed(aaa);`, compute in signed domain, then convert back via `assign bbb = $unsigned(signed_bbb);` for interconnect/downstream logic. |
| `IMP-08` | MUST | Deliver complete, runnable RTL: never leave `// TODO`, `// FIXME`, `TBD`, or stub/placeholder logic in generated modules. |

### Signed Arithmetic Safety Reminders (`IMP-07`)
- Ensure **every** operand in a signed expression is `signed` (a single
  unsigned operand, part-select, or concatenation `{...}` forces the entire
  expression to evaluate as unsigned in Verilog-2001).
- Wrap sign-extending concatenations with `$signed(...)`, e.g.,
  `$signed({signed_op_a[W-1], signed_op_a})`.
- Use signed literals (e.g., `8'sd1`, `-8'sd1`) or `$signed(...)` when mixing
  constants with signed signals.

---

## 5. Assignment Rules (`ASG`)

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `ASG-01` | MUST | Never assign an initial value in a signal declaration (`reg a = 1'b0;` is forbidden). |
| `ASG-02` | MUST | Sequential `always` blocks MUST use non-blocking assignments (`<=`). Omitting `else` is permitted and represents holding the previous value. |
| `ASG-03` | MUST | Combinational `always` blocks and `assign` statements MUST use blocking assignments (`=`). |
| `ASG-04` | MUST | Combinational logic MUST assign every output on every path. Use a final `else` branch or a leading default assignment; incomplete paths that infer latches are forbidden. |
| `ASG-05` | MUST / RECOMMENDED | Do not implement complex combinational logic inside `assign` statements: combinational logic with **>= 3 decision conditions** (e.g., >= 3 ternary `?:` branches or >= 3 combined condition checks) is considered complex and MUST be implemented in an `always @ *` block; prefer using `assign` only for renaming, wire tie-offs, or direct `$signed`/`$unsigned` casting. |
| `ASG-06` | MUST | Never assign the same signal using both blocking (`=`) and non-blocking (`<=`) assignments. |
| `ASG-07` | RECOMMENDED | Group signals with the same conditions, priority, and logic in one `always` block; separate signals whose conditions or logic differ. |
| `ASG-08` | MUST | If a single `always` block assigns multiple variables, **every `begin-end` block** inside that `always` MUST assign all of those variables simultaneously. |
| `ASG-09` | MUST | Never assign `'x` or `'z` to a signal. |
| `ASG-10` | MUST | Use explicit radix notation for logic values (`1'b0`, `1'b1`, `8'd3`, `16'h00a3`). Decimal integers are allowed for dimensions, indices, replication counts, and width parameters. |
| `ASG-11` | RECOMMENDED | Use replication syntax `{WIDTH{1'b0}}` and `{WIDTH{1'b1}}` for parameterized all-0 / all-1 values. |

---

## 6. Expression & Control Flow Rules (`EXP`)

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `EXP-01` | SHALL | Use parentheses to specify operator precedence; do not rely on default Verilog precedence. |
| `EXP-02` | SHALL | Use logical/comparison operators in `if` conditions (e.g., `if (en == 1'b1)`, `if ((vld == 1'b1) && (rdy == 1'b1))`). |
| `EXP-03` | MUST | Never use `casex`. |
| `EXP-04` | MUST | Every `case` statement MUST include a `default` branch. |
| `EXP-05` | SHALL | Separate state registers, combinational next-state logic, and output/control logic. The third section may use several independent `always` blocks per ASG-07. See [examples/ip_fsm_ctrl.v](../examples/ip_fsm_ctrl.v). |
| `EXP-06` | SHALL | Compare counter (`cnt`) values using `>=` or `<=` instead of `==` to prevent runaway lockup on unexpected states. |

---

## 7. Synthesizability Rules (`SYN`)

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `SYN-01` | MUST | Forbidden non-synthesizable constructs: `disable`, `initial`, `specify`, `===`, `!==`, `fork`/`join`, `while`, `repeat`, `forever`, `deassign`, `force`/`release`, `event`/named events, drive strengths or `#` delays in `assign`, `trireg`/`tri0`/`tri1`/`triand`/`trior`, driving `supply0`/`supply1`, and system tasks `$...` (exceptions: `$signed`/`$unsigned`/`$clog2`, and assertions strictly guarded by `` `ifdef <EDA_ASSERTION_ON> ``). |
| `SYN-02` | MUST | Use plain synthesizable Verilog-2001/2005 only unless the user explicitly opts into SystemVerilog: do NOT mix `logic`, `always_ff`, `always_comb`, `always_latch`, `typedef`, `enum`, `interface`, `unique case`, or `priority case` into `.v` RTL files. |
| `SYN-03` | MUST | No forward references: declare every `parameter`, `localparam`, `wire`, and `reg` before the first line that references it. |
| `SYN-04` | RECOMMENDED | Choose memory dimensions as close to square as practical. |
| `SYN-05` | MUST | Never combine a `parameter` condition and a dynamic signal condition in the same `if` statement; branch on `parameter` values using `generate` / `if` / `endgenerate` with UPPERCASE `begin : GEN_...` labels. |
| `SYN-06` | MUST | Single driver per signal: never drive a signal from multiple `always` blocks or from both `always` and `assign`. |

---

## 8. Synchronous Design & Reset Rules (`CLK`)

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `CLK-01` | MUST | All sequential logic in a module MUST trigger on the same clock edge. If both edges are required, split into two modules (RECOMMENDED: invert clock in the clock-gen module so both modules are `posedge`-triggered). |
| `CLK-02` | MUST | Never generate clocks or resets inside functional modules; centralize in the clock/reset module. |
| `CLK-03` | MUST | Never instantiate buffers on clock paths or reset paths in functional RTL. |
| `CLK-04` | MUST | Implement clock gating exclusively by instantiating an ICG cell. |
| `CLK-05` | MUST | Avoid inferring latches in synthesizable RTL. |
| `CLK-06` | MUST | All clock-domain-crossing (CDC) signals MUST pass through proper synchronizers. |
| `CLK-07` | MUST / RECOMMENDED | Each `always` block has one complete sensitivity list; use `always @ *` for combinational logic. |
| `CLK-08` | MUST | Async-reset `always` lists both clock edge and async-reset edge; sync-reset `always` lists only the clock edge. |
| `CLK-09` | MUST | Write clock edges explicitly as `posedge <clk_name>` or `negedge <clk_name>`. |
| `CLK-10` | MUST | Assert reset asynchronously and synchronize release upstream for each receiving clock domain. Document the input contract and verify the reset source at integration. |
| `CLK-11` | MUST | Never reference multiple reset signals in the same `always` block. |
| `CLK-12` | SHALL | In procedural `always` blocks, express priority with nested `if...else` blocks when they make the hierarchy clearer. `else if` remains legal but is not the team-preferred style. Each combinational path must remain complete. Independent runtime `if` statements are forbidden when conditions can overlap and priority is intended. In `generate`, independent parameter branches are allowed only when conditions are mutually exclusive, complete, and single-driver safe; nested `if...else` is preferred for clarity. |

---

## 9. DFT Rules (`DFT`)

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `DFT-01` | MUST | Never route clock signals or reset signals to the `D` input pin of any DFF (except inside dedicated clock/reset management modules). |
