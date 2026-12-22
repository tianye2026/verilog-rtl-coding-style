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
// File Name     : ip_fsm_ctrl.v
// Description   : Three-section FSM controller example compliant with the
//                 RTL coding style guide with clear priority branches and
//                 robust counter checks.
// -----------------------------------------------------------------------------
// Modification History:
// Date            By            Version         Change Description
// -----------------------------------------------------------------------------
// 2026/01/01      <AUTHOR>      1.0             Original
//
// -FHDR========================================================================

module ip_fsm_ctrl #(
    parameter CNT_W   = 4,
    parameter CNT_MAX = 4'd8
)(
    input  wire       sys_clk,
    input  wire       sys_rst_n,
    input  wire       start_en,
    input  wire       abort_en,
    input  wire       ack_vld,
    output reg        busy_st,
    output reg        done_vld
);

localparam [1:0] ST_IDLE = 2'b00;
localparam [1:0] ST_RUN  = 2'b01;
localparam [1:0] ST_WAIT = 2'b10;
localparam [1:0] ST_DONE = 2'b11;

reg  [1:0]       cur_st;
reg  [1:0]       nxt_st;
reg  [CNT_W-1:0] run_cnt;

// -----------------------------------------------------------------------------
// Upstream reset controller must release sys_rst_n synchronously to sys_clk.
// FSM section 1: State register with asynchronous reset assertion
// -----------------------------------------------------------------------------
always @ (posedge sys_clk or negedge sys_rst_n) begin
    if (sys_rst_n == 1'b0) begin
        cur_st <= ST_IDLE;
    end
    else begin
        cur_st <= nxt_st;
    end
end

// -----------------------------------------------------------------------------
// FSM section 2: Combinational next-state logic (explicit default branches)
// -----------------------------------------------------------------------------
always @ * begin
    case (cur_st)
        ST_IDLE: begin
            if (start_en == 1'b1) begin
                nxt_st = ST_RUN;
            end
            else begin
                nxt_st = ST_IDLE;
            end
        end
        ST_RUN: begin
            if (abort_en == 1'b1) begin
                nxt_st = ST_IDLE;
            end
            else begin
                if (run_cnt >= (CNT_MAX - {{(CNT_W-1){1'b0}}, 1'b1})) begin
                    nxt_st = ST_WAIT;
                end
                else begin
                    nxt_st = ST_RUN;
                end
            end
        end
        ST_WAIT: begin
            if (abort_en == 1'b1) begin
                nxt_st = ST_IDLE;
            end
            else begin
                if (ack_vld == 1'b1) begin
                    nxt_st = ST_DONE;
                end
                else begin
                    nxt_st = ST_WAIT;
                end
            end
        end
        ST_DONE: begin
            nxt_st = ST_IDLE;
        end
        default: begin
            nxt_st = ST_IDLE;
        end
    endcase
end

// -----------------------------------------------------------------------------
// FSM section 3: Independent counter and output registers
// done_vld pulses for one cycle after leaving ST_DONE.
// -----------------------------------------------------------------------------
always @ (posedge sys_clk or negedge sys_rst_n) begin
    if (sys_rst_n == 1'b0) begin
        run_cnt <= {CNT_W{1'b0}};
    end
    else begin
        if (cur_st == ST_RUN) begin
            if (run_cnt >= (CNT_MAX - {{(CNT_W-1){1'b0}}, 1'b1})) begin
                run_cnt <= {CNT_W{1'b0}};
            end
            else begin
                run_cnt <= run_cnt + {{(CNT_W-1){1'b0}}, 1'b1};
            end
        end
        else begin
            run_cnt <= {CNT_W{1'b0}};
        end
    end
end

always @ (posedge sys_clk or negedge sys_rst_n) begin
    if (sys_rst_n == 1'b0) begin
        busy_st <= 1'b0;
    end
    else begin
        if ((nxt_st == ST_RUN) || (nxt_st == ST_WAIT)) begin
            busy_st <= 1'b1;
        end
        else begin
            busy_st <= 1'b0;
        end
    end
end

always @ (posedge sys_clk or negedge sys_rst_n) begin
    if (sys_rst_n == 1'b0) begin
        done_vld <= 1'b0;
    end
    else begin
        if (cur_st == ST_DONE) begin
            done_vld <= 1'b1;
        end
        else begin
            done_vld <= 1'b0;
        end
    end
end

endmodule
