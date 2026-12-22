# RTL Coding Style Skill

`rtl-coding-style` 是一套面向 Verilog-2001/2005 RTL 的通用 Skill，用于约束 AI 编写、重构和审查可综合 RTL。它同时提供纯文档规则和一个零依赖 Python 静态检查器，便于复制到不同 AI 平台或接入本地流程。

## 目录

```text
rtl-coding-style/
├── SKILL.md                         # AI 直接读取的核心规则
├── references/
│   ├── coding-rules.md              # 完整规则与规则 ID
│   ├── anti-patterns.md             # 高频错误与正确写法
│   ├── ip-and-harden.md             # IP、SRAM wrapper、Harden 规则
│   └── abbreviations-and-macros.md  # 缩略词和工程占位符
├── examples/                        # 文件头、FSM、数据处理示例
└── scripts/check_rtl_style.py       # 可选的零依赖静态检查器
```

只需要复制整个 `rtl-coding-style/` 目录即可迁移。支持的典型放置位置包括项目的 `.agents/skills/`、`.claude/skills/`、`.cursor/skills/` 或 `~/.codex/skills/`。不支持执行脚本的平台可以只使用 `SKILL.md`、`references/` 和 `examples/`。

Skill 当前的关键约定包括：

- 使用纯 Verilog-2001/2005，除非用户明确选择 SystemVerilog。
- RTL 注释和文件头禁止中文及全角字符。
- `else if` 合法，但只用于表达清晰的单一优先级链；不要用可能重叠的独立 `if` 隐含优先级。
- 组合逻辑优先采用最终 `else` 写默认值，开头默认赋值在确实更清晰时也合法；核心要求是所有路径完整赋值。
- 相同条件、优先级和逻辑的信号可以放在一个 `always` 块中，逻辑不同的信号应拆分。

## 最短检查命令

```bash
python rtl-coding-style/scripts/check_rtl_style.py path/to/rtl
python rtl-coding-style/scripts/check_rtl_style.py --strict path/to/rtl
python rtl-coding-style/scripts/check_rtl_style.py --coverage
```

完整使用说明见 [USAGE.md](./USAGE.md)，核心规则见 [rtl-coding-style/SKILL.md](./rtl-coding-style/SKILL.md)。
