# RTL Coding Style Skill 维护交接

## 来源和目标

Skill 基于通用芯片前端 RTL 编码规范蓝本整理为可复制到不同 AI 平台的 Verilog-2001/2005 规则。工程专属公司名、项目名、工艺宏和 SRAM wrapper 已替换为占位符；单个具体工程中的例外不应反向写入通用 Skill。

## 目录职责

- `rtl-coding-style/SKILL.md`：AI 使用时直接读取的核心规则和工作流。
- `rtl-coding-style/references/coding-rules.md`：完整规则表和唯一规则 ID。
- `rtl-coding-style/references/anti-patterns.md`：高频错误的 Bad/Good 示例。
- `rtl-coding-style/references/ip-and-harden.md`：IP、SRAM wrapper 和 Harden 边界规则。
- `rtl-coding-style/references/abbreviations-and-macros.md`：缩略词、宏和工程占位符。
- `rtl-coding-style/examples/`：文件头、FSM 和数据处理示例。
- `rtl-coding-style/scripts/check_rtl_style.py`：零依赖静态检查器；`--coverage` 显示自动检查与人工/EDA 检查边界。

## 已确认的规则取向

- 中文注释和文件头中的中文/全角字符为 `MUST` 禁止项。
- `else if` 合法，但优先用于清晰的单一优先级链；重叠条件不应使用独立 `if` 隐含优先级。
- 组合逻辑优先使用最终 `else` 写默认值；开头默认赋值也合法，关键是所有路径完整赋值。
- 多变量 `always` 按相同条件、优先级和逻辑分组，而不是强制一块只赋值一个变量。
- `Referenced Submodules` 为可选文件头字段，有引用子模块时填写，不作为检查器的固定要求。

## 验证

```bash
python -B -m unittest discover -s tests -v
python -B rtl-coding-style/scripts/check_rtl_style.py --strict rtl-coding-style/examples
python -B rtl-coding-style/scripts/check_rtl_style.py --coverage
```

当前脚本为零依赖 Python 工具。它不能替代仿真、综合、CDC、复位释放、位宽语义和形式验证。新增规则时应同步更新 `coding-rules.md`、必要的测试和 `--coverage` 注册表，并重新执行上述命令。

## 维护边界

保持 Skill 简洁、通用、可迁移。不要为单个工程加入命名例外、告警豁免或复杂配置系统；项目差异应由项目自己的规则文件或用户明确要求处理。
