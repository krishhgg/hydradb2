PY := .venv/bin/python
.PHONY: setup test eval replay demo pilot

setup:
	uv venv --allow-existing --python 3.12
	uv pip install -r requirements.txt

test:
	$(PY) -m pytest -q tests.py
	node --check web/app.js

pilot:
	$(PY) evidence.py dev 10

eval: test
	$(PY) evidence.py test 123
	$(PY) judge.py test 123 5000 --ablate
	$(PY) timing.py
	$(PY) report.py
	$(PY) build.py

replay: test
	$(PY) evidence.py test 123
	$(PY) report.py 123 --replay
	$(PY) build.py

demo:
	$(PY) build.py

.PHONY: screens
screens:
	$(PY) -m poc.screen time
	$(PY) -m poc.screen fin
