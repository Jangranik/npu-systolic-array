module controller #(parameter N = 8)
(
    input clk,
    input reset,
    input new_A,
    input new_B, 
    output mode_cl,
    output clear_a,
    output clear_b,
    output reg [$clog2(3 * N-2) - 1: 0] count
);
    localparam WAIT = 0, LOAD = 1, COMPUTE = 2;
    reg [1:0] state, next_state;

    always @(*) begin
        case (state)
            WAIT: next_state = (~new_A & ~new_B) ? WAIT : (new_A & ~new_B) ? COMPUTE : LOAD;
            LOAD: next_state = (count < (N - 1)) ? LOAD : ((count == (N - 1)) & new_A) ? COMPUTE : WAIT;
            COMPUTE: next_state = (count < (3 * N - 3)) ? COMPUTE : WAIT;
            default: next_state = WAIT;
        endcase
    end

    always @(posedge clk) begin
        if (reset)
            state <= WAIT;
        else
            state <= next_state;
    end

    always @(posedge clk) begin
        if ((state == LOAD) | (state == COMPUTE)) 
            count <= count + 1;
        if ((state == LOAD & count >= N - 1) | (state == COMPUTE & count >= 3 * N - 3) | state == WAIT)  begin
            count <= 0;
        end
    end

    assign clear_a = (state == COMPUTE);
    assign clear_b = (state == LOAD);
    assign mode_cl = ((state == COMPUTE) | (state == WAIT));
endmodule