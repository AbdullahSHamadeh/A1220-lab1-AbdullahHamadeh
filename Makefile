PYTHON ?= python3
export PYTHONPATH := src

.PHONY: demo run test send

demo run:
	$(PYTHON) -m receipt_reader.main --demo

test:
	$(PYTHON) -m unittest discover -s tests -v

send:
	$(PYTHON) -m receipt_reader.main --send receipts
