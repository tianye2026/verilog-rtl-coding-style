import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1] / "rtl-coding-style"
sys.path.insert(0, str(ROOT / "scripts"))
import check_rtl_style as checker


HEADER = (ROOT / "examples/file_header.v").read_text(encoding="ascii").replace(
    "<ip_prefix>_<module_name>.v", "probe.v"
)


def findings(statement, header=HEADER):
    source = (header + "\nmodule probe (\n    input wire a,\n"
              "    output wire y\n);\n" + statement + "\nendmodule\n")
    with patch.object(Path, "read_text", return_value=source):
        return [(f.rule_id, f.severity) for f in checker.check_file(Path("probe.v"))]


class StyleTests(unittest.TestCase):
    def test_examples(self):
        for name in ("file_header.v", "ip_fsm_ctrl.v", "ip_data_proc.v"):
            self.assertEqual(checker.check_file(ROOT / "examples" / name), [])

    def test_unknowns(self):
        for literal in ("'x", "'Z", "'bx", "8'h0X", "4'sb10z1", "1'b z"):
            with self.subTest(literal=literal):
                self.assertEqual(findings(f"assign y = {literal};"), [("ASG-09", "MUST")])

    def test_delays(self):
        for delay in ("#5", "#(5)", "#DELAY", "#`DELAY", "\n    #(T_RISE, T_FALL)"):
            with self.subTest(delay=delay):
                self.assertEqual(findings(f"assign {delay} y = a;"), [("SYN-01", "MUST")])

    def test_ignored_text(self):
        self.assertEqual(findings('assign y = "assign #5 1\'bx"; // assign #(5) y = \'z;'), [])
        self.assertEqual(findings("assign y = 1'b0;"), [])

    def test_header(self):
        for header in ("// hello", HEADER.replace("probe.v", "wrong.v"),
                       HEADER.replace("Author", "Unknown")):
            self.assertEqual(findings("assign y = a;", header), [("CMT-01", "SHALL")])

    def test_guard_else(self):
        self.assertEqual(findings("`ifdef EDA_ASSERTION_ON\nalways @* $display(a);\n"
                                  "`else\nalways @* $display(a);\n`endif"),
                         [("SYN-01", "MUST")])

    def test_trailing_digit(self):
        self.assertEqual(findings("wire data0;\nassign y = a;"), [("NAM-06", "SHALL")])

    def test_chinese_comment_is_forbidden_but_string_is_not(self):
        self.assertEqual(
            findings("assign y = a; // 中文注释"),
            [("CMT-05", "MUST")],
        )
        self.assertEqual(findings('assign y = 1\'b0; // text'), [])
        self.assertEqual(findings('assign y = "http://中文";'), [])
        self.assertEqual(
            findings('assign y = a; /* 中文注释 */'),
            [("CMT-05", "MUST"), ("CMT-02", "SHALL")],
        )
        self.assertEqual(
            findings("always @ * begin\n    case (a)\n        1'b0：y = 1'b0;\n"
                     "        default: y = 1'b1;\n    endcase\nend"),
            [("CMT-05", "MUST")],
        )

    def test_elsif_assertion_guard_is_allowed(self):
        self.assertEqual(
            findings("`ifdef FPGA_VER\n"
                     "`elsif EDA_ASSERTION_ON\n"
                     "always @* $display(a);\n"
                     "`endif"),
            [],
        )

    def test_else_if_is_legal_but_not_preferred(self):
        self.assertEqual(
            findings("always @ * begin\n"
                     "    if (a == 1'b1) begin\n"
                     "        y = a;\n"
                     "    end\n"
                     "    else if (b == 1'b1) begin\n"
                     "        y = b;\n"
                     "    end\n"
                     "    else begin\n"
                     "        y = 1'b0;\n"
                     "    end\n"
                     "end"),
            [],
        )

    def test_nested_priority_chain_is_the_team_style(self):
        self.assertEqual(
            findings("always @ * begin\n"
                     "    if (a == 1'b1) begin\n"
                     "        y = a;\n"
                     "    end\n"
                     "    else begin\n"
                     "        if (b == 1'b1) begin\n"
                     "            y = b;\n"
                     "        end\n"
                     "        else begin\n"
                     "            y = 1'b0;\n"
                     "        end\n"
                     "    end\n"
                     "end"),
            [],
        )

    def test_complex_assign_ternary(self):
        self.assertEqual(
            findings("wire b;\nwire c;\nwire d;\nwire e;\nassign y = a ? b : (c ? d : e);"),
            [],
        )
        self.assertEqual(
            findings(
                "wire b;\nwire c;\nwire d;\nwire e;\nwire f;\nwire g;\n"
                "assign y = a ? b :\n"
                "           c ? d :\n"
                "           e ? f : g;"
            ),
            [("ASG-05", "MUST")],
        )

    def test_missing_path_with_valid_input(self):
        result = subprocess.run([sys.executable, "-B", checker.__file__, "--strict",
                                 str(ROOT / "examples"), str(ROOT / "missing_input.v")],
                                capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"Path not found", result.stderr)
