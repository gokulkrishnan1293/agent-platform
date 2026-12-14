# 7. Evaluation

Evaluation is built in and is how a draft earns publication. It uses the same comparison engine as feedback, so "what
counts as right" is defined once. Contract: [contracts/eval-case.schema.json](contracts/eval-case.schema.json).

## Eval sets and cases

- An **eval set** belongs to one agent. It has a name, a description, scorer settings and a list of cases.
- An **eval case** is an input (valid against the agent's `input_schema`), an expected output (valid against
  `output_schema`, or a partial of it), tags and a source.
- Cases can be added at any time:

| Source | How |
|---|---|
| `manual` | Typed or pasted in the UI |
| `upload` | JSONL upload, one case per line |
| `playground` | "Save as eval case" on a playground run, after correcting its output |
| `feedback` | "Add to eval set" on a reviewed application run: input + final answer |

- Editing a case creates a new revision; eval results record the revision they used, so old results stay meaningful.
- Inputs that reference files (documents) store blob references; the files are kept as long as a case uses them.

## Scoring

The **comparison engine** pairs expected and actual items per item collection (by `match` fields) and compares fields:

| Comparator | For |
|---|---|
| `exact` | Strings, codes, enums |
| `normalised` | Strings after case, whitespace and punctuation folding |
| `set` | Arrays where order doesn't matter |
| `number` | Numbers within an absolute or relative tolerance |
| `judge` | An LLM judge with a rubric; returns a score and a reason |
| `tool:<name>` | Any registered tool with input `{expected, actual}` and output `{score, reason}` |

Scores per case: precision, recall and F1 per collection, field accuracy for matched items, and pass/fail for fields
outside collections. Run-level: the means, plus tokens, tool calls, duration and failures.

```yaml
scoring:
  collections:
    diagnoses:
      match: [code]
      compare: { code_system: exact, evidence_page: exact, label: normalised }
  fields:
    summary: { comparator: judge, rubric: "Does it state the presentation and outcome?" }
```

## Eval runs

- Choose: the agent draft (snapshot) or a version; one eval set; memory mode `off` (default) or `frozen` with a chosen
  scope snapshot.
- The worker runs every case as a run in mode `eval` (concurrency configurable), then scores them.
- Results: per case (score, diff, link to the run's trace) and per run (summary metrics). Eval runs never write memory.
- **Compare:** any two eval runs on the same set, side by side: score deltas per case, cases that flipped, token and
  duration deltas.

## The publish gate

```yaml
eval_gate:
  eval_set: diagnosis-golden
  min: { f1.diagnoses: 0.85 }
  no_worse_than_published: true     # compared to the latest published version on the same set
```

Publishing a draft needs an eval run on the draft whose `definition_hash` equals the draft's current hash and which
meets `eval_gate`. If the agent has no gate configured, publishing asks for explicit confirmation and records that it
was published ungated.

## Memory on vs off

The improvement claim is measured by running the same eval set on the same version twice: memory `off`, and memory
`frozen` with an application's scope snapshot. The difference is reported per metric.
