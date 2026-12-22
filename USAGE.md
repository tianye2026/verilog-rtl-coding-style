# `rtl-coding-style` 使用说明

## 安装

复制整个 `rtl-coding-style/` 文件夹到目标平台的 Skill 目录即可。常见位置如下：

| 平台 | 项目级位置 |
| :--- | :--- |
| Antigravity | `.agents/skills/rtl-coding-style/` |
| Claude Code | `.claude/skills/rtl-coding-style/` |
| Cursor | `.cursor/skills/rtl-coding-style/`，或将 `SKILL.md` 作为 Project Rule |
| Codex CLI | `.agents/skills/rtl-coding-style/` |
| 网页端 AI | 将 `SKILL.md` 作为规则提示词，按需附带 references 或 examples |

没有终端权限时不需要脚本；文档规则本身可以独立使用。

## 日常调用

写新 RTL：

```text
按 rtl-coding-style 规范编写 dma_fifo_ctrl，使用 Verilog-2001/2005，IP 前缀为 dma_，并给出 RTL 自检摘要。
```

审查已有 RTL：

```text
使用 rtl-coding-style 审查 rtl/xxx.v，按 MUST、SHALL、RECOMMENDED 分级列出问题，引用规则 ID、文件和行号，并给出修复建议。
```

新项目启用前，按需替换 [file_header.v](./rtl-coding-style/examples/file_header.v) 和 [abbreviations-and-macros.md](./rtl-coding-style/references/abbreviations-and-macros.md) 中的占位符。

## 当前编码约定

- `else if` 不是语法错误。优先使用能清楚表达优先级的结构；条件可能同时成立且存在优先级时，不要使用独立的多个 `if`。
- 组合逻辑推荐把默认值写在最终 `else` 分支。开头先写默认值也合法，不能因此报错。无论采用哪种形式，都必须保证所有输出路径被赋值。
- 同一 `always` 块可以赋值多个信号，但这些信号应具有相同的条件、优先级和逻辑；若条件或逻辑不同，应拆分。多变量块的每条路径都必须完整赋值。
- RTL 注释和文件头必须使用 ASCII 英文，禁止中文和全角标点；文件头中的 `Referenced Submodules` 有引用时填写，没有引用时可以省略。

## 静态检查器

脚本只依赖 Python 3.8+ 标准库：

```bash
# 只把 MUST 违规作为阻断项
python rtl-coding-style/scripts/check_rtl_style.py path/to/file_or_dir

# MUST 和 SHALL 都作为阻断项，适合新代码
python rtl-coding-style/scripts/check_rtl_style.py --strict path/to/file_or_dir

# 隐藏 RECOMMENDED 提示
python rtl-coding-style/scripts/check_rtl_style.py --no-recommended path/to/file_or_dir

# 查看脚本能检查什么，以及哪些内容需要人工或 EDA 工具确认
python rtl-coding-style/scripts/check_rtl_style.py --coverage
```

返回值为 `0` 表示当前模式没有阻断项，`1` 表示发现违规，`2` 表示参数或目标路径错误。脚本不能可靠判断 CDC、复位释放、位宽语义、未使用信号、端口连接完整性和综合器特定行为；这些内容仍需人工审查或 EDA 工具验证。

文件头检查关键字段为 `File Name`、`Description`、`Author`、`Create On`、`Copyright` 和 `Modification History`。文件名必须与模块名匹配且为小写；引用子模块字段是可选的。

## 示例和验证

示例位于 `rtl-coding-style/examples/`。在仓库根目录运行：

```bash
python -B -m unittest discover -s tests -v
python -B rtl-coding-style/scripts/check_rtl_style.py --strict rtl-coding-style/examples
```

静态脚本不能替代仿真、综合、CDC 或形式验证。如果本机没有 Verilator 或 Icarus，应明确标记 EDA 检查未执行。
