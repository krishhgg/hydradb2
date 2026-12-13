.PHONY: quiz-index quiz-eval quiz-replay
quiz-index:
	$(PY) -m benchmark.audit
	$(PY) -m poc.pairs dev
	$(PY) -m poc.pairs test

quiz-eval: quiz-index
	$(PY) -m poc.reader live
	$(PY) -m poc.checks

quiz-replay: quiz-index
	$(PY) -m poc.reader replay
