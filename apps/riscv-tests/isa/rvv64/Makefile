# ==============================================================================
# RVV Verification - Assembly Test Suite
# Ara Vector Core | VLEN=256 | NrLanes=2
# ==============================================================================
# Usage:
#   make spike        - Run single test on Spike (default: TEST=vle8)
#   make simv         - Run single test on Ara RTL
#   make spike-all    - Run all tests on Spike with summary report
#   make simv-all     - Run all tests on Ara RTL with summary report
#   make run-all      - Run all tests on Spike then Ara
#   make wave         - Open waveform in GTKWave
#   make disasm       - Disassemble ELF
#   make clean        - Remove build artifacts (waves preserved)
#   make clean-all    - Remove all build artifacts including waves
#   make help         - Show this help
#
# Options:
#   TEST=<n>          - Target a specific test (e.g., make simv TEST=vloxei8_v-0)
#   TRACE=1           - Enable waveform generation for RTL simulation
#   ARA_ROOT=<path>   - Override ARA root directory (auto-detected by default)
# ==============================================================================

# ==============================================================================
# ARA Root Auto-Detection
# Resolves relative to this Makefile: rvv64/../../../../ = ara root
# Override: make ARA_ROOT=/custom/path <target>
# ==============================================================================
MKFILE_DIR := $(dir $(realpath $(lastword $(MAKEFILE_LIST))))
ARA_ROOT   ?= $(realpath $(MKFILE_DIR)/../../../..)

# ==============================================================================
# Tool Paths
# ==============================================================================
INSTALL_DIR = $(ARA_ROOT)/install
SIM_DIR     = $(ARA_ROOT)/hardware/build/verilator

CLANG      = $(INSTALL_DIR)/riscv-llvm/bin/clang
OBJDUMP    = $(INSTALL_DIR)/riscv-llvm/bin/llvm-objdump
SPIKE      = $(INSTALL_DIR)/riscv-isa-sim/bin/spike
SPIKE_DASM = $(INSTALL_DIR)/riscv-isa-sim/bin/spike-dasm
SIM        = $(SIM_DIR)/Vara_tb_verilator

# ==============================================================================
# Directory Structure
# ==============================================================================
SRC_DIR           = src
BUILD_DIR        ?= build
INCLUDE_SPIKE_DIR = include_spike
INCLUDE_ARA_DIR   = include_ara

ELF_DIR    = $(BUILD_DIR)/elf
LOG_DIR    = $(BUILD_DIR)/logs
OUT_DIR    = $(BUILD_DIR)/out
WAVE_DIR   = $(BUILD_DIR)/waves
CYCLE_DIR  = $(BUILD_DIR)/cycle
REPORT_DIR = $(BUILD_DIR)/reports

# ==============================================================================
# Compiler & Linker Flags
# ==============================================================================
ARCH_FLAGS = --target=riscv64-unknown-elf -march=rv64gv_zfh_zvfh -mabi=lp64d -mcmodel=medany

OPT_FLAGS  = -O2 -fno-vectorize -fno-PIC -fno-pie -fno-builtin -mno-relax -mno-implicit-float

LINK_FLAGS = -fuse-ld=lld -nostdlib -nostartfiles -std=gnu99 -fno-common -DPREALLOCATE=1 -D__FLOAT_SUPPORT__

BASE_CFLAGS = $(ARCH_FLAGS) $(OPT_FLAGS) $(LINK_FLAGS)

SPIKE_CFLAGS = $(BASE_CFLAGS) -D__SPIKE__=1 -Dstatic_assert=_Static_assert -include $(INCLUDE_SPIKE_DIR)/encoding.h \
               -I$(INCLUDE_SPIKE_DIR) -T $(INCLUDE_SPIKE_DIR)/test.ld

ARA_CFLAGS   = $(BASE_CFLAGS) -Wl,--defsym,ALIGNMENT=16                \
               -I$(INCLUDE_ARA_DIR) -T $(INCLUDE_ARA_DIR)/arch.link.ld

SPIKE_FLAGS  = --isa=rv64gcv_zfh --varch="vlen:256,elen:64"

