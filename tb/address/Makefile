SIM ?= icarus
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES = $(PWD)/../../rtl/address.sv
COMPILE_ARGS += -g2012 -Paddress.N=8

COCOTB_TOPLEVEL = address
COCOTB_TEST_MODULES = test_address

include $(shell cocotb-config --makefiles)/Makefile.sim