SITE_DIR ?= site

SITE_FILES := \
	index.html \
	assets/app.js \
	assets/style.css \
	results/results.json \
	results/RESULTS.md

SITE_TARGETS := $(addprefix $(SITE_DIR)/,$(SITE_FILES))

.PHONY: all site clean

all: $(SITE_TARGETS)

site: $(SITE_TARGETS)

$(SITE_DIR)/%: %
	@mkdir -p "$(@D)"
	cp "$<" "$@"

clean:
	rm -rf "$(SITE_DIR)"
