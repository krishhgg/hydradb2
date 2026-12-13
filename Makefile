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

.PHONY: quiz-index quiz-eval quiz-replay
quiz-index:
	$(PY) -m poc.pairs dev
	$(PY) -m poc.pairs test

quiz-eval: quiz-index
	$(PY) -m poc.reader live
	$(PY) -m poc.checks

quiz-replay: quiz-index
	$(PY) -m poc.reader replay
