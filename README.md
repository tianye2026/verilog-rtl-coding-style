# Verilog RTL Coding Style Skill (`rtl-coding-style`)

一套面向多 AI 平台的**可综合 Verilog-2001/2005 RTL 编码规范 Skill**，用于约束 AI 编写、重构和审查 RTL 代码。采用 **“纯文档核心跨平台自包含 + 可选零依赖 Python 静态检查器”** 设计，便于复制到任意 AI 平台或接入本地流程。

## 目录结构

```text
rtl-coding-style/
├── SKILL.md                         # AI 直接读取的核心规则、工作流与自检摘要
├── references/
│   ├── coding-rules.md              # 完整规则目录与唯一规则 ID（NAM/CMT/FMT/IMP/ASG/EXP/SYN/CLK/DFT）
│   ├── anti-patterns.md             # AI 高频错例与正确写法对照
│   ├── ip-and-harden.md             # IP、SRAM Wrapper 与 Harden 边界规则（IP/HRD）
│   └── abbreviations-and-macros.md  # 信号缩略词、编译保护宏与工程占位符
├── examples/                        # 文件头、三段式 FSM 与数据处理合规范例
└── scripts/check_rtl_style.py       # 可选的零依赖 Python 3 静态检查器
tests/
└── test_rtl_style.py                # 检查器回归单元测试
```

## 安装与多平台复用

直接复制整个 `rtl-coding-style/` 目录到目标平台的 Skill 目录即可：

| 平台 | 常见放置路径 / 用法 |
| :--- | :--- |
| **Antigravity** | `.agents/skills/rtl-coding-style/`（或全局 `~/.gemini/config/skills/`） |
| **Claude Code** | `.claude/skills/rtl-coding-style/`（或全局 `~/.claude/skills/`） |
| **Cursor** | `.cursor/skills/rtl-coding-style/`，或将 `SKILL.md` 作为 Project Rule |
| **Codex CLI** | `.agents/skills/rtl-coding-style/`（或全局 `~/.codex/skills/`） |
| **网页端 AI** | 复制 `rtl-coding-style/SKILL.md` 作为规则提示词，按需附带 `references/` 或 `examples/` |

> 没有终端权限时不需要运行脚本；文档规则本身完全独立可用。

## 日常使用

- **编写新 RTL**：
  ```text
  按 rtl-coding-style 规范编写 dma_fifo_ctrl，使用 Verilog-2001/2005，IP 前缀为 dma_，并输出 RTL 自检摘要。
  ```
- **审查已有 RTL**：
  ```text
  使用 rtl-coding-style 审查 rtl/xxx.v，按 MUST、SHALL、RECOMMENDED 分级列出问题，引用规则 ID、文件和行号，并给出修复建议。
  ```
- **项目定制**：新项目启用前，按需替换 [file_header.v](./rtl-coding-style/examples/file_header.v) 与 [abbreviations-and-macros.md](./rtl-coding-style/references/abbreviations-and-macros.md) 中的工程占位符（公司名、项目根变量、工艺/FPGA 宏、SRAM Wrapper 名）。

## 核心编码约定摘要

完整条款见 [rtl-coding-style/SKILL.md](./rtl-coding-style/SKILL.md) 与 [coding-rules.md](./rtl-coding-style/references/coding-rules.md)：

- **纯 Verilog-2001/2005**：除非用户明确指定，否则禁止在 `.v` RTL 中混用 SystemVerilog 语法；禁止 `TODO`/`FIXME`/`TBD` 占位符与前向引用。
- **纯英文 ASCII**：RTL 代码、注释与文件头禁止中文及全角字符；仅使用 `//` 注释；文件头必填 `File Name`、`Description`、`Author`、`Create On`、`Copyright`、`Modification History`（`Referenced Submodules` 有引用时填写，无引用可省略）。
- **分支与组合逻辑**：`else if` 合法，但仅用于清晰表达单一优先级链，禁止用可能重叠的独立 `if` 隐含优先级；组合逻辑推荐在最终 `else` 赋默认值，开头默认赋值同样合法，核心是所有路径完整赋值防锁存器。
- **时序与分组**：相同条件、优先级和逻辑的信号可共用一个 `always` 块，不同逻辑应拆分；多变量块的每条分支都必须完整赋值。
- **端口与有符号边界**：模块端口必须无符号，有符号运算显式使用 `$signed(...)` / `$unsigned(...)` 转换边界；参数分支使用 `generate` + 大写块标签。

## 可选静态检查器

`scripts/check_rtl_style.py` 仅依赖 Python 3.8+ 标准库：

```bash
# 只把 MUST 违规作为阻断项
python rtl-coding-style/scripts/check_rtl_style.py path/to/file_or_dir

# MUST 和 SHALL 均作为阻断项（推荐用于新代码）
python rtl-coding-style/scripts/check_rtl_style.py --strict path/to/file_or_dir

# 隐藏 RECOMMENDED 建议
python rtl-coding-style/scripts/check_rtl_style.py --strict --no-recommended path/to/file_or_dir

# 查看脚本自动检查的规则 ID 与需人工/EDA 验证的边界
python rtl-coding-style/scripts/check_rtl_style.py --coverage
```

退出码：`0` 通过，`1` 发现阻断违规，`2` 参数或路径错误。静态脚本不能替代仿真、综合、CDC、复位释放、位宽语义或形式验证；若本地未安装 Verilator 或 Icarus，应明确标注 EDA Lint 未执行。

## 维护与验证

修改规则、示例或检查脚本后，应同步更新 `coding-rules.md`、`tests/test_rtl_style.py` 与 `--coverage` 注册表，并运行全量验证：

```bash
python -B -m unittest discover -s tests -v
python -B rtl-coding-style/scripts/check_rtl_style.py --strict rtl-coding-style/examples
python -B rtl-coding-style/scripts/check_rtl_style.py --coverage
```

维护边界：保持 Skill 通用、简洁、可迁移；不要将单个项目的特例命名或豁免写回通用 Skill，项目差异应通过项目级规则文件或用户显式指令覆盖。
