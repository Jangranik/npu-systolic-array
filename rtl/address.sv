module address #(parameter N = 8)
(
    input clear_a,
    input clear_b,
    input [$clog2(3 * N-2) - 1: 0] count,
    output reg [$clog2(N) - 1 : 0] addr_a,
    output reg [$clog2(N) - 1 : 0] addr_b,
    output reg real_row
);
    always @* begin
        if (clear_a) begin
            addr_a = count + 1;
            addr_b = 0;
            real_row = (count < N);
        end
        else if (clear_b) begin
            addr_b = N - 2 - count;
            addr_a = 0;
            real_row = 0;
        end
        else begin
            addr_b = N - 1;
            addr_a = 0;
            real_row = 0;
        end
    end
endmodule



