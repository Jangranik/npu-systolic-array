module memory #(parameter WIDTH = 64, parameter DEPTH = 8)
(
    input clk,
    input [$clog2(DEPTH) - 1: 0] waddr,
    input [WIDTH - 1: 0] wdata,
    input we, 
    input [$clog2(DEPTH) - 1: 0] raddr,
    output reg [WIDTH - 1: 0] rdata
);
    (* ram_style = "block" *) reg [WIDTH-1:0] mem [0:DEPTH-1];
    always @(posedge clk) begin
        if (we)
            mem[waddr] <= wdata;
        rdata <= mem[raddr];
    end

endmodule