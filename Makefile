.PHONY: test generate solve benchmark serve

PYTHON ?= python3
PYTHONPATH := backend

test:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m unittest discover -s tests

generate:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m voxelnav3d generate --output examples/maps/generated.json

solve:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m voxelnav3d solve --map examples/maps/demo.json --algo astar --start 0,0,0 --goal 9,7,4 --output examples/results/demo-solution.json

benchmark:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m voxelnav3d benchmark --cases 8 --output examples/results/benchmark.json

serve:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m voxelnav3d serve --host 127.0.0.1 --port 8000

