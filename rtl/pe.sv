module pe(input signed [7:0]a_in,
          input signed [7:0]b_in,
          input signed [31:0]sum_in,
          input clk,
          input mode_cl,
          input reset,
          output signed [7:0]a_out,
          output signed [7:0]b_out,
          output signed [31:0]sum_out)
          ;
    reg signed [7:0] w, a;
    reg signed [31:0] psum;
    always @(posedge clk) begin
        if (reset) begin
            w <= 0;
            a <= 0;
            psum <= 0;
        end else begin
            if (!mode_cl) begin
                w <= b_in;
            end 
            else begin
                a <= a_in;
                psum <= sum_in + (a_in * w);
            end
        end 
    end
    assign a_out = a;
    assign b_out = w;
    assign sum_out = psum;
endmodule
