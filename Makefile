PYTHON ?= python
OUT ?= .ci-results
export COVERAGE_FILE = $(OUT)/.coverage
.PHONY: ci syntax tests coverage
ci: coverage
syntax:
	@mkdir -p "$(OUT)"
	@echo '[1/3] Validacion sintactica'
	$(PYTHON) -m compileall -q almagest.py test_*.py
	@echo 'Sintaxis: OK'
tests: syntax
	@echo '[2/3] Pruebas automatizadas'
	$(PYTHON) -m coverage run --branch --source=almagest -m unittest discover -v
coverage: tests
	@echo '[3/3] Reportes y umbral de cobertura'
	$(PYTHON) -m coverage json -o "$(OUT)/coverage.json"
	$(PYTHON) -m coverage xml -o "$(OUT)/coverage.xml"
	$(PYTHON) -m coverage report -m --fail-under=95
