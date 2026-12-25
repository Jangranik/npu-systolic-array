SIM ?= icarus
TOPLEVEL_LANG ?= verilog
VERILOG_SOURCES = $(PWD)/../../rtl/controller.sv
COMPILE_ARGS += -g2012 -Pcontroller.N=8
COCOTB_TOPLEVEL = controller
COCOTB_TEST_MODULES = test_controller
include $(shell cocotb-config --makefiles)/Makefile.sim