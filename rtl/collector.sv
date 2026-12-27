module collector #(parameter N = 8)
(
    input clk,
    input reset,
    input [32 * N - 1:0] sum_out,
    input clear_a,
    input [$clog2(3 * N-2) - 1 : 0] count,
    output reg [32 * N * N - 1 : 0] C,
    output reg done
);
    reg state_sw;
    integer i,j;
    always @(posedge clk) begin
        state_sw <= clear_a;
        if (reset) begin
            C <= 0;
            done <= 0;
            state_sw <= 0;
        end
        else if (clear_a) begin
            for (i = 0; i < N; i = i + 1) begin
                done <= 0;
                for (j = 0; j < N; j = j + 1) begin
                    if(i + j + N == count) begin
                        C[32*(N*i + j) +: 32] <= sum_out[32*j +: 32];
                    end
                end
            end
        end
        else if (state_sw & ~clear_a) begin
            done <= 1;
            C[32*(N*N - 1) +: 32] <= sum_out[32*(N - 1) +: 32];
        end
    end
endmodule
            
