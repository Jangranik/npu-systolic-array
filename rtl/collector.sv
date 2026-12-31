module collector #(parameter N = 8)
(
    input clk,
    input reset,
    input [32 * N - 1:0] sum_out,
    input compute,
    input [$clog2(3 * N-2) - 1 : 0] compute_count,
    output reg [32 * N * N - 1 : 0] C,
    output reg done
);
    reg last_tick;
    integer i,j;
    always @(posedge clk) begin
        last_tick <= (compute_count == 3 * N - 3);
        if (reset) begin
            C <= 0;
            done <= 0;
            last_tick <= 0;
        end
        else if (last_tick) begin
            done <= 1;
            C[32*(N*N - 1) +: 32] <= sum_out[32*(N - 1) +: 32];
        end
        else if (compute) begin
            for (i = 0; i < N; i = i + 1) begin
                done <= 0;
                for (j = 0; j < N; j = j + 1) begin
                    if(i + j + N == compute_count) begin
                        C[32*(N*i + j) +: 32] <= sum_out[32*j +: 32];
                    end
                end
            end
        end    
    end
endmodule
            
