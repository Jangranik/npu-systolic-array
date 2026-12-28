SIM ?= icarus
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES = $(PWD)/../../rtl/collector.sv
COMPILE_ARGS += -g2012 -Pcollector.N=8

COCOTB_TOPLEVEL = collector
COCOTB_TEST_MODULES = test_collector

include $(shell cocotb-config --makefiles)/Makefile.sim