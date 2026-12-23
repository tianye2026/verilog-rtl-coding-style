#!/usr/bin/env python3
"""
Zero-dependency static RTL coding style checker for the rtl-coding-style skill.

Checks synthesizable Verilog-2001/2005 (.v) files against deterministic syntax,
naming, commenting, formatting, and synthesizability rules, mapped to canonical
Rule IDs from references/coding-rules.md. Standard library only (Python 3.8+).
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


SEVERITY_ORDER = {"MUST": 0, "SHALL": 1, "RECOMMENDED": 2}

# Automated vs. manual rule coverage registry (keeps verification boundaries transparent)
AUTOMATED_RULES: Dict[str, str] = {
    "NAM-01": "Single module per file & module name matches filename",
    "NAM-02": "Lowercase module name and filename",
    "NAM-06": "Signal names shall not end with a digit",
    "NAM-07": "No case-only identifier distinction",
    "NAM-08": "UPPER_CASE params/macros and lower_case signals",
    "NAM-09": "No VHDL reserved words as identifiers",
    "NAM-11": "UPPER_CASE named begin block labels",
    "CMT-01": "Leading // header fields and matching filename (template format)",
    "CMT-02": "Use '//' comments only (no '/* ... */')",
    "CMT-05": "No Chinese or full-width characters in comments, headers, or RTL code",
    "FMT-02": "No local `define of global env/build/platform macros",
    "FMT-03": "No `timescale inside RTL files",
    "FMT-04": "Avoid custom `define macros (prefer parameter)",
    "FMT-05": "No empty modules (must have input and output)",
    "FMT-08": "Recommended line length <= 80 characters",
    "FMT-10": "One port/signal declaration per line",
    "FMT-11": "Descending bit ranges only ([MSB:LSB], no [0:7])",
    "FMT-12": "No clock vectors (declare clocks separately)",
    "FMT-15": "Spaces only (no Tab characters)",
    "IMP-06": "Module input/output ports must be unsigned",
    "IMP-08": "No TODO/FIXME/TBD placeholder stubs",
    "ASG-01": "No signal initialization at declaration",
    "ASG-05": "Complex combinational logic (>= 3 conditions) must use always @ * (script flags >= 3 ternary ?: in assign; complex boolean checks stay manual)",
    "ASG-09": "No 'x or 'z logic literals",
    "EXP-03": "No 'casex' statements",
    "EXP-04": "Every 'case'/'casez' has a 'default:' branch",
    "EXP-06": "Counter ('cnt') comparisons prefer '>=' or '<=' over '=='",
    "SYN-01": "Forbidden non-synthesizable keywords, ===/!==, assign delays, unguarded $tasks",
    "SYN-02": "Plain Verilog-2001/2005 only (no SystemVerilog constructs in .v)",
}

MANUAL_OR_EDA_RULES: Dict[str, str] = {
    "NAM-03": "Unified IP submodule prefix across all submodules",
    "NAM-04": "0-based instance naming (u_xx, u_xx_0/1/2)",
    "NAM-05": "Identifier charset (letter start; compiler/EDA verified)",
    "NAM-10": "Standard suffixes (_clk, _rst_n, _en, _1d, _1e) & abbreviations",
    "CMT-03": "Meaningful documentation on signals, params, ports, processes",
    "CMT-04": "Modification history updated in file header",
    "FMT-01": "Proper platform/process/sim/DFT `ifdef guard usage",
    "FMT-06": "Explicit named port connections on all instantiations",
    "FMT-07": "All instantiated submodule input ports are driven",
    "FMT-09": "Declaration ordering (param -> ports -> localparam -> wire/reg)",
    "FMT-13": "No unused parameter/localparam/wire/reg (EDA lint recommended)",
    "FMT-14": "Explicit bit-width matching (EDA lint recommended)",
    "IMP-01": "No inout ports in internal functional modules",
    "IMP-02": "No tri-state logic in internal functional modules",
    "IMP-03": "No driving inputs; no undriven outputs/internal signals",
    "IMP-04": "Top-level integration module contains instantiations only",
    "IMP-05": "Small memories (<1 kb) implemented with registers",
    "IMP-07": "Proper $signed/$unsigned arithmetic boundary conversion",
    "ASG-02": "Sequential always uses non-blocking '<=' only",
    "ASG-03": "Combinational always and assign use blocking '=' only",
    "ASG-04": "Combinational outputs are assigned on every path (no latch)",
    "ASG-06": "No mixed blocking & non-blocking on the same signal",
    "ASG-07": "Group signals with the same conditions and logic; separate different groups",
    "ASG-08": "Multi-variable always assigns ALL targets in every branch",
    "ASG-10": "All numeric constants use radix notation (1'b0, 8'd3, etc.)",
    "ASG-11": "Parameterized all-0/all-1 uses {WIDTH{1'b0}} / {WIDTH{1'b1}}",
    "EXP-01": "Explicit parentheses for operator precedence",
    "EXP-02": "Explicit logical/comparison operators in 'if' conditions",
    "EXP-05": "Three functional FSM sections",
    "SYN-03": "No forward references (declare before use)",
    "SYN-04": "Memory aspect ratio close to square",
    "SYN-05": "Parameter branching uses 'generate' (not mixed with signal 'if')",
    "SYN-06": "Single driver per signal (no multi-driver conflicts)",
    "CLK-01": "Single clock edge per module",
    "CLK-02": "No clock/reset generation inside functional modules",
    "CLK-03": "No manual buffers on clock/reset paths",
    "CLK-04": "Clock gating via ICG cell only",
    "CLK-05": "No inferred latches (EDA lint recommended)",
    "CLK-06": "All CDC paths properly synchronized",
    "CLK-07": "Single complete sensitivity list (always @ * for comb)",
    "CLK-08": "Async vs. sync reset sensitivity discipline",
    "CLK-09": "Explicit posedge/negedge clock syntax",
    "CLK-10": "Async reset with synchronous release strategy",
    "CLK-11": "No multiple resets in one always block",
    "CLK-12": "Prefer nested if...else in always (else if legal, no overlapping independent if); static mutually exclusive generate-if only",
    "DFT-01": "No clock/reset routed to DFF D-pin",
    "IP-01..08": "IP register offset map, 4KB grain, filelists, SRAM wrappers & TP hazard",
    "HRD-01..06": "Harden registered I/O, no sync dual clocks, parameter-free top",
}

VHDL_RESERVED_WORDS = {
    "abs", "access", "after", "alias", "all", "architecture", "array",
    "assert", "attribute", "block", "body", "buffer", "bus", "component",
    "configuration", "constant", "disconnect", "downto", "elsif", "entity",
    "exit", "file", "generic", "group", "guarded", "impure", "in", "inertial",
    "is", "label", "library", "linkage", "literal", "loop", "map", "mod",
    "new", "next", "null", "of", "on", "open", "others", "out", "package",
    "port", "postponed", "procedure", "process", "pure", "range", "record",
    "register", "reject", "rem", "report", "return", "rol", "ror", "select",
    "severity", "shared", "signal", "sla", "sll", "sra", "srl", "subtype",
    "then", "to", "transport", "type", "unaffected", "units", "until", "use",
    "variable", "with",
}

FORBIDDEN_KEYWORDS = [
    ("initial", "MUST", "SYN-01", "Do not use 'initial' in synthesizable RTL; use reset."),
    ("disable", "MUST", "SYN-01", "Do not use 'disable' in synthesizable RTL."),
    ("specify", "MUST", "SYN-01", "Do not use 'specify' blocks in synthesizable RTL."),
    ("fork", "MUST", "SYN-01", "Do not use 'fork'/'join' in synthesizable RTL."),
    ("join", "MUST", "SYN-01", "Do not use 'fork'/'join' in synthesizable RTL."),
    ("while", "MUST", "SYN-01", "Do not use 'while' loops in synthesizable RTL."),
    ("repeat", "MUST", "SYN-01", "Do not use 'repeat' loops in synthesizable RTL."),
    ("forever", "MUST", "SYN-01", "Do not use 'forever' loops in synthesizable RTL."),
    ("deassign", "MUST", "SYN-01", "Do not use 'deassign' in synthesizable RTL."),
    ("force", "MUST", "SYN-01", "Do not use 'force'/'release' in synthesizable RTL."),
    ("release", "MUST", "SYN-01", "Do not use 'force'/'release' in synthesizable RTL."),
    ("trireg", "MUST", "SYN-01", "Do not use 'trireg' nets."),
    ("tri0", "MUST", "SYN-01", "Do not use 'tri0' nets."),
    ("tri1", "MUST", "SYN-01", "Do not use 'tri1' nets."),
    ("triand", "MUST", "SYN-01", "Do not use 'triand' nets."),
    ("trior", "MUST", "SYN-01", "Do not use 'trior' nets."),
    ("casex", "MUST", "EXP-03", "Do not use 'casex'; use 'case' with a default branch."),
]

SV_ONLY_KEYWORDS = [
    ("logic", "SystemVerilog 'logic' is disallowed in Verilog-2001/2005 .v RTL; use 'wire'/'reg'."),
    ("always_ff", "SystemVerilog 'always_ff' is disallowed in .v RTL; use 'always @ (posedge ...)'."),
    ("always_comb", "SystemVerilog 'always_comb' is disallowed in .v RTL; use 'always @ *'."),
    ("always_latch", "SystemVerilog 'always_latch' is disallowed in .v RTL."),
    ("typedef", "SystemVerilog 'typedef' is disallowed in Verilog-2001/2005 .v RTL."),
    ("enum", "SystemVerilog 'enum' is disallowed in .v RTL; use 'localparam'."),
    ("interface", "SystemVerilog 'interface' is disallowed in Verilog-2001/2005 .v RTL."),
    ("modport", "SystemVerilog 'modport' is disallowed in Verilog-2001/2005 .v RTL."),
]

ALLOWED_SYSTEM_FUNCS = {"$signed", "$unsigned", "$clog2"}

ENV_MACRO_PATTERNS = [
    re.compile(r"^FPGA_"),
    re.compile(r"^EDA_"),
    re.compile(r"_TRACK$"),
    re.compile(r"^T\d+_\d+TRACK$"),
]

ASSERTION_GUARD_RE = re.compile(r"`ifdef\s+\w*ASSER\w*", re.IGNORECASE)
PLACEHOLDER_RE = re.compile(r"\b(TODO|FIXME|TBD)\b")


@dataclass
class Finding:
    path: str
    line: int
    severity: str
    rule_id: str
    slug: str
    message: str


def strip_comments_and_strings(
    lines: List[str],
) -> Tuple[List[str], List[Tuple[int, str]], Dict[int, str]]:
    """Return code-only lines, block comment locations, and comment text by line."""
    code_lines: List[str] = []
    block_comments: List[Tuple[int, str]] = []
    comment_text_by_line: Dict[int, str] = {}
    in_block_comment = False

    for idx, raw_line in enumerate(lines, start=1):
        out_chars: List[str] = []
        i = 0
        n = len(raw_line)
        in_string = False

        while i < n:
            ch = raw_line[i]
            nxt = raw_line[i + 1] if i + 1 < n else ""

            if in_block_comment:
                comment_text_by_line[idx] = comment_text_by_line.get(idx, "") + ch
                if ch == "*" and nxt == "/":
                    in_block_comment = False
                    comment_text_by_line[idx] += "/"
                    out_chars.extend([" ", " "])
                    i += 2
                else:
                    out_chars.append(" ")
                    i += 1
                continue

            if in_string:
                if ch == "\\" and i + 1 < n:
                    out_chars.extend([" ", " "])
                    i += 2
                    continue
                if ch == '"':
                    in_string = False
                out_chars.append(" ")
                i += 1
                continue

            if ch == "/" and nxt == "/":
                comment_text_by_line[idx] = comment_text_by_line.get(idx, "") + raw_line[i + 2:]
                out_chars.extend([" "] * (n - i))
                break

            if ch == "/" and nxt == "*":
                in_block_comment = True
                block_comments.append((idx, raw_line.strip()))
                comment_text_by_line[idx] = comment_text_by_line.get(idx, "")
                out_chars.extend([" ", " "])
                i += 2
                continue

            if ch == '"':
                in_string = True
                out_chars.append(" ")
                i += 1
                continue

            out_chars.append(ch)
            i += 1

        code_lines.append("".join(out_chars))

    return code_lines, block_comments, comment_text_by_line


def is_env_macro(name: str) -> bool:
    return any(pat.search(name) for pat in ENV_MACRO_PATTERNS)


def print_coverage() -> None:
    print("=== Automated Rules (checked by scripts/check_rtl_style.py) ===")
    for rid, desc in AUTOMATED_RULES.items():
        print(f"  {rid:<10} {desc}")
    print("\n=== Manual / EDA-Lint Rules (verified by AI self-check / Verilator / reviewer) ===")
    for rid, desc in MANUAL_OR_EDA_RULES.items():
        print(f"  {rid:<10} {desc}")
    print(
        f"\nSummary: {len(AUTOMATED_RULES)} automated rule IDs, "
        f"{len(MANUAL_OR_EDA_RULES)} manual/EDA rule groups."
    )


def check_file(filepath: Path, max_line_len: int = 80) -> List[Finding]:
    findings: List[Finding] = []
    path_str = str(filepath)

    try:
        raw_text = filepath.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raw_text = filepath.read_text(encoding="utf-8", errors="replace")
        findings.append(
            Finding(
                path_str,
                1,
                "MUST",
                "CMT-05",
                "encoding",
                "File is not valid UTF-8; ensure pure ASCII English text.",
            )
        )

    if raw_text.startswith("\ufeff"):
        raw_text = raw_text[1:]
        findings.append(
            Finding(
                path_str,
                1,
                "RECOMMENDED",
                "CMT-05",
                "no-utf8-bom",
                "UTF-8 BOM detected at start of file; save as plain ASCII/UTF-8 without BOM.",
            )
        )

    lines = raw_text.splitlines()
    code_lines, block_comments, comment_text_by_line = strip_comments_and_strings(lines)

    # Only leading comments belong to the header.
    header = []
    for line in lines:
        if not line.strip():
            continue
        if not line.lstrip().startswith("//"):
            break
        header.append(line.lstrip()[2:].strip())
    fields = {}
    for entry in header:
        key, separator, value = entry.partition(":")
        if separator:
            fields[key.strip().lower()] = value.strip()
    missing = [key for key in ("File Name", "Description", "Author", "Create On")
               if not fields.get(key.lower())]
    for label in ("Copyright", "Modification History"):
        if not any(entry.lower().startswith(label.lower()) for entry in header):
            missing.append(label)
    template = filepath.name == "file_header.v" and not any(
        line.strip() for line in code_lines
    )
    if not template and fields.get("file name") not in (None, "", filepath.name):
        missing.append("File Name must match " + filepath.name)
    if missing:
        findings.append(
            Finding(
                path_str,
                1,
                "SHALL",
                "CMT-01",
                "file-header",
                "Missing or invalid header fields: " + ", ".join(missing),
            )
        )

    # 2. Block comment check
    for line_no, _ in block_comments:
        findings.append(
            Finding(
                path_str,
                line_no,
                "SHALL",
                "CMT-02",
                "comment-style",
                "Use '//' comments instead of '/* ... */'.",
            )
        )

    # 3. Line-level raw checks (comment language, tabs, line length, TODO/TBD)
    for idx, raw_line in enumerate(lines, start=1):
        if "\t" in raw_line:
            findings.append(
                Finding(
                    path_str,
                    idx,
                    "SHALL",
                    "FMT-15",
                    "no-tabs",
                    "Tab character found; use spaces (4-space indent) for alignment.",
                )
            )
        comment_text = comment_text_by_line.get(idx, "")
        code_text = code_lines[idx - 1]
        if any(ord(ch) > 127 for ch in comment_text) or any(
            ord(ch) > 127 for ch in code_text
        ):
            findings.append(
                Finding(
                    path_str,
                    idx,
                    "MUST",
                    "CMT-05",
                    "english-only",
                    "Non-ASCII/Chinese or full-width character found; RTL code and comments must use ASCII English text.",
                )
            )
        m_todo = PLACEHOLDER_RE.search(raw_line)
        if m_todo:
            findings.append(
                Finding(
                    path_str,
                    idx,
                    "MUST",
                    "IMP-08",
                    "no-placeholder",
                    f"Placeholder marker '{m_todo.group(1)}' found; deliver complete RTL.",
                )
            )
        if len(raw_line) > max_line_len:
            findings.append(
                Finding(
                    path_str,
                    idx,
                    "RECOMMENDED",
                    "FMT-08",
                    "line-length",
                    f"Line length ({len(raw_line)}) exceeds {max_line_len} characters.",
                )
            )

    # 4. Module checks (single module, lowercase, matches filename, non-empty)
    module_matches: List[Tuple[int, str]] = []
    for idx, cline in enumerate(code_lines, start=1):
        m = re.match(r"^\s*module\s+([A-Za-z_][A-Za-z0-9_]*)\b", cline)
        if m:
            module_matches.append((idx, m.group(1)))

    if not template:
        if len(module_matches) == 0:
            findings.append(
                Finding(
                    path_str,
                    1,
                    "MUST",
                    "NAM-01",
                    "single-module",
                    "No 'module' declaration found in RTL file.",
                )
            )
        elif len(module_matches) > 1:
            for line_no, mod_name in module_matches[1:]:
                findings.append(
                    Finding(
                        path_str,
                        line_no,
                        "MUST",
                        "NAM-01",
                        "single-module",
                        f"Multiple modules in one file (extra module '{mod_name}'); only one module per file is allowed.",
                    )
                )

        if module_matches:
            mod_line, mod_name = module_matches[0]
            stem = filepath.stem
            if mod_name != stem:
                findings.append(
                    Finding(
                        path_str,
                        mod_line,
                        "MUST",
                        "NAM-01",
                        "module-filename-match",
                        f"Module name '{mod_name}' does not match filename '{filepath.name}'.",
                    )
                )
            if mod_name != mod_name.lower() or stem != stem.lower():
                findings.append(
                    Finding(
                        path_str,
                        mod_line,
                        "SHALL",
                        "NAM-02",
                        "lowercase-module",
                        f"Module name ('{mod_name}') and filename ('{filepath.name}') should be lowercase.",
                    )
                )

            full_code = "\n".join(code_lines)
            has_input = bool(re.search(r"\binput\b", full_code))
            has_output = bool(re.search(r"\boutput\b", full_code))
            if not (has_input and has_output):
                findings.append(
                    Finding(
                        path_str,
                        mod_line,
                        "MUST",
                        "FMT-05",
                        "no-empty-module",
                        "Module must have at least one 'input' and one 'output' port.",
                    )
                )

    # 5. Preprocessor & code-line checks
    assertion_depth = 0
    ifdef_stack: List[bool] = []
    case_stack: List[Tuple[int, bool]] = []
    seen_identifiers_lower: Dict[str, Tuple[str, int]] = {}

    def record_identifier(ident: str, line_no: int) -> None:
        low = ident.lower()
        if low in VHDL_RESERVED_WORDS:
            findings.append(
                Finding(
                    path_str,
                    line_no,
                    "MUST",
                    "NAM-09",
                    "vhdl-reserved-word",
                    f"Identifier '{ident}' is a VHDL reserved word.",
                )
            )
        if low in seen_identifiers_lower:
            prev_ident, prev_line = seen_identifiers_lower[low]
            if prev_ident != ident:
                findings.append(
                    Finding(
                        path_str,
                        line_no,
                        "MUST",
                        "NAM-07",
                        "no-case-only-diff",
                        f"Identifier '{ident}' differs only in case from '{prev_ident}' (line {prev_line}).",
                    )
                )
        else:
            seen_identifiers_lower[low] = (ident, line_no)

    # Match the delay position only, including a drive strength or line break.
    delay_re = re.compile(r"\bassign\s*(?:\([^();]*\)\s*)?#")
    code = "\n".join(code_lines)
    for match in delay_re.finditer(code):
        findings.append(Finding(
            path_str, code.count("\n", 0, match.start()) + 1,
            "MUST", "SYN-01", "no-assign-delay",
            "Do not use delays ('#') in continuous 'assign' statements.",
        ))

    # Complex assign heuristic: >= 3 ternary '?:' conditions in one assign statement (ASG-05)
    assign_stmt_re = re.compile(r"\bassign\b([^;]*);")
    for match in assign_stmt_re.finditer(code):
        stmt_body = match.group(1)
        # Count ternary '?' operators (exclude '?' inside sized base literals like 4'b10?1 just in case)
        cleaned_body = re.sub(r"\d*'[sS]?[bBhHoOdD]\s*[0-9a-fA-F_xXzZ?]+", "", stmt_body)
        ternary_count = cleaned_body.count("?")
        if ternary_count >= 3:
            findings.append(
                Finding(
                    path_str,
                    code.count("\n", 0, match.start()) + 1,
                    "MUST",
                    "ASG-05",
                    "complex-assign",
                    f"Continuous 'assign' has {ternary_count} ternary '?:' conditions (>= 3); move complex combinational logic into an 'always @ *' block.",
                )
            )

    for idx, cline in enumerate(code_lines, start=1):
        stripped = cline.strip()
        if not stripped:
            continue

        # Track `ifdef / `endif nesting for assertion guard allowance
        if re.match(r"^`ifdef\b|^`ifndef\b", stripped):
            is_assert_guard = bool(ASSERTION_GUARD_RE.match(stripped))
            ifdef_stack.append(is_assert_guard)
            if is_assert_guard:
                assertion_depth += 1
        elif re.match(r"^`elsif\b", stripped):
            if ifdef_stack:
                was_assert = ifdef_stack[-1]
                is_assert = bool(re.match(r"^`elsif\s+\w*ASSER\w*\b", stripped, re.IGNORECASE))
                ifdef_stack[-1] = is_assert
                if was_assert and not is_assert:
                    assertion_depth -= 1
                elif not was_assert and is_assert:
                    assertion_depth += 1
        elif re.match(r"^`else\b", stripped):
            if ifdef_stack and ifdef_stack[-1]:
                ifdef_stack[-1] = False
                assertion_depth -= 1
        elif re.match(r"^`endif\b", stripped):
            if ifdef_stack:
                was_assert = ifdef_stack.pop()
                if was_assert and assertion_depth > 0:
                    assertion_depth -= 1

        # `timescale check
        if re.search(r"`timescale\b", stripped):
            findings.append(
                Finding(
                    path_str,
                    idx,
                    "SHALL",
                    "FMT-03",
                    "no-timescale",
                    "Do not put '`timescale' in RTL files; configure it in build/sim environment.",
                )
            )

        # `define check
        m_def = re.match(r"^`define\s+([A-Za-z_][A-Za-z0-9_]*)", stripped)
        if m_def:
            macro_name = m_def.group(1)
            if is_env_macro(macro_name):
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "MUST",
                        "FMT-02",
                        "no-local-env-define",
                        f"Do not '`define {macro_name}' inside RTL; pass build/env macros externally.",
                    )
                )
            else:
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "SHALL",
                        "FMT-04",
                        "avoid-custom-macro",
                        f"Avoid custom macro '`define {macro_name}'; prefer 'parameter' or 'localparam'.",
                    )
                )
            if macro_name != macro_name.upper():
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "SHALL",
                        "NAM-08",
                        "uppercase-macro",
                        f"Macro '{macro_name}' should be UPPER_CASE.",
                    )
                )

        # Case equality operators === / !==
        if "===" in cline or "!==" in cline:
            findings.append(
                Finding(
                    path_str,
                    idx,
                    "MUST",
                    "SYN-01",
                    "no-case-equality",
                    "Do not use non-synthesizable '===' or '!==' operators.",
                )
            )

        # Forbidden Verilog keywords
        for kw, sev, rid, msg in FORBIDDEN_KEYWORDS:
            if re.search(rf"\b{kw}\b", cline):
                findings.append(Finding(path_str, idx, sev, rid, f"forbidden-{kw}", msg))

        # SystemVerilog-only constructs in .v files (SYN-02)
        for sv_kw, msg in SV_ONLY_KEYWORDS:
            if re.search(rf"\b{sv_kw}\b", cline):
                findings.append(Finding(path_str, idx, "MUST", "SYN-02", f"sv-{sv_kw}", msg))
        if re.search(r"\b(unique|priority)\s+case[xz]?\b", cline):
            findings.append(
                Finding(
                    path_str,
                    idx,
                    "MUST",
                    "SYN-02",
                    "sv-qualified-case",
                    "SystemVerilog 'unique/priority case' is disallowed in .v RTL; use plain 'case' with 'default:'.",
                )
            )

        # System tasks $xxx (allow $signed, $unsigned, $clog2, and guarded assertions)
        if assertion_depth == 0:
            for m_sys in re.finditer(r"\$[A-Za-z_][A-Za-z0-9_]*", cline):
                sys_name = m_sys.group(0)
                if sys_name not in ALLOWED_SYSTEM_FUNCS:
                    findings.append(
                        Finding(
                            path_str,
                            idx,
                            "MUST",
                            "SYN-01",
                            "no-system-task",
                            f"System task '{sys_name}' is not allowed outside assertion guard macros.",
                        )
                    )

        # Based literals and SystemVerilog unbased fill values.
        if re.search(r"'(?:[xz]\b|s?[bhod]\s*[0-9a-f_?]*[xz])", cline, re.I):
            findings.append(
                Finding(
                    path_str,
                    idx,
                    "MUST",
                    "ASG-09",
                    "no-xz-literal",
                    "Do not assign or use 'x' or 'z' logic values in RTL.",
                )
            )

        # Ascending bit range [0:7] with numeric bounds
        for m_rng in re.finditer(r"\[\s*(\d+)\s*:\s*(\d+)\s*\]", cline):
            msb = int(m_rng.group(1))
            lsb = int(m_rng.group(2))
            if msb < lsb:
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "MUST",
                        "FMT-11",
                        "descending-range",
                        f"Bit range '[{msb}:{lsb}]' must be descending (e.g., '[{lsb}:{msb}]').",
                    )
                )

        # Named begin block uppercase check: begin : BLOCK_NAME
        m_blk = re.search(r"\bbegin\s*:\s*([A-Za-z_][A-Za-z0-9_]*)", cline)
        if m_blk:
            blk_name = m_blk.group(1)
            if blk_name != blk_name.upper():
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "SHALL",
                        "NAM-11",
                        "uppercase-block-name",
                        f"Named block '{blk_name}' after 'begin' should be UPPER_CASE (e.g., GEN_XXXX).",
                    )
                )

        # Parameter / localparam uppercase check
        m_param = re.match(
            r"^\s*(parameter|localparam)\b(?:\s+signed)?(?:\s*\[[^\]]+\])?\s+([A-Za-z_][A-Za-z0-9_]*)\s*=",
            cline,
        )
        if m_param:
            pname = m_param.group(2)
            record_identifier(pname, idx)
            if pname != pname.upper():
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "SHALL",
                        "NAM-08",
                        "uppercase-param",
                        f"Parameter '{pname}' should be UPPER_CASE.",
                    )
                )

        # Port declarations
        m_port = re.match(r"^\s*(input|output|inout)\b(.*)$", cline)
        if m_port:
            direction = m_port.group(1)
            rest = m_port.group(2)
            if direction in ("input", "output") and re.search(r"\bsigned\b", rest):
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "MUST",
                        "IMP-06",
                        "unsigned-ports",
                        f"Module '{direction}' port must be unsigned; convert with $signed/$unsigned internally.",
                    )
                )
            if re.search(r"\[[^\]]+:[^\]]+\]", rest) and re.search(r"\b[a-z0-9_]*clk\b", rest, re.IGNORECASE):
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "MUST",
                        "FMT-12",
                        "no-clock-vector",
                        "Do not declare clocks as a vector; declare each clock signal separately.",
                    )
                )
            cleaned = re.sub(r"\b(wire|reg|logic|signed|unsigned)\b", "", rest)
            cleaned = re.sub(r"\[[^\]]+\]", "", cleaned)
            cleaned = cleaned.split(";")[0].split(")")[0]
            sig_tokens = [t.strip() for t in cleaned.split(",") if t.strip()]
            if len(sig_tokens) > 1:
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "SHALL",
                        "FMT-10",
                        "one-decl-per-line",
                        "Declare only one port/signal per line.",
                    )
                )
            for tok in sig_tokens:
                if "=" in tok:
                    findings.append(
                        Finding(
                            path_str,
                            idx,
                            "MUST",
                            "ASG-01",
                            "no-decl-init",
                            "Do not initialize signals at declaration.",
                        )
                    )
                    tok = tok.split("=")[0].strip()
                if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", tok):
                    record_identifier(tok, idx)
                    if tok != tok.lower():
                        findings.append(
                            Finding(
                                path_str,
                                idx,
                                "SHALL",
                                "NAM-08",
                                "lowercase-signal",
                                f"Signal '{tok}' should be lowercase.",
                            )
                        )
                    if tok[-1].isdigit():
                        findings.append(
                            Finding(
                                path_str,
                                idx,
                                "SHALL",
                                "NAM-06",
                                "no-trailing-digit",
                                f"Signal '{tok}' should not end with a digit.",
                            )
                        )

        # Internal wire / reg declarations
        m_sig = re.match(r"^\s*(wire|reg)\b(.*)$", cline)
        if m_sig:
            rest = m_sig.group(2)
            if "=" in rest:
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "MUST",
                        "ASG-01",
                        "no-decl-init",
                        "Do not initialize or assign signals in their declaration line.",
                    )
                )
            if re.search(r"\[[^\]]+:[^\]]+\]", rest) and re.search(r"\b[a-z0-9_]*clk\b", rest, re.IGNORECASE):
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "MUST",
                        "FMT-12",
                        "no-clock-vector",
                        "Do not declare clocks as a vector; declare each clock signal separately.",
                    )
                )
            cleaned = re.sub(r"\b(signed|unsigned)\b", "", rest)
            cleaned = re.sub(r"\[[^\]]+\]", "", cleaned)
            cleaned = cleaned.split("=")[0].split(";")[0]
            sig_tokens = [t.strip() for t in cleaned.split(",") if t.strip()]
            if len(sig_tokens) > 1:
                findings.append(
                    Finding(
                        path_str,
                        idx,
                        "SHALL",
                        "FMT-10",
                        "one-decl-per-line",
                        "Declare only one signal per line.",
                    )
                )
            for tok in sig_tokens:
                if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", tok):
                    record_identifier(tok, idx)
                    if tok != tok.lower():
                        findings.append(
                            Finding(
                                path_str,
                                idx,
                                "SHALL",
                                "NAM-08",
                                "lowercase-signal",
                                f"Signal '{tok}' should be lowercase.",
                            )
                        )
                    if tok[-1].isdigit():
                        findings.append(
                            Finding(
                                path_str,
                                idx,
                                "SHALL",
                                "NAM-06",
                                "no-trailing-digit",
                                f"Signal '{tok}' should not end with a digit.",
                            )
                        )

        # Counter '==' comparison heuristic
        if re.search(r"\b[a-z0-9_]*cnt[a-z0-9_]*\s*==", cline):
            findings.append(
                Finding(
                    path_str,
                    idx,
                    "SHALL",
                    "EXP-06",
                    "robust-cnt-compare",
                    "Prefer '>=' or '<=' instead of '==' when comparing counter ('cnt') values.",
                )
            )

        # Case / default / endcase matching
        if re.search(r"\b(case|casez|casex)\b", cline):
            case_stack.append((idx, False))
        if re.search(r"\bdefault\s*:", cline):
            if case_stack:
                c_line, _ = case_stack[-1]
                case_stack[-1] = (c_line, True)
        if re.search(r"\bendcase\b", cline):
            if case_stack:
                c_line, has_default = case_stack.pop()
                if not has_default:
                    findings.append(
                        Finding(
                            path_str,
                            c_line,
                            "MUST",
                            "EXP-04",
                            "case-default",
                            "'case' statement is missing a 'default:' branch.",
                        )
                    )

    findings.sort(key=lambda f: (f.line, SEVERITY_ORDER.get(f.severity, 9), f.rule_id, f.slug))
    return findings


def collect_targets(paths: Iterable[str]) -> List[Path]:
    targets: List[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_file():
            targets.append(p)
        elif p.is_dir():
            for root, _, files in os.walk(p):
                for fname in sorted(files):
                    if fname.endswith(".v"):
                        targets.append(Path(root) / fname)
        else:
            raise FileNotFoundError(f"Path not found: {raw}")
    return targets


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Static RTL coding style checker (zero-dependency Python 3)."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        help="Verilog (.v) files or directories to check.",
    )
    parser.add_argument(
        "--coverage",
        action="store_true",
        help="List rule IDs covered automatically vs. manually and exit.",
    )
    parser.add_argument(
        "--max-line-len",
        type=int,
        default=80,
        help="Maximum recommended line length (default: 80).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero on SHALL violations as well as MUST violations.",
    )
    parser.add_argument(
        "--no-recommended",
        action="store_true",
        help="Hide RECOMMENDED findings.",
    )
    args = parser.parse_args()

    if args.coverage:
        print_coverage()
        return 0

    if not args.paths:
        parser.error("provide at least one file/directory path, or use --coverage.")

    try:
        targets = collect_targets(args.paths)
    except FileNotFoundError as exc:
        parser.error(str(exc))
    if not targets:
        print("No Verilog (.v) files found to check.")
        return 2

    total_counts = {"MUST": 0, "SHALL": 0, "RECOMMENDED": 0}
    for target in targets:
        findings = check_file(target, max_line_len=args.max_line_len)
        for f in findings:
            total_counts[f.severity] = total_counts.get(f.severity, 0) + 1
            if args.no_recommended and f.severity == "RECOMMENDED":
                continue
            print(f"{f.path}:{f.line}: [{f.severity}] [{f.rule_id}] ({f.slug}) {f.message}")

    print(
        f"\nChecked {len(targets)} file(s): "
        f"{total_counts['MUST']} MUST, "
        f"{total_counts['SHALL']} SHALL, "
        f"{total_counts['RECOMMENDED']} RECOMMENDED."
    )

    if total_counts["MUST"] > 0:
        return 1
    if args.strict and total_counts["SHALL"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
