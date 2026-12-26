SIM ?= icarus
TOPLEVEL_LANG ?= verilog
VERILOG_SOURCES = $(PWD)/../../rtl/memory.sv
COMPILE_ARGS += -g2012 -Pmemory.WIDTH=64 -Pmemory.DEPTH=8
COCOTB_TOPLEVEL = memory
COCOTB_TEST_MODULES = test_memory
include $(shell cocotb-config --makefiles)/Makefile.sim