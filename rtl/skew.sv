module skew #(parameter N = 8)
(
    input clk,
    input reset,
    input [8 * N - 1: 0] a,
    output [8 * N - 1: 0] skewed_a
);
    
    genvar k;
    assign skewed_a[7:0] = a[7:0];
    generate
    for (k = 1; k < N; k = k + 1) begin : path
        shift_reg #(.WIDTH(8), .DEPTH(k)) shift (.clk(clk), .reset(reset), .in(a[8 * k +: 8]), .out(skewed_a[8 * k +: 8]));
    end
    endgenerate

endmodule

module shift_reg #(parameter WIDTH = 4, parameter DEPTH = 4)
(
    input clk,
    input reset,
    input [WIDTH-1:0] in,
    output [WIDTH-1:0] out
);
    reg [WIDTH-1:0] s [0:DEPTH-1];
    integer i;

    always @(posedge clk) begin
        if (reset) begin
            for (i = 0; i < DEPTH; i = i + 1)
                s[i] <= 0;
        end else begin
            s[0] <= in;
            for (i = 1; i < DEPTH; i = i + 1)
                s[i] <= s[i-1];
        end
    end

    assign out = s[DEPTH-1];
endmodule
