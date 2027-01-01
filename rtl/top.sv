module top #(parameter N = 8)
(
    input clk,
    input reset,
    input new_A,
    input new_B,
    input we_a,
    input we_b,
    input [$clog2(N) - 1 : 0] waddr_a,
    input [$clog2(N) - 1 : 0] waddr_b,
    input signed [8 * N - 1 : 0] wdata_a,
    input signed [8 * N - 1 : 0] wdata_b,
    output clear_a,
    output clear_b,
    output done,
    output signed [32 * N * N - 1 : 0] C
);

    wire [$clog2(3 * N-2) - 1: 0] compute_count;
    wire [$clog2(N) - 1: 0] load_count;
    wire load, compute, swap;
    wire real_row;

    wire [$clog2(N) - 1 : 0] raddr_a;
    wire [$clog2(N) - 1 : 0] raddr_b;

    wire signed [8 * N-1:0] a_read;
    wire signed [8 * N-1:0] a_in;
    wire signed [8 * N-1:0] b_in;
    wire signed [32 * N-1:0] sum_in;
    wire signed [32 * N-1:0] sum_out;

    wire signed [8 * N-1:0] a_in_skewed;

    assign sum_in = 0;

    controller #(.N(N)) main_controller(.clk(clk), .reset(reset), .new_A(new_A), .new_B(new_B), .load(load), .compute(compute), .swap(swap), .clear_a(clear_a), .clear_b(clear_b), .compute_count(compute_count), .load_count(load_count));

    address #(.N(N)) main_address(.compute(compute), .load(load), .compute_count(compute_count), .load_count(load_count), .addr_a(raddr_a), .addr_b(raddr_b), .real_row(real_row));
    memory #(.WIDTH(8*N), .DEPTH(N)) a_memory(.clk(clk), .waddr(waddr_a), .wdata(wdata_a), .we(we_a), .raddr(raddr_a), .rdata(a_read));
    memory #(.WIDTH(8*N), .DEPTH(N)) b_memory(.clk(clk), .waddr(waddr_b), .wdata(wdata_b), .we(we_b), .raddr(raddr_b), .rdata(b_in));
    assign a_in = (real_row) ? a_read : 0;
    skew #(.N(N)) skew_a(.clk(clk), .reset(reset), .a(a_in), .skewed_a(a_in_skewed));

    reg swap_d, compute_d;
    reg [$clog2(3 * N-2) - 1: 0] compute_count_d;
    always @(posedge clk) begin
        if (reset) begin
            swap_d <= 0;
            compute_d <= 0;
            compute_count_d <= 0;
        end 
        else begin
            swap_d <= swap;
            compute_d <= compute;
            compute_count_d <= compute_count;
        end
    end

    systolic_array #(.N(N)) array(.clk(clk), .reset(reset), .load(load), .compute(compute_d), .swap(swap_d), .a_in(a_in_skewed), .b_in(b_in), .sum_in(sum_in), .sum_out(sum_out));

    collector #(.N(N)) collect(.clk(clk), .reset(reset), .sum_out(sum_out), .compute(compute_d), .compute_count(compute_count_d), .C(C), .done(done));



endmodule