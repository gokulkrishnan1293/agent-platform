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
- Results: per case (score, diff, link to the run's trace) and per run (summary metrics). Eval runs never write
  memory: `remember` is not offered, and with memory `frozen` `recall_memory` searches only the snapshot
  ([06-memory.md](06-memory.md#memory-tools-during-a-task)).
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

## Rules the engine follows

These settle what the sections above leave open. They are built in slice 5.

**Metric names.** `f1.<collection>`, `precision.<collection>`, `recall.<collection>`, `accuracy.<collection>`
(compared fields of matched items), `field.<path>` (a field outside collections, 0 to 1), and `score`: the mean of
every `f1.*` and `field.*` value in the case. A run's summary holds the mean of each metric over its cases, plus
`pass_rate`, `failures` (case runs that did not succeed), `tokens`, `tool_calls` and `duration_ms` (means per case).
A case whose run failed scores 0 on every metric its expected output would have produced.

**Defaults when scoring is silent.** A collection declared in the output schema (`x-item-collections`) but missing
from `scoring.collections` matches on whole items (every field of the expected item must be equal). A top-level
expected key that is neither a collection nor in `scoring.fields` is compared `exact`. Keys missing from `expected` are
not scored, which is what makes a partial expected output work.

**Comparators.** Each returns a score from 0 to 1 and a reason. `exact` and `normalised` compare JSON values (strings
folded for case, whitespace and punctuation by `normalised`); `set` compares arrays as multisets (Jaccard); `number`
passes within `abs_tolerance` or `rel_tolerance` (exact when neither is set). `judge` asks the agent's own model with the
rubric, through the LiteLLM proxy like every model call; with `LLM_MODE=fake` it scores 1 only for equal values.
`tool:<name>@<major>` calls the newest present version of that tool with `{expected, actual}`.
A difference is anything that scores below 1; it is listed in the case's diff with the reason. A case **passes** when
its diff is empty.

**Pairing.** Items pair when all their `match` fields are equal; duplicates pair in order. Unpaired expected items
are missed (recall), unpaired actual items are extra (precision). An empty expected and actual collection scores 1.

**Validating cases.** A case's input must be valid against the agent draft's `input_schema`. Its expected output is
checked against `output_schema` with every `required` list removed, so partial answers are accepted. A JSONL upload is
added in full or not at all; a refusal lists the problems by line number. Each line is `{input, expected, tags?}`.

**Case identity.** A case keeps its id across revisions. The table key is (`id`, `revision`); editing inserts the next
revision and archiving stamps `archived_at` on the case. An eval run uses the latest revision of every case that is not
archived when it starts.

**Execution.** `POST /eval-runs` snapshots the draft (or names a version) and creates one run in mode `eval` per case,
all `queued`. Only `concurrency` of them (default 4, set per request) have a run job at a time. When a case run
finishes, the worker queues an `eval` job in the same transaction. That job scores the case, writes its
`eval_results` row and gives the next waiting case its run job. The last one writes the summary and marks the eval run
`succeeded`. With memory `frozen` the eval run snapshots the scope when it starts
([06-memory.md](06-memory.md#frozen-snapshots)); in slice 6 the only scope is the agent's playground. The gate counts
only eval runs with memory `off`.

**The gate in detail.** The gating eval run is the newest succeeded eval run on the gate's eval set whose
`definition_hash` equals the draft's. Each `min` entry must be met. `no_worse_than_published` compares the same
metrics (or `score` when `min` is empty) with the newest succeeded eval run of the latest published version on that
set; it passes when there is none. When there is no gate, publish needs `ungated: true` in the request. An ungated
version stores no `gate_eval_run_id`. A gated one stores the run it passed on.

## Memory on vs off

The improvement claim is measured by running the same eval set on the same version twice: memory `off`, and memory
`frozen` with a scope snapshot (the playground's, or an application's). The difference is reported per
metric.
