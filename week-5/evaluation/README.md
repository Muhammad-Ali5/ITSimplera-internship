# Regex evaluation data

Place only manually reviewed, human-labelled examples in this directory as JSONL.
Each line must contain `text` and `expected_ids`, for example:

```json
{"text":"gandum has peeli kungi","expected_ids":["wheat","W2"]}
```

The example above documents the schema only. It is not a scored gold dataset.
Do not claim precision/recall until a reviewer labels a representative set and the
evaluation command is run. Keep annotator, date, sampling method and adjudication
notes in a companion report.
