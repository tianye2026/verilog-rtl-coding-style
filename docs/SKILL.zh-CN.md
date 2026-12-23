---
name: rtl-coding-style
description: >-
  在编写、重构或审查 Verilog/RTL 代码、IP 模块、状态机（FSM）、filelist 或
  Harden 边界时，强制执行严格的可综合 Verilog-2001/2005 RTL 编码规范、命名约定、
  同步设计规则与架构标准。凡涉及生成新 Verilog（.v）模块、修改 RTL 逻辑或审计
  RTL 代码风格时，均应启用本 Skill。
---

# RTL 代码编写规范指南（中文阅读版）

> 本文件为 [rtl-coding-style/SKILL.md](../rtl-coding-style/SKILL.md) 的中文阅读对照版，仅供人类查阅（不放入 `rtl-coding-style/` Skill 包）。如有差异，以英文版 `SKILL.md` 为准。

在编写、修改或审查可综合 Verilog RTL 代码时使用本规范：
- **新写代码**：将 **MUST（必须）** 与 **SHALL（应该）** 均视为强制执行项。
- **存量代码**：立即强制修复所有 **MUST** 违规项，并在重构时优先落地 **SHALL** 项。

### 规则优先级与偏差留痕
1. **覆盖优先级**：`用户在本次对话中的明确要求` > `仓库自定义风格/模板文件（如有提供）` > `本 Skill 默认规则`。
2. **禁止静默偏离**：若因特定硬件约束必须偏离某条 `SHALL` 规则，必须在行内英文 `//` 注释或文件头中写明**规则 ID 与原因**。除非用户明确覆盖，否则绝不允许静默偏离任何 `MUST` 规则。

---

## 强制执行工作流

### 第 1 步 — 编码前推导接口与上下文
在生成新模块之前，先简明确认或推导以下信息：
- **IP 前缀（`NAM-03`）**：同一 IP 下的所有子模块必须携带统一的小写前缀（例如 `<ip_prefix>_<func>`）。
- **模块角色**：顶层纯例化封装（`IMP-04`）、内部功能模块、三段式状态机（`EXP-05`），或 Harden 边界模块（`HRD-01`..`HRD-06`）。
- **接口摘要**：写代码前先简要列出模块名、参数（`UPPER_CASE`）以及无符号端口（`lower_case`，时钟与复位排在最前）。
- **项目占位符**：检查用户或仓库是否提供了文件头元信息、宏名称或 SRAM Wrapper 名称；若未提供，使用 [abbreviations-and-macros.md](../rtl-coding-style/references/abbreviations-and-macros.md) 中的通用占位符。

### 第 2 步 — 强制落实高频反漂移规则
以下规则是 AI 生成 Verilog 时最容易默认违规的项，编码过程中必须严格遵守（错例与正例对照见 [anti-patterns.md](../rtl-coding-style/references/anti-patterns.md)）：

1. **纯 Verilog-2001/2005、完整实现、禁止前向引用（`SYN-02`/`SYN-03`/`IMP-08`）**
   - 仅使用纯可综合 Verilog-2001/2005 语法（除非用户明确要求 SystemVerilog，否则禁止使用 `logic`、`always_ff`、`always_comb`、`always_latch`、`typedef`、`enum`、`interface`、`unique case`、`priority case`）。
   - 所有 `parameter`、`localparam`、`wire`、`reg` 必须先声明后使用；每个信号只能有单一驱动源（`SYN-06`）。
   - 严禁输出 `// TODO`、`// FIXME`、`TBD` 或未实现的占位逻辑。
2. **单文件单模块、全小写且同名（`NAM-01`/`NAM-02`/`FMT-05`）**
   - 每个 `.v` 文件只能包含一个 `module`；模块名与文件名必须完全一致且全小写（例如 `ip_arb_ctrl.v` -> `module ip_arb_ctrl`）。
   - 禁止空模块（至少包含一个 `input` 和一个 `output`）。
3. **纯英文 `//` 注释与标准文件头（`CMT-01`/`CMT-02`/`CMT-05`）**
   - RTL 注释与文件头中严禁出现中文字符或全角标点。
   - 仅使用 `//` 单行注释，严禁使用 `/* ... */` 块注释。
   - 包含标准英文文件头（参考 [file_header.v](../rtl-coding-style/examples/file_header.v)）。
