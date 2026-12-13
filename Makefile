PY := .venv/bin/python
export OPENBLAS_NUM_THREADS := 1
.PHONY: proviso-replay proviso-eval
.PHONY: setup test eval replay demo pilot

setup:
	uv venv --allow-existing --python 3.12
	uv pip install -r requirements.txt

test:
	$(PY) -m pytest -q tests.py
	node --check web/app.js
	node --check desk/app.js

pilot:
	$(PY) evidence.py dev 10

proviso-eval: test
	$(PY) evidence.py test 123
	$(PY) judge.py test 123 5000 --ablate
	$(PY) timing.py
	$(PY) report.py
	$(PY) build.py

proviso-replay: test
	$(PY) evidence.py test 123
	$(PY) report.py 123 --replay
	$(PY) build.py

demo:
	$(PY) -m desk.build
	$(PY) -m poc.frames

eval: test quiz-eval
	$(MAKE) demo

replay: test quiz-replay
	$(MAKE) demo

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
