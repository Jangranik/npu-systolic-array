# Synthesizes, places and routes top for one version of the design.
#
# Run from the repo root:
#   vivado -mode batch -source fpga/synth.tcl -tclargs <rtl folder> <output folder> <clock period in ns>

set part   xc7z020clg400-1
set rtl    [lindex $argv 0]
set out    [lindex $argv 1]
set period [lindex $argv 2]
file mkdir $out

# Clock constraint. HD.CLK_SRC tells Vivado where the clock buffer will be,
# since this design is built on its own (out of context).
set f [open $out/clock.xdc w]
puts $f "create_clock -period $period -name clk \[get_ports clk\]"
puts $f "set_property HD.CLK_SRC BUFGCTRL_X0Y0 \[get_ports clk\]"
close $f

read_verilog -sv [glob $rtl/*.sv]
read_xdc $out/clock.xdc

# out_of_context: C is 2048 bits wide, far more than the chip has pins,
# so the ports are not connected to pins.
synth_design -top top -part $part -mode out_of_context
opt_design
place_design
phys_opt_design
route_design

write_checkpoint -force $out/routed.dcp

report_utilization -file $out/utilization.txt
report_utilization -hierarchical -file $out/utilization_by_module.txt
report_timing_summary -file $out/timing_summary.txt
report_timing -max_paths 5 -file $out/slowest_paths.txt

set wns [get_property SLACK [get_timing_paths -max_paths 1 -setup]]
puts "RESULT part=$part period=$period ns, setup slack=$wns ns"
