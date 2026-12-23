# Common RTL Anti-Patterns

Use these examples for the mistakes most likely to appear in AI-generated Verilog. The complete rule catalog remains in `coding-rules.md`.

## 1. Ambiguous priority (`CLK-12`)

```verilog
// BAD: overlapping conditions hide priority
if (cond_a == 1'b1) begin
    sig_out <= val_a;
end
if (cond_b == 1'b1) begin
    sig_out <= val_b;
end

// GOOD: one clear priority chain with explicit nesting
if (cond_a == 1'b1) begin
    sig_out <= val_a;
end
else begin
    if (cond_b == 1'b1) begin
        sig_out <= val_b;
    end
    else begin
        sig_out <= default_value;
    end
end
```

Prefer not to use `else if` in procedural RTL. Put the next condition inside the
preceding `else` branch so each priority level is explicit. A `generate` block
is different: its parameter conditions are resolved during elaboration.
Independent `generate-if` branches are acceptable only when they are mutually
exclusive, complete, and cannot drive the same signal from more than one active
branch.

## 2. Incomplete combinational assignment (`ASG-04`, `CLK-05`)

```verilog
// BAD: missing path can infer a latch
always @ * begin
    if (start_en == 1'b1) begin
        next_st = ST_RUN;
    end
end

// GOOD: default in the final else
always @ * begin
    if (start_en == 1'b1) begin
        next_st = ST_RUN;
    end
    else begin
        next_st = ST_IDLE;
    end
end
```

A leading default assignment is also legal. The requirement is complete assignment on every path.

## 3. SystemVerilog mixed into `.v` RTL (`SYN-02`)

```verilog
// BAD
logic [7:0] dat_q;
always_ff @(posedge sys_clk) ...

// GOOD
reg [7:0] dat_q;
always @ (posedge sys_clk) ...
```

Use Verilog-2001/2005 unless the user explicitly selects SystemVerilog.

## 4. Declaration initialization and placeholders (`ASG-01`, `IMP-08`)

```verilog
// BAD
reg [3:0] state_cur = 4'd0;
// TODO: implement this path

// GOOD
reg [3:0] state_cur;
always @ (posedge sys_clk or negedge sys_rst_n) begin
    if (sys_rst_n == 1'b0) begin
        state_cur <= 4'd0;
    end
end
```

Generated RTL must be complete and must not contain TODO/FIXME/TBD or stub logic.

## 5. Naming and signed ports (`NAM-06`, `NAM-08`, `IMP-06`, `IMP-07`)

```verilog
// BAD
parameter data_width = 8;
input wire signed [7:0] op_a;
input wire [7:0] data0;

// GOOD
parameter DATA_WIDTH = 8;
input wire [7:0] op_a;
wire signed [7:0] signed_op_a;
assign signed_op_a = $signed(op_a);
```

Parameters are uppercase, signals are lowercase, and signal names do not end with digits. Keep module ports unsigned and convert signed arithmetic explicitly.

## 6. Multi-variable blocks and parameter branches (`ASG-07`, `ASG-08`, `SYN-05`)

Signals with the same conditions and logic may share one `always`; different logic should be split. If a block assigns multiple targets, every branch must assign all of them. Parameter choices belong in `generate`, separate from runtime conditions.

```verilog
generate
    if (PIPE_EN == 1'b1) begin : GEN_PIPE_ON
        // parameter-specific implementation
    end
    else begin : GEN_PIPE_OFF
        // alternate implementation
    end
endgenerate
```