# ==============================================================================
# Test Selection
# ==============================================================================
TEST      ?= vle8
SRC        = $(SRC_DIR)/$(TEST).S
SPIKE_ELF  = $(ELF_DIR)/$(TEST).spike.elf
SIMV_ELF   = $(ELF_DIR)/$(TEST).simv.elf
TESTS      = $(basename $(notdir $(wildcard $(SRC_DIR)/*.S)))

# ==============================================================================
# Default
# ==============================================================================
.PHONY: all spike simv spike-all simv-all run-all log_process cycle wave disasm list clean help
all: $(SPIKE_ELF) $(SIMV_ELF)
	@echo "[BUILD] $(TEST) ready for spike and simv"

# ==============================================================================
# Build Rules
# ==============================================================================
$(SPIKE_ELF): $(SRC)
	@mkdir -p $(ELF_DIR)
	@echo "--- Building Spike ELF: $(TEST) ---"
	@$(CLANG) $(SPIKE_CFLAGS) $< -o $@

$(SIMV_ELF): $(SRC)
	@mkdir -p $(ELF_DIR)
	@echo "--- Building Ara Simv ELF: $(TEST) ---"
	@$(CLANG) $(ARA_CFLAGS) $< -o $@

# ==============================================================================
# Single Test Targets
# ==============================================================================
spike: $(SPIKE_ELF)
	@mkdir -p $(OUT_DIR) $(LOG_DIR)
	@echo "--- Running Spike: $(TEST) ---"
	@$(SPIKE) $(SPIKE_FLAGS) -l $< \
		1> $(OUT_DIR)/$(TEST).spike.out \
		2> $(LOG_DIR)/$(TEST).spike.log; \
	exit_code=$$?; \
	if [ $$exit_code -eq 0 ]; then \
		echo "PASSED" >> $(OUT_DIR)/$(TEST).spike.out; \
		echo "[PASS] $(TEST) (exit=0)"; \
	else \
		echo "FAILED (exit=$$exit_code)" >> $(OUT_DIR)/$(TEST).spike.out; \
		echo "[FAIL] $(TEST) (exit=$$exit_code)"; \
	fi; \
	exit 0

simv: $(SIMV_ELF)
	@mkdir -p $(OUT_DIR) $(LOG_DIR) $(WAVE_DIR)
	@echo "--- Running Ara RTL: $(TEST) (TRACE=$(if $(TRACE),ON,OFF)) ---"
	-$(SIM) $(if $(TRACE),-t,) -l ram,$(abspath $<),elf \
		1> $(OUT_DIR)/$(TEST).simv.out 2>&1
	@$(MAKE) -s log_process TEST=$(TEST) TRACE=$(TRACE)
	@result_line=$$(grep -E "SUCCESS|FAILED" $(OUT_DIR)/$(TEST).simv.out | tail -1); \
	if echo "$$result_line" | grep -q "SUCCESS"; then \
		echo "[PASS] $(TEST) | $$result_line"; \
	elif [ -n "$$result_line" ]; then \
		echo "[FAIL] $(TEST) | $$result_line"; \
	else \
		echo "[UNKN] $(TEST) | No result. Check $(OUT_DIR)/$(TEST).simv.out"; \
	fi

# ==============================================================================
# Batch Targets with Summary Report
# ==============================================================================
spike-all:
	@mkdir -p $(REPORT_DIR) $(OUT_DIR) $(LOG_DIR) $(ELF_DIR)
	@echo ""
	@echo "====================================================" >  $(REPORT_DIR)/spike_results.log
	@echo " Spike Test Results - $$(date)"                       >> $(REPORT_DIR)/spike_results.log
	@echo "====================================================" >> $(REPORT_DIR)/spike_results.log
	@pass=0; fail=0; \
	for t in $(TESTS); do \
		$(CLANG) $(SPIKE_CFLAGS) $(SRC_DIR)/$$t.S \
			-o $(ELF_DIR)/$$t.spike.elf 2>/dev/null; \
		$(SPIKE) $(SPIKE_FLAGS) -l $(ELF_DIR)/$$t.spike.elf \
			1> $(OUT_DIR)/$$t.spike.out \
			2> $(LOG_DIR)/$$t.spike.log; \
		exit_code=$$?; \
		if [ $$exit_code -eq 0 ]; then \
			pass=$$((pass+1)); \
			echo "PASSED" >> $(OUT_DIR)/$$t.spike.out; \
			echo "[PASS] $$t (exit=0)" | tee -a $(REPORT_DIR)/spike_results.log; \
		else \
			fail=$$((fail+1)); \
			echo "FAILED (exit=$$exit_code)" >> $(OUT_DIR)/$$t.spike.out; \
			echo "[FAIL] $$t (exit=$$exit_code)" | tee -a $(REPORT_DIR)/spike_results.log; \
		fi; \
	done; \
	echo "----------------------------------------------------"                               >> $(REPORT_DIR)/spike_results.log; \
	echo "TOTAL: $$((pass+fail)) | PASS: $$pass | FAIL: $$fail"  | tee -a $(REPORT_DIR)/spike_results.log; \
	echo ""; \
	echo "Report saved: $(REPORT_DIR)/spike_results.log"

simv-all:
	@mkdir -p $(REPORT_DIR) $(OUT_DIR) $(LOG_DIR) $(ELF_DIR) $(WAVE_DIR)
	@echo ""
	@echo "===================================================="
	@echo " Ara RTL Test Results - $$(date)"
	@echo " Running $(words $(TESTS)) tests..."
	@echo "===================================================="
	@echo "====================================================" >  $(REPORT_DIR)/simv_results.log
	@echo " Ara RTL Test Results - $$(date)"                     >> $(REPORT_DIR)/simv_results.log
	@echo "====================================================" >> $(REPORT_DIR)/simv_results.log
	@pass=0; fail=0; hang=0; \
	for t in $(TESTS); do \
		echo -n "  Running $$t ... "; \
		$(CLANG) $(ARA_CFLAGS) $(SRC_DIR)/$$t.S \
			-o $(ELF_DIR)/$$t.simv.elf 2>/dev/null; \
		timeout 1200 $(SIM) -l ram,$(abspath $(ELF_DIR)/$$t.simv.elf),elf \
			1> $(OUT_DIR)/$$t.simv.out 2>&1; \
		exit_code=$$?; \
		if [ $$exit_code -eq 124 ]; then \
			hang=$$((hang+1)); \
			echo "[HANG] $$t (timeout >1200s)" | tee -a $(REPORT_DIR)/simv_results.log; \
		else \
			result_line=$$(grep -E "SUCCESS|FAILED" $(OUT_DIR)/$$t.simv.out | tail -1); \
			if echo "$$result_line" | grep -q "SUCCESS"; then \
				pass=$$((pass+1)); \
				echo "[PASS] $$t | $$result_line" | tee -a $(REPORT_DIR)/simv_results.log; \
			else \
				fail=$$((fail+1)); \
				echo "[FAIL] $$t | $$result_line" | tee -a $(REPORT_DIR)/simv_results.log; \
			fi; \
		fi; \
	done; \
	echo "----------------------------------------------------"                                        >> $(REPORT_DIR)/simv_results.log; \
	echo "TOTAL: $$((pass+fail+hang)) | PASS: $$pass | FAIL: $$fail | HANG: $$hang" | tee -a $(REPORT_DIR)/simv_results.log; \
	echo ""; \
	echo "Report saved: $(REPORT_DIR)/simv_results.log"

run-all: spike-all simv-all

# ==============================================================================
# Post-Processing (internal)
# ==============================================================================
# cycle_add_to_log.py: prepends sim time (ps) to each log line for GTKWave
# correlation. Constants: RESET=21ps, CLK=2ps (500MHz). See script header.
log_process:
	@mkdir -p $(LOG_DIR) $(WAVE_DIR)
	@if [ "$(TRACE)" = "1" ] && [ -f sim.fst ]; then \
		mv sim.fst $(WAVE_DIR)/$(TEST).fst; \
		echo "[TRACE] Waveform: $(WAVE_DIR)/$(TEST).fst"; \
	fi
	@if [ -f trace_hart_0.dasm ]; then \
		$(SPIKE_DASM) < trace_hart_0.dasm > $(LOG_DIR)/$(TEST).simv.log; \
		mv trace_hart_0.dasm $(LOG_DIR)/$(TEST).simv.dasm; \
		$(MAKE) -s cycle TEST=$(TEST); \
	fi

cycle:
	@mkdir -p $(CYCLE_DIR)
	@if [ -f $(LOG_DIR)/$(TEST).simv.log ]; then \
		python3 cycle_add_to_log.py $(LOG_DIR)/$(TEST).simv.log; \
		mv $(LOG_DIR)/$(TEST).simv_cycle.log $(CYCLE_DIR)/$(TEST).cycle.log; \
		echo "[CYCLE] Saved: $(CYCLE_DIR)/$(TEST).cycle.log"; \
	else \
		echo "[ERROR] $(LOG_DIR)/$(TEST).simv.log not found. Run make simv first."; \
	fi

# ==============================================================================
# Utility Targets
# ==============================================================================
wave:
	@if [ -f "$(WAVE_DIR)/$(TEST).fst" ]; then \
		echo "[WAVE] Opening: $(WAVE_DIR)/$(TEST).fst"; \
		gtkwave $(WAVE_DIR)/$(TEST).fst \
			$(if $(wildcard $(WAVE_DIR)/vloxei.gtkw),$(WAVE_DIR)/vloxei.gtkw,) & \
	else \
		echo "[ERROR] No waveform found. Run: make simv TRACE=1 TEST=$(TEST)"; \
	fi

disasm: $(SIMV_ELF)
	@mkdir -p $(LOG_DIR)
	@$(OBJDUMP) -D $< > $(LOG_DIR)/$(TEST).simv.dis
	@echo "[DISASM] Saved: $(LOG_DIR)/$(TEST).simv.dis"

list:
	@echo "[TESTS] $(words $(TESTS)) tests found in $(SRC_DIR)/:"
	@for t in $(TESTS); do echo "  $$t"; done

clean:
	@rm -rf $(BUILD_DIR) 
	@rm -f sim.fst trace_hart_0.dasm
	@echo "--- Cleanup Complete ---"

# ==============================================================================
# Help
# ==============================================================================
help:
	@echo "=================================================================="
	@echo "  RVV Verification - Assembly Test Suite"
	@echo "  Ara Vector Core | VLEN=256 | NrLanes=2"
	@echo "=================================================================="
	@echo "  Environment:"
	@echo "    ARA_ROOT : $(ARA_ROOT)"
	@echo "    Simulator: $(SIM)"
	@echo "    Spike    : $(SPIKE)"
	@echo "    Tests    : $(words $(TESTS)) found in $(SRC_DIR)/"
	@echo "    Default  : TEST=$(TEST)"
	@echo "  ----------------------------------------------------------------"
	@echo "  Single Test Targets"
	@echo "  ----------------------------------------------------------------"
	@echo "    make spike  TEST=<n>           Build and run on Spike"
	@echo "    make simv   TEST=<n>           Build and run on Ara RTL"
	@echo "    make simv   TEST=<n> TRACE=1   Run with waveform capture"
	@echo "    make wave   TEST=<n>           Open waveform in GTKWave"
	@echo "    make disasm TEST=<n>           Disassemble RTL ELF"
	@echo "    make all    TEST=<n>           Build both ELFs (no run)"
	@echo "  ----------------------------------------------------------------"
	@echo "  Batch Targets"
	@echo "  ----------------------------------------------------------------"
	@echo "    make spike-all                 Run all tests on Spike"
	@echo "    make simv-all                  Run all tests on Ara RTL"
	@echo "    make run-all                   Run all on Spike then Ara RTL"
	@echo "  ----------------------------------------------------------------"
	@echo "  Build Outputs"
	@echo "  ----------------------------------------------------------------"
	@echo "    $(ELF_DIR)/<test>.spike.elf      Spike ELF binary"
	@echo "    $(ELF_DIR)/<test>.simv.elf       Ara RTL ELF binary"
	@echo "    $(OUT_DIR)/<test>.simv.out       Raw simulator output"
	@echo "    $(LOG_DIR)/<test>.simv.log       Disassembled trace"
	@echo "    $(CYCLE_DIR)/<test>.cycle.log    Trace with sim time (ps)"
	@echo "    $(WAVE_DIR)/<test>.fst           GTKWave waveform"
	@echo "  ----------------------------------------------------------------"
	@echo "  Reports"
	@echo "  ----------------------------------------------------------------"
	@echo "    $(REPORT_DIR)/spike_results.log  Spike pass/fail summary"
	@echo "    $(REPORT_DIR)/simv_results.log   Ara RTL pass/fail summary"
	@echo "  ----------------------------------------------------------------"
	@echo "  Utility"
	@echo "  ----------------------------------------------------------------"
	@echo "    make list                      List all available tests"
	@echo "    make clean                     Remove artifacts (keep waves)"
	@echo "    make clean-all                 Remove all including waves"
	@echo "=================================================================="