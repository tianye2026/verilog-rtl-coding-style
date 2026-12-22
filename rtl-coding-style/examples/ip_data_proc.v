// +FHDR========================================================================
//                      COPYRIGHT (C) 2026 <COMPANY_NAME>.
//                              ALL RIGHTS RESERVED
//      The entire notice above must be displayed on all authorized copies.
// -----------------------------------------------------------------------------
// Project and Information
// -----------------------------------------------------------------------------
// Project Name  : <PROJECT_NAME>
// Author        : <AUTHOR>
// Email         : <EMAIL>
// Website       : <WEBSITE>
// Create On     : 2026/01/01 09:00
// Last Modified : 2026/01/01 09:00
// File Name     : ip_data_proc.v
// Referenced Submodules : ip_fsm_ctrl
// Description   : Example data path demonstrating unsigned ports, explicit
//                 signed conversion, generate-based parameter branching,
//                 multi-variable always discipline, and named instantiation.
// -----------------------------------------------------------------------------
// Modification History:
// Date            By            Version         Change Description
// -----------------------------------------------------------------------------
// 2026/01/01      <AUTHOR>      1.0             Original
//
// -FHDR========================================================================

// Upstream reset controller must release sys_rst_n synchronously to sys_clk.
// Each dat_vld sample produces a result, independent of the busy monitor.
// PIPE_EN adds one register stage to both data and valid.
module ip_data_proc #(
    parameter DATA_W  = 8,
    parameter PIPE_EN = 1'b1
)(
    input  wire               sys_clk,
    input  wire               sys_rst_n,
    input  wire               start_en,
    input  wire               abort_en,
    input  wire               dat_vld,
    input  wire [DATA_W-1:0]  op_a,
    input  wire [DATA_W-1:0]  op_b,
    output wire               busy_st,
    output wire               res_vld,
    output wire [DATA_W:0]    res_dat
);

localparam [3:0] RUN_CYCLES = 4'd4;
localparam       SUM_W      = DATA_W + 1;

wire signed [DATA_W-1:0] signed_op_a;
wire signed [DATA_W-1:0] signed_op_b;
reg  signed [SUM_W-1:0]  signed_sum_comb;
wire        [SUM_W-1:0]  sum_unsigned;

// Explicit unsigned-to-signed conversion at arithmetic boundary
assign signed_op_a = $signed(op_a);
assign signed_op_b = $signed(op_b);

always @ * begin
    if (dat_vld == 1'b1) begin
        signed_sum_comb = $signed({signed_op_a[DATA_W-1], signed_op_a})
                        + $signed({signed_op_b[DATA_W-1], signed_op_b});
    end
    else begin
        signed_sum_comb = $signed({SUM_W{1'b0}});
    end
end

// Explicit signed-to-unsigned conversion before interconnect/output
assign sum_unsigned = $unsigned(signed_sum_comb);

// Parameter branching MUST use generate with UPPERCASE block labels
generate
    if (PIPE_EN == 1'b1) begin : GEN_PIPE_REG
        reg [SUM_W-1:0] sum_1d;
        reg             vld_1d;

        // Multi-variable always: every branch assigns both sum_1d and vld_1d
        always @ (posedge sys_clk or negedge sys_rst_n) begin
            if (sys_rst_n == 1'b0) begin
                sum_1d <= {SUM_W{1'b0}};
                vld_1d <= 1'b0;
            end
            else begin
                if (dat_vld == 1'b1) begin
                    sum_1d <= sum_unsigned;
                    vld_1d <= 1'b1;
                end
                else begin
                    sum_1d <= sum_1d;
                    vld_1d <= 1'b0;
                end
            end
        end

        assign res_dat = sum_1d;
        assign res_vld = vld_1d;
    end
    else begin : GEN_PIPE_BYPASS
        assign res_dat = sum_unsigned;
        assign res_vld = dat_vld;
    end
endgenerate

// Explicit named port connections with 0-based instance naming
ip_fsm_ctrl #(
    .CNT_W   (4),
    .CNT_MAX (RUN_CYCLES)
) u_fsm_ctrl_0 (
    .sys_clk   (sys_clk),
    .sys_rst_n (sys_rst_n),
    .start_en  (start_en),
    .abort_en  (abort_en),
    .ack_vld   (dat_vld),
    .busy_st   (busy_st),
    .done_vld  () // Completion is independent of sample validity.
);

endmodule
