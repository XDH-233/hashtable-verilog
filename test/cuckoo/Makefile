TOPLEVEL_LANG = verilog

ifdef VCS_HOME
	SIM ?= vcs
else
	SIM ?= verilator
endif

PWD = $(shell pwd)

export COCOTB_RANDOM_SEED=12345678

WAVES ?= 1

COCOTB_HDL_TIMEUNIT = 1ns
COCOTB_HDL_TIMEPRECISION = 1ps

export PYTHONPATH := $(PWD)/../:$(PYTHONPATH)

DUT      = cuckoo_hash_top
TOPLEVEL = $(DUT)
COCOTB_TEST_MODULES   = test_$(DUT)

RTL_PATH = ../../rtl/cuckoo_hash

VERILOG_SOURCES += $(PWD)/${RTL_PATH}/cuckoo_hash_top.v
VERILOG_SOURCES += $(PWD)/${RTL_PATH}/cuckoo_hash.v
VERILOG_SOURCES += $(PWD)/${RTL_PATH}/cuckoo_hash_ram_top.v
VERILOG_SOURCES += $(PWD)/${RTL_PATH}/../ram/dual_port_ram.v
VERILOG_SOURCES += $(PWD)/${RTL_PATH}/../ram/syn_fifo_fwft.v
VERILOG_SOURCES += $(PWD)/${RTL_PATH}/../crc/CRC32_D32.v




# VERILOG_INCLUDE_DIRS += $(PWD)/rdl_gen/csr

ifeq ($(SIM), vcs)
	COMPILE_ARGS = +v2k \
		-full64 \
		+vcs+fsdbon \
		-sverilog \
		-debug_acc+all -debug_region+cell+encrypt \
		-LDFLAGS -Wl,--no-as-needed \
		-timescale=1ns/1ps \
		-debug_access+r+w+nomemcbk -debug_region+cell \
		+vpi \
		+lint=PCWM \
		-kdb \
		-lca \
		-l build.log \
		+lint=TFIPC-L \
		+define+DUMP_FSDB_WITH_STRUCT \
		+define+DUMP_FSDB_WITH_STRUCT \
		+define+BITS_MEM_SIMLIB \
		+error+10000

else ifeq ($(SIM), icarus)
	PLUSARGS += -fst

	COMPILE_ARGS += $(foreach v,$(filter PARAM_%,$(.VARIABLES)),-P $(TOPLEVEL).$(subst PARAM_,,$(v))=$($(v)))

	ifeq ($(WAVES), 1)
		VERILOG_SOURCES += iverilog_dump.v
		COMPILE_ARGS += -s iverilog_dump
	endif
else ifeq ($(SIM), verilator)
	COMPILE_ARGS += -Wno-SELRANGE -Wno-WIDTH -Wno-BLKANDNBLK -Wno-PINMISSING

	ifneq ($(WITH_FIFO),)
  		ifeq ($(WITH_FIFO),1)
    		COMPILE_ARGS += +define+BITS_MEM_SIMLIB=1
  		endif
	endif

	ifeq ($(WAVES), 1)
		EXTRA_ARGS += --trace --trace-fst --trace-structs
	endif
endif

include $(shell cocotb-config --makefiles)/Makefile.sim


# rdl_gen:
# 	tclsh $(PROJECT_ROOT)/script/tcu_interface/tcu_register/filelist_parser.tcl  $(PROJECT_ROOT)/script/tcu_interface/tcu_register/rdl_src/filelist.f .

# struct_gen:
# 	python3 $(PROJECT_ROOT)/script/tcu_interface/tcu_struct/tcu_struct.py --gen-sv --svfile ./struct_gen/tcu_structs.svh

iverilog_dump.v:
	echo 'module iverilog_dump();' > $@
	echo 'initial begin' >> $@
	echo '    $$dumpfile("$(TOPLEVEL).fst");' >> $@
	echo '    $$dumpvars(0, $(TOPLEVEL));' >> $@
	echo 'end' >> $@
	echo 'endmodule' >> $@

clean::
	@rm -rf iverilog_dump.v
	@rm -rf dump.fst $(TOPLEVEL).fst