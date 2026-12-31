module address #(parameter N = 8)
(
    input compute,
    input load,
    input [$clog2(3 * N-2) - 1: 0] compute_count,
    input [$clog2(N) - 1: 0] load_count,
    output reg [$clog2(N) - 1 : 0] addr_a,
    output reg [$clog2(N) - 1 : 0] addr_b,
    output reg real_row
);
    always @* begin
        if (load)
            addr_b = N - 2 - load_count;
        else
            addr_b = N - 1;

        if (compute) begin
            addr_a = (compute_count == 3 * N - 3) ? 0 : compute_count + 1;
            real_row = (compute_count < N);
        end 
        else begin
            addr_a = 0;
            real_row = 0;
        end
    end
endmodule



