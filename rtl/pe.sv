(* use_dsp = "yes" *) module pe(input signed [7:0]a_in,
          input signed [7:0]b_in,
          input signed [31:0]sum_in,
          input clk,
          input load,
          input compute, 
          input swap,
          input reset,
          output signed [7:0]a_out,
          output signed [7:0]b_out,
          output signed [31:0]sum_out)
          ;
    reg signed [7:0] w, a, w_next;
    reg signed [31:0] psum;
    always @(posedge clk) begin
        if (reset) begin
            w <= 0;
            w_next <= 0;
            a <= 0;
            psum <= 0;
        end else begin
            if (load)
                w_next <= b_in;
            if (compute) begin
                a <= a_in;
                psum <= sum_in + a_in * w;
            end
            if (swap)
                w <= w_next;
        end 
    end
    assign a_out = a;
    assign b_out = w_next;
    assign sum_out = psum;
endmodule
