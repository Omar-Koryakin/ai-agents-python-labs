# This is the BUILD target, do not remove it, and do not modify it's name
.PHONY: python-cli-build
python-cli-build:
	pip install -r requirements.txt

# This is the RUN target, do not remove it, and do not modify it's name
.PHONY: python-cli-run
python-cli-run: ;

# This is the command run by the IDE's run button
.PHONY: lab-run
lab-run:
	@PYTHONPATH=src:$PYTHONPATH python $(FILE)

# This is the command run by the IDE's test button
.PHONY: lab-test
lab-test:
	@PYTHONPATH=src:$PYTHONPATH python -m unittest -v $(FILE)
