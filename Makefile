.DEFAULT_GOAL := list

TARGETS := risc0-dev risc0-prod report-benchmark clean
PPROF_DIR ?= artifacts/pprof/$(notdir $(CURDIR))
TRIALS ?= 5
BLOCKS ?= 1,4,16,64
LOCK_FLAGS ?= --require-clean

.PHONY: list $(TARGETS)

list:
	@printf "Targets:\n"
	@printf "  make risc0-dev\n"
	@printf "  make risc0-prod\n"
	@printf "  make report-benchmark\n"
	@printf "  make clean\n"

risc0-dev:
	@ts="$$(date -u +"%Y%m%d-%H%M%SZ")"; \
	out_file="$(PPROF_DIR)/dev-$$ts.pb"; \
	mkdir -p "$(PPROF_DIR)"; \
	printf "RISC0_PPROF_OUT=%s\n" "$$out_file"; \
	RISC0_PPROF_OUT="$$out_file" RISC0_PPROF_ENABLE_INLINE_FUNCTIONS=1 RUST_LOG=info RISC0_DEV_MODE=1 RISC0_INFO=1 cargo run -p host

risc0-prod: ; cargo run -p host --release

report-benchmark:
	@python3 scripts/report_benchmark.py --trials "$(TRIALS)" --blocks "$(BLOCKS)" $(LOCK_FLAGS)

clean: ; cargo clean
