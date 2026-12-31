module systolic_array #(parameter N = 8)
(
    input clk,
    input reset,
    input load,
    input compute,
    input swap,
    input signed [8 * N-1:0] a_in,
    input signed [8 * N-1:0] b_in,
    input signed [32 * N-1:0] sum_in,
    output signed [32 * N-1:0] sum_out
);
    wire signed [7:0] a_w [N-1:0][N:0];
    wire signed [7:0] b_w [N:0][N-1:0];
    wire signed [31:0] sum_w [N:0][N-1:0];

    genvar i;
    generate
        for (i = 0; i < N; i = i + 1) begin : input_assign
            assign a_w[i][0] = a_in[8 * i +: 8];
            assign b_w[0][i] = b_in[8 * i +: 8];
            assign sum_w[0][i] = sum_in[32 * i +: 32];
            assign sum_out[32 * i +: 32] = sum_w[N][i];
        end
    endgenerate

    genvar x, y;
    generate
        for (x = 0; x < N; x = x + 1) begin : pe_row
            for (y = 0; y < N; y = y + 1) begin : pe_col
                pe PE (
                    .a_in    (a_w[x][y]),
                    .b_in    (b_w[x][y]),
                    .sum_in  (sum_w[x][y]),
                    .clk     (clk),
                    .load (load),
                    .compute (compute),
                    .swap (swap),
                    .reset   (reset),
                    .a_out   (a_w[x][y+1]),
                    .b_out   (b_w[x+1][y]),
                    .sum_out (sum_w[x+1][y])
                );
            end
        end
    endgenerate

endmodule
