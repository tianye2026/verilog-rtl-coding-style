# Standard Abbreviations & Configurable Macros

## 1. Standard Signal Suffixes

| Suffix | Meaning | Example |
| :--- | :--- | :--- |
| `_clk` | Clock signal | `sys_clk`, `apb_clk` |
| `_rst_n` | Active-low reset | `sys_rst_n` |
| `_n` | Active-low signal | `cs_n`, `wr_n` |
| `_en` | Enable control | `cnt_en`, `clk_en` |
| `_z` | Tri-state signal (top-level I/O only) | `pad_dat_z` |
| `_1d`, `_2d`, ... | Delayed by N clock cycles | `vld_1d`, `req_2d` |
| `_1e` | Early (1 cycle ahead) signal | `rdy_1e` |

---

## 2. Standard Signal Abbreviations

Use these standard abbreviations consistently in lowercase signal names:

| Full Term | Abbreviation | Full Term | Abbreviation |
| :--- | :--- | :--- | :--- |
| Clock | `clk` | Reset | `rst` |
| Over / Overflow | `ovr` | Error | `err` |
| State | `st` | Chip Select | `cs` |
| Enable | `en` | Select | `sel` |
| Control | `ctl` | Write | `wr` |
| Read | `rd` | Read / Write | `rw` |
| Request | `req` | Acknowledge | `ack` |
| Valid | `vld` | Ready | `rdy` |
| Delay (1, 2, 3...) | `1d`, `2d`, `3d` | Number | `num` |
| Pull Up | `pu` | Pull Down | `pd` |
| Transmit | `tx` | Receive | `rx` |
| Transmit Data | `txd` | Receive Data | `rxd` |
| Command | `cmd` | Data | `dat` |
| Pointer | `ptr` | Head | `hd` |
| Master | `mst` | Slave | `slv` |
| Count | `cnt` | Halt | `hlt` |
| Clear | `clr` | | |

---

## 3. Configurable Compile-Time Guard Macros

Do **NOT** `` `define `` any of these macros inside RTL `.v` source files. They
MUST be injected externally by the compile, simulation, FPGA, or synthesis
environment.

Replace `<...>` placeholders with your project's actual macro names when
applying this skill to a specific repository:

| Purpose | Generic Placeholder / Pattern | Usage Scope |
| :--- | :--- | :--- |
| SoC FPGA vs. ASIC diff (cell/memory replacement) | `` `ifdef <FPGA_SOC_MACRO> `` ... `` `else `` ... `` `endif `` | Cell & memory wrappers targeting SoC FPGA |
| Subsystem/Baseband FPGA vs. ASIC diff | `` `ifdef <FPGA_SUBSYS_MACRO> `` ... `` `else `` ... `` `endif `` | Cell & memory wrappers targeting secondary FPGA |
| Behavioral register-array RAM/ROM vs. real macro | `` `ifdef EDA_RAM_SIM `` ... `` `else `` ... `` `endif `` | Memory behavioral simulation replacement |
| Behavioral RTL vs. real stdcell | `` `ifdef EDA_CELL_SIM `` ... `` `else `` ... `` `endif `` | Standard-cell behavioral simulation replacement |
| Process library track A (e.g., 7-track) | `` `ifdef <PROCESS_TRACK_A> `` ... `` `endif `` | Process-specific cell/memory instantiation |
| Process library track B (e.g., 9-track) | `` `ifdef <PROCESS_TRACK_B> `` ... `` `endif `` | Process-specific cell/memory instantiation |
| DFT logic/cell bypass | `` `ifdef FPGA_VER `` ... `` `else `` ... `` `endif `` | **MUST** exist only in DFT-delivered RTL |
| Assertion guard | `` `ifdef <EDA_ASSERTION_ON> `` ... `` `endif `` | Wrap all inline assertions so non-EDA tools ignore them |

### Forbidden Local `` `define `` List
Never put `` `define `` inside RTL source files for any of the following
environment macros (or their project-specific equivalents):
- `<FPGA_SOC_MACRO>`, `<FPGA_SUBSYS_MACRO>`
- `EDA_RAM_SIM`, `EDA_CELL_SIM`
- `<PROCESS_TRACK_A>`, `<PROCESS_TRACK_B>`
- `FPGA_VER`
- `EDA_SIM_USE_DELAY`, `EDA_SIM_SIG_CDC_CHECK`
- `<EDA_ASSERTION_ON>` (Note: some legacy environments spell this
  `EDA_ASSERSION_ON` — match your project's build scripts verbatim.)

---

## 4. Project Placeholders Reference

When adopting this skill in a new project, replace these placeholders in
headers, filelists, and wrapper instantiations:

| Placeholder | Description | Example |
| :--- | :--- | :--- |
| `<COMPANY_NAME>` | Organization name in copyright header | `ACME SEMICONDUCTOR` |
| `<PROJECT_NAME>` | Chip / project identifier | `SOC_V1` |
| `<PROJECT_ROOT>` | Env variable used in filelists | `PROJ_ROOT` |
| `<AUTHOR>` | Designer handle or name | `JDOE` |
| `<EMAIL>` | Designer email | `jdoe@example.com` |
| `<WEBSITE>` | Organization URL | `https://example.com/` |
| `<ip_prefix>` | Unique lowercase IP module prefix | `dma`, `uart`, `isp` |
| `<MEM_WRAPPER_*>` | Project standardized SRAM wrapper module names | `mem_sp_wrap`, `mem_tp_wrap` |
