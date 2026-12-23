# Verilog RTL Coding Style Skill

> 让 AI 写出风格统一、可直接综合的 **Verilog-2001/2005 RTL** 代码——跨平台通用、零工具链绑定，附带可选零依赖静态风格检查器。

直接让 AI 写 Verilog 时，常出现混用 SystemVerilog 语法、中文注释、锁存器隐患、信号命名随意、有符号运算踩坑等问题。本 Skill（`rtl-coding-style`）将成熟的芯片前端 RTL 编码规范封装为 AI 可直接执行的规则包，支持在 **Antigravity、Claude Code、Cursor、Codex CLI 及各类网页端 AI** 之间无缝切换。

---

## 核心功能

- **强约束 RTL 生成**：写新模块时自动执行命名、纯英文文件头与注释、声明顺序、三段式 FSM、异步复位同步释放、无符号端口 + `$signed`/`$unsigned` 边界及 `generate` 参数分支规范，并在输出末尾附带 `[PASS/FAIL]` **自检摘要**。
- **分级 Code Review**：审查已有 `.v` 文件，按 **`MUST`（阻断）/ `SHALL`（高优）/ `RECOMMENDED`（建议）** 分级报告问题，精确到规则 ID、行号与修复方案。
- **防 AI 漂移设计**：内置高频 **Bad vs. Good 反面教材对照**与严格合规的三段式 FSM / 数据通路示例，显著降低模型自由发挥导致的风格走样。
- **多平台零依赖迁移**：核心规则 100% 为纯 Markdown，在无终端权限的网页对话或任意 IDE Agent 中均可独立生效。
- **可选本地静态检查器**：内置零第三方依赖的 Python 3 脚本，可一键扫描 28 项确定性规范，并支持 `--coverage` 查看机检与 Verilator/人工审查的边界。

---

## 快速开始

### 1. 安装到你的 AI 平台

只需复制仓库中的 `rtl-coding-style/` 文件夹到对应路径：

| 平台 | 放置位置 / 用法 |
| :--- | :--- |
| **Antigravity** | `.agents/skills/rtl-coding-style/`（或全局 `~/.gemini/config/skills/`） |
| **Claude Code** | `.claude/skills/rtl-coding-style/`（或全局 `~/.claude/skills/`） |
| **Cursor** | `.cursor/skills/rtl-coding-style/`，或将 `SKILL.md` 设为 Project Rule |
| **Codex CLI** | `.agents/skills/rtl-coding-style/`（或全局 `~/.codex/skills/`） |
| **网页端 AI** | 直接粘贴 [SKILL.md](./rtl-coding-style/SKILL.md) 作为对话首条规则 |

### 2. 日常使用示例

直接用自然语言调用即可（写新模块建议带上 **IP 前缀**）：

- **编写新模块**
  > 按 `rtl-coding-style` 规范编写 `dma_fifo_ctrl`，使用 Verilog-2001/2005，IP 前缀为 `dma_`，并输出 RTL 自检摘要。
- **编写状态机**
  > 按 `rtl-coding-style` 规范用三段式 FSM 编写 `spi_mst_fsm`，包含 `IDLE / TX / WAIT / DONE` 四个状态。
- **审查已有代码**
  > 使用 `rtl-coding-style` 审查 `rtl/xxx.v`，按 `MUST`/`SHALL`/`RECOMMENDED` 分级列出问题并给出修复代码。

### 3. （可选）运行本地风格检查脚本

仅需 Python 3.8+，无需安装任何第三方包：

```bash
# 新代码严格检查（MUST 和 SHALL 违规均返回非 0）
python rtl-coding-style/scripts/check_rtl_style.py --strict path/to/rtl

# 存量代码检查（仅 MUST 违规阻断）
python rtl-coding-style/scripts/check_rtl_style.py path/to/rtl

# 查看脚本机检范围 vs. 人工 / Verilator 审查边界
python rtl-coding-style/scripts/check_rtl_style.py --coverage
```

> 退出码：`0` 通过，`1` 发现违规，`2` 路径或参数错误。静态脚本用于风格与机械规则兜底，不替代仿真、综合、CDC 或形式验证。

---

## 关键规范一览

| 维度 | 核心约定 |
| :--- | :--- |
| **语言与完整性** | 纯 Verilog-2001/2005（除非显式指定 SV）；禁止 `TODO`/`FIXME`/`TBD` 占位符与前向引用 |
| **命名与文件** | 单文件单模块且全小写同名；IP 子模块带统一前缀；参数/块标签大写，信号小写且不以数字结尾 |
| **注释与文件头** | 代码/注释/文件头纯 ASCII 英文，仅用 `//`；包含标准文件头（`Referenced Submodules` 按需填写） |
| **分支与防锁存器** | 过程块推荐在 `else` 内嵌套 `if...else` 表达优先级（`else if` 合法但非团队推荐），禁止重叠独立 `if`；`generate-if` 仅允许互斥、完整且单驱动安全的参数分支；组合逻辑须全路径赋值 |
| **时序与结构** | 时序 `<=`、组合 `=`；判断条件 `>= 3` 个的复杂组合逻辑须用 `always @ *` 实现（`assign` 仅用于简单逻辑/重命名）；同条件逻辑可同块分组且多变量块每分支全赋值；计数器用 `>=`/`<=`；三段式 FSM |
| **边界与架构** | 模块端口必须无符号（内部用 `$signed`/`$unsigned` 转换）；参数分支用 `generate`；含 IP / SRAM Wrapper / Harden 交付规范 |

完整规则表见 [coding-rules.md](./rtl-coding-style/references/coding-rules.md)，核心指令见 [SKILL.md](./rtl-coding-style/SKILL.md)（[中文阅读版](./docs/SKILL.zh-CN.md)），高频踩坑对照见 [anti-patterns.md](./rtl-coding-style/references/anti-patterns.md)。

---

## 项目定制（替换占位符）

仓库已做通用脱敏。落地到具体芯片项目时，按需替换以下两处占位符即可：
- [examples/file_header.v](./rtl-coding-style/examples/file_header.v)：公司名、项目名、作者、邮箱与网址。
- [references/abbreviations-and-macros.md](./rtl-coding-style/references/abbreviations-and-macros.md)：`<PROJECT_ROOT>`、FPGA/工艺编译宏与 SRAM Wrapper 名称。

---

## 仓库结构与验证

```text
docs/
└── SKILL.zh-CN.md                   # SKILL.md 中文阅读对照版（不进入 Skill 包）
rtl-coding-style/
├── SKILL.md                         # AI 核心指令与自检模板
├── references/
│   ├── coding-rules.md              # 完整规则目录与唯一 ID
│   ├── anti-patterns.md             # AI 高频错例 vs 正例
│   ├── ip-and-harden.md             # IP、SRAM Wrapper 与 Harden 规范
│   └── abbreviations-and-macros.md  # 缩略词、编译宏与占位符
├── examples/                        # 合规文件头、三段式 FSM、数据通路示例
└── scripts/check_rtl_style.py       # 可选零依赖 Python 检查脚本
tests/
└── test_rtl_style.py                # 检查器回归单测
```

修改规则或脚本后，运行以下命令验证：

```bash
python -B -m unittest discover -s tests -v
python -B rtl-coding-style/scripts/check_rtl_style.py --strict rtl-coding-style/examples
```
