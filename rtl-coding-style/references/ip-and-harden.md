# IP Design & Harden Delivery Guidelines

Use this reference when designing IP-level architecture, register maps,
memory wrappers, filelists, or harden (physical/synthesis partition)
boundaries.

---

## 1. IP Design Rules (`IP`)

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `IP-01` | SHALL | Inside an IP or submodule, decode only the local **offset address** of the memory map, not the global base address. |
| `IP-02` | RECOMMENDED | Allocate memory-map register spaces at **4 KB** granularity per IP or IP submodule. |
| `IP-03` | RECOMMENDED | Define a project root environment variable in the shell setup (e.g., `.cshrc` / `.bashrc`): `setenv <PROJECT_ROOT> /path/to/project_root` (or `export <PROJECT_ROOT>=...`). |
| `IP-04` | MUST | All paths in filelists MUST be anchored to `$<PROJECT_ROOT>/.../...` (no hardcoded user paths or fragile relative paths). |
| `IP-05` | MUST | Identical submodules instantiated by multiple IPs MUST be managed as shared common modules with a dedicated owner and an independently delivered filelist. |
| `IP-06` | MUST | Instantiate SRAM exclusively through the project's standardized memory wrappers (e.g., `<MEM_WRAPPER_SP>`, `<MEM_WRAPPER_TP>`, `<MEM_WRAPPER_DP>` — configure names per project). |
| `IP-07` | RECOMMENDED | When instantiating SRAM, parameterize the design to support configurable read-data return latency of **1 to 3 clock cycles**. |
| `IP-08` | MUST | When instantiating a TP SRAM, the RTL design MUST guarantee that read and write operations never access the **same address in the same clock cycle**. |

---

## 2. Harden Delivery Requirements (`HRD`)

When a module or subsystem is delivered as a standalone **harden** partition
(for independent synthesis / P&R):

| ID | Severity | Requirement |
| :--- | :--- | :--- |
| `HRD-01` | MUST | All signals crossing the harden boundary MUST be registered at both inputs and outputs (exception: asynchronous signals that do not require timing closure). |
| `HRD-02` | MUST | Do NOT feed two input clocks that have a synchronous relationship into the same harden partition. |
| `HRD-03` | MUST | Implement clock and reset distribution/control at the harden granularity. |
| `HRD-04` | RECOMMENDED | Ideally consider standalone hardening around ~2M gates per partition. |
| `HRD-05` | SHALL | Keep the number of input/output ports on a harden module as small as practical. |
| `HRD-06` | MUST | The top-level module of any standalone synthesis / harden block MUST NOT accept `parameter` overrides on its interface (no module parameter port list). |

---

## 3. Pre-Delivery Architecture Checklist

Before signing off an IP or harden block:
1. Verify all submodules share the IP's unique prefix (`NAM-03`) and common
   modules live in their own shared filelist (`IP-05`).
2. Verify all filelist entries start with `$<PROJECT_ROOT>/` (`IP-04`).
3. Verify register address decoding uses offset bits only (`IP-01`).
4. Verify SRAM instances use project wrappers (`IP-06`), support 1-3 cycle
   read latency where applicable (`IP-07`), and prevent TP SRAM same-cycle
   read/write address collisions (`IP-08`).
5. For harden tops: confirm zero top-level parameters (`HRD-06`), registered
   synchronous boundary ports (`HRD-01`), no synchronous dual input clocks
   (`HRD-02`), and harden-scoped clock/reset logic (`HRD-03`).