4. **严格命名规则（`NAM-04`..`NAM-11`）**
   - 必须以字母开头，仅包含字母、数字与 `_`；禁止仅靠大小写区分标识符；禁止使用 Verilog 或 VHDL 保留字。
   - `parameter` / `localparam` / 宏 / `begin` 后的命名块（如 `GEN_XXXX`）：**全大写**。
   - 信号（`input`/`output`/`wire`/`reg`）：**全小写**、下划线分词，且**不应以数字结尾**（`_1d`/`_1e` 合法，避免 `data0`/`con1`）。
   - 子模块例化名：`u_<name>` 或 `u_<name>_0`、`u_<name>_1`（从 `0` 开始编号）。
5. **清晰表达优先级分支（`CLK-12`）**
   - 在过程块 `always` 中，团队推荐在上一级 `else` 分支中嵌套下一级 `if...else` 来显式表达优先级链；`else if` 语法合法，但非团队推荐风格。禁止对同一信号使用条件可能重叠的多个独立 `if` 隐含优先级（组合逻辑仍须保证全路径赋值，时序逻辑可省略末级 `else` 表示保持）。
   - `generate` 中的参数判断在展开阶段静态求值，不是运行时判断。独立 `generate-if` 只有在条件互斥、覆盖完整且不会形成多驱动时才允许；为了可读性，仍优先使用嵌套 `if...else`。
6. **格式规范与声明顺序（`FMT-08`..`FMT-15`）**
   - 仅使用空格对齐（推荐 4 空格缩进），严禁使用 Tab。
   - 一条语句占一行，建议每行不超过 80 个字符。
   - 每个参数或信号单独占一行，按以下顺序排列：`parameter` -> 接口端口（`input` -> `inout` -> `output`）-> `localparam` -> 内部 `wire` / `reg`。
   - 多 bit 位宽必须降序声明（`[7:0]`，严禁 `[0:7]`）；严禁以向量形式定义一组时钟信号。
   - 位宽显式匹配，逻辑常量必须使用基数表示法（`1'b0`、`8'd3`、`16'h00a3`、`{WIDTH{1'b0}}`），逻辑中禁止写裸 `0` 或 `1`。
7. **赋值规则与 `always` 块纪律（`ASG-01`..`ASG-11`）**
   - 严禁在信号声明时赋初值（如 `reg a = 1'b0;` 禁止）。
   - 时序 `always`：仅使用非阻塞赋值 `<=`（`if` 后可省略 `else` 表示保持）。
   - 组合 `always @ *` 与 `assign`：仅使用阻塞赋值 `=`；组合逻辑每条路径必须完整赋值以防止产生锁存器（`CLK-05`）。优先采用团队约定的最终 `else` 写默认值风格；当逻辑更清晰时，在块开头先赋默认值同样合法。
   - `assign` 保持简洁（重命名、`$signed`/`$unsigned` 转换、简单连线绑定）；**判断条件数量 `>= 3` 个时视为复杂组合逻辑**（如 `>= 3` 个三目 `?:` 分支或 `>= 3` 个组合条件判断），必须使用 `always @ *` 块实现（`ASG-05`）。
   - 条件、优先级与逻辑相同的信号可归入同一个 `always` 块；条件或逻辑不同的信号应拆分。若单个 `always` 块赋值多个变量，则每条分支路径都必须对这几个变量全部赋值（`ASG-07`/`ASG-08`）。
   - 严禁给信号赋 `'x` 或 `'z`。
8. **表达式、状态机与计数器（`EXP-01`..`EXP-06`）**
   - 使用括号显式标明运算优先级；`if` 判断条件使用显式逻辑/比较运算符（如 `if (en == 1'b1)`）。
   - 严禁使用 `casex`；每个 `case` 必须包含 `default:` 分支。
   - 计数器（`cnt`）边界判断使用 `>=` 或 `<=` 替代 `==`。
   - 状态机应拆分为三个功能段：状态寄存器、组合次态逻辑、以及输出/控制逻辑（第三段可按目标信号拆成多个独立 `always` 块，参考 [ip_fsm_ctrl.v](../rtl-coding-style/examples/ip_fsm_ctrl.v)）。
