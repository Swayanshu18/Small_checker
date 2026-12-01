# Policy answer checker

A tiny, dependency-free Python CLI that splits an answer into claims and compares the content words in each claim with individual reference sentences. It labels claims `supported`, `partial`, `unsupported`, or `contradicts` and reports a simple overlap score. A close lexical match with different negation or a different explicit number is labeled `contradicts`.

## Run

Requires Python 3.10 or newer. From this directory:

```sh
python checker.py --reference examples/policy.txt --answer examples/answer.txt
```

Use `--json` for machine-readable output. Either path may be `-` to read that input from stdin.

## Examples and tests

The sample policy and answer include a supported claim, a partially grounded claim, and an unsupported claim. Run the tests with:

```sh
python -m unittest discover -s tests -v
```

## Limitations

This checker uses word overlap, not language understanding. It can miss paraphrases and mishandle negation that is phrased in less common ways, ranges, dates, and claims whose words appear in the policy but describe a different relationship. Treat its labels as review hints, not proof that a claim is true. A useful next improvement would be a larger evaluation set covering paraphrases and tricky numeric or negation scope.
