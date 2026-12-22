SIM ?= icarus
TOPLEVEL_LANG ?= verilog
VERILOG_SOURCES = $(PWD)/../../rtl/pe.sv $(PWD)/../../rtl/systolic_array.sv
COMPILE_ARGS += -g2012 -Psystolic_array.N=8
COCOTB_TOPLEVEL = systolic_array
COCOTB_TEST_MODULES = test_array
include $(shell cocotb-config --makefiles)/Makefile.sim