9. **端口、有符号运算、可综合性、时钟复位与编译宏（`IMP-01`..`IMP-07`、`SYN-01`..`SYN-05`、`CLK-01`..`CLK-11`、`DFT-01`）**
   - 模块所有 `input`/`output` 端口必须为**无符号数**；有符号运算在边界处显式使用 `$signed(...)` 与 `$unsigned(...)` 转换（符号扩展拼接 `{...}` 也必须包一层 `$signed(...)`）。
   - 子模块例化必须采用显式命名端口连接（`.port(sig)`），所有输入端口必须有驱动。
   - 内部功能模块禁止使用 `inout` 与三态逻辑；顶层集成模块仅包含子模块例化，不含组合逻辑。
   - 单模块内仅使用同一时钟沿；统一采用**异步复位、同步释放**策略；同一 `always` 块禁止混用多个复位信号。须注明每个时钟域由哪个上游复位控制器负责同步释放（仅写异步敏感列表本身无法保证同步释放）。禁止模块内部生成时钟/复位或手动插时钟/复位 buffer；门控时钟必须调用 ICG cell；禁止将时钟或复位送入 DFF 的 `D` 端（`DFT-01`）。
   - 参数分支必须使用 `generate` + 大写块标签 `GEN_...`（严禁把参数判断与运行时信号判断混在同一个 `if` 中）。
   - 禁止不可综合语法：`initial`、`disable`、`specify`、`===`、`!==`、`fork`/`join`、`while`、`repeat`、`forever`、`deassign`、`force`/`release`、`event`、`assign` 中的 `#` 延时、`trireg`/`tri0`/`tri1`/`triand`/`trior`、驱动 `supply0`/`supply1`、以及未受断言宏保护的 `$...` 系统任务。
   - RTL 文件内禁止出现 `` `timescale ``，禁止本地 `` `define `` 全局构建/环境/平台/工艺宏；断言必须包裹在 `` `ifdef <EDA_ASSERTION_ON> `` 中。

### 第 3 步 — 按需查阅详细参考文档
- 完整规则目录（含规则 ID）：[coding-rules.md](../rtl-coding-style/references/coding-rules.md)
- AI 高频错例 vs 正例对照：[anti-patterns.md](../rtl-coding-style/references/anti-patterns.md)
- IP 设计、SRAM Wrapper 与 Harden 规范：[ip-and-harden.md](../rtl-coding-style/references/ip-and-harden.md)
- 常用缩略词与可配置宏占位符：[abbreviations-and-macros.md](../rtl-coding-style/references/abbreviations-and-macros.md)
- 合规参考模板：
  [file_header.v](../rtl-coding-style/examples/file_header.v)、
  [ip_fsm_ctrl.v](../rtl-coding-style/examples/ip_fsm_ctrl.v)、
  [ip_data_proc.v](../rtl-coding-style/examples/ip_data_proc.v)

### 第 4 步 — 交付前验证
- 环境有 Python 时，运行 `python scripts/check_rtl_style.py --strict <path>`；可用 `--coverage` 查看脚本机检与人工/EDA 审查的边界。
- 本机装有 Verilator 或 Icarus Verilog 时，一并运行语法与位宽 Lint；若未安装，明确说明 EDA Lint 未执行，严禁编造通过结果。
- 展示生成的 RTL 代码前，必须输出以下紧凑自检摘要：
  - `[PASS/FAIL]` 纯 Verilog-2001/2005、完整可综合代码、无 TODO/占位符。
  - `[PASS/FAIL]` 模块/文件名匹配、IP 前缀、命名规范与纯英文文件头/注释。
  - `[PASS/FAIL]` 优先级分支清晰、组合逻辑全路径赋值与 `case default` 分支完整。
  - `[PASS/FAIL]` 时序非阻塞 / 组合阻塞赋值纪律；多变量块每分支完整赋值。
  - `[PASS/FAIL/N/A]` 无符号端口、有符号转换边界、参数 `generate` 分支与显式命名端口例化。
  - `[PASS/FAIL/N/A]` FSM 三段结构、计数器 `>=`/`<=` 比较、时钟/复位/CDC 要求。
  - `[PASS/NOT RUN]` 静态检查脚本与 Verilator / Icarus 执行状态。

---

## Code Review 输出格式

审查已有 RTL 代码时，按严重级别分组输出，并精确标注规则 ID、文件/行号与合规修复建议：
- **MUST（阻断项）**：`[RULE-ID] file:line — 问题描述与修复方案`
- **SHALL（新代码必改 / 高优先级）**：`[RULE-ID] file:line — 问题描述与修复方案`
- **RECOMMENDED（优化建议）**：`[RULE-ID] file:line — 改进建议`
