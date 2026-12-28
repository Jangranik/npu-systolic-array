SIM ?= icarus
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES = $(wildcard $(PWD)/../../rtl/*.sv)
COMPILE_ARGS += -g2012 -Ptop.N=8

COCOTB_TOPLEVEL = top
COCOTB_TEST_MODULES = test_top

include $(shell cocotb-config --makefiles)/Makefile.sim