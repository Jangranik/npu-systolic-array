module controller #(parameter N = 8)
(
    input clk,
    input reset,
    input new_A,
    input new_B, 
    output load,
    output compute,
    output swap,
    output reg clear_a,
    output reg clear_b,
    output reg [$clog2(N) - 1: 0] load_count,
    output reg [$clog2(3 * N-2) - 1: 0] compute_count
);

    localparam LOAD_WAIT = 0, LOAD = 1, HOLD = 2;
    localparam COMPUTE_WAIT = 0, COMPUTE = 1;
    reg [1:0] load_state, load_next_state;
    reg compute_state, compute_next_state;
    wire start = (new_A & load_state == HOLD) | (new_A & ~new_B & load_state == LOAD_WAIT);

    always @(*) begin
        case (load_state)
            LOAD_WAIT: load_next_state = new_B ? LOAD : LOAD_WAIT;
            LOAD: load_next_state = (load_count == N - 1) ? HOLD : LOAD;
            HOLD: load_next_state = swap ? LOAD_WAIT : HOLD;
            default: load_next_state = LOAD_WAIT;
        endcase
        case (compute_state)
            COMPUTE_WAIT: compute_next_state = start ? COMPUTE : COMPUTE_WAIT;
            COMPUTE: compute_next_state = (compute_count < (3 * N - 3)) ? COMPUTE : start ? COMPUTE : COMPUTE_WAIT;
            default: compute_next_state = COMPUTE_WAIT;
        endcase
    end

    always @(posedge clk) begin
        if (reset) begin
            compute_state <= COMPUTE_WAIT;
            load_state <= LOAD_WAIT;
        end
        else begin
            compute_state <= compute_next_state;
            load_state <= load_next_state;
        end
    end

    always @(posedge clk) begin
        if (load_state == LOAD) 
            load_count <= load_count + 1;
        if (compute_state == COMPUTE)
            compute_count <= compute_count + 1;
        if ((load_state == LOAD & load_count >= N - 1) | load_state == LOAD_WAIT)  
            load_count <= 0;
        if((compute_state == COMPUTE & compute_count >= 3 * N - 3) | compute_state == COMPUTE_WAIT)
            compute_count <= 0;
        if (reset) begin
            compute_count <= 0;
            load_count <= 0;
        end
    end
    
    assign clear_a = (compute_count == (N - 1));
    assign clear_b = (load_count == (N - 1));

    assign compute = (compute_state == COMPUTE);
    assign load = (load_state == LOAD);
    assign swap = (load_state == HOLD & start & (compute_state == COMPUTE_WAIT | compute_count == 3 * N - 3));
endmodule