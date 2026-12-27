SIM ?= icarus
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES = $(PWD)/../../rtl/skew.sv
COMPILE_ARGS += -g2012 -Pskew.N=8

COCOTB_TOPLEVEL = skew
COCOTB_TEST_MODULES = test_skew

include $(shell cocotb-config --makefiles)/Makefile.sim