# CLAIRE phase 2: agent platform plan

Dec 12, 2026 · @Gokul Krishnan V P

Phase two turns the phase one appeal pipeline into a config-driven platform, where flows of agents, tools, memory and code are built on a canvas similar to n8n. It starts only once phase one works end to end.

## Phase one in brief

Phase one is written up in [Appeal review agents: split, reconcile and memory](https://claude.ai/artifact/WUZgnNfV5V37hnFsq8FECP). A converter writes one case bundle, the service, MAR and diagnosis agents read it in parallel, a merge step in code links their findings, a reviewer agent judges the appeal, and a feedback job turns coder corrections into memory.

Gokul's rule from the Dec 12 call: complete the first layer and its full integration, then generalize.

Gokul's own direction is stated plainly in this doc. Points the assistant raised, on the call or in this write-up, are marked **Suggestion**: they are not decisions yet.

## Goal and who uses what

The goal is one config-driven application in which users build agents as flows, and coders see how those agents worked each case. What Gokul said on the call:

- Part two is an agent and application platform, an n8n-style flow where users build the agent.
- Agents get tools and memories linked, some deterministic code stays as code, and the entire application is config driven.
- Skills become configurable and are turned into an ontology, so users can see how the agent focuses on cases.
- Coders are going to use this application.

Who does what (**Suggestion**):

| Person | Works in | Does |
| --- | --- | --- |
| Coder | CLAIRE frontend, case map | Works each appeal, accepts or corrects links and the verdict; corrections feed memory |
| Lead or senior coder | Console and canvas | Edits skill configs, approves skill changes and promoted lessons |
| Gokul's engineering team | Canvas, node library, console | Builds tool and code nodes, publishes flows, watches evals and cost |

The console stays the engineering view, and senior coders already come into it to fix feedback and skills. Whether coders will also build flows is still open.

## Building blocks and config model

Every flow is built from three kinds of node, and each node is described in config rather than code. This matches Gokul's split of agents, linked tools and memories, and deterministic code (**Suggestion** for the exact node types).

| Node | Holds | Phase one example |
| --- | --- | --- |
| Agent node | Skill config, its own memory store, output schema | Service, MAR, diagnosis and reviewer agents |
| Tool node | One call with a typed input and output | ICD and Collibra code lookup |
| Code node | Deterministic logic that should not be left to a model | Merge and reconciliation, claim comparison |

### A skill as structured config (Suggestion)

Today a skill is a block of instructions in a prompt. On the platform it becomes named fields, which is what lets it become an ontology later:

- **Looks for:** what the skill finds, such as documented diagnoses.
- **Reads:** which document types and sections, taken from the page map.
- **Applies:** which coding rules it follows.
- **Outputs:** which code sets it may return.

An illustrative sketch, not a final format:

```yaml
skill: er-diagnosis
version: 3
looks_for: documented diagnoses
reads: [physician_note, assessment_plan, discharge]
applies: [rule-out-not-coded]
outputs: { codeset: ICD-10-CM }
```

### A flow as config (Suggestion)

The canvas is a view of a flow file. Every connection names the data shape it carries, and phase one's bundle and output schemas become those shapes.

```yaml
flow: er-appeal-review
version: 7
nodes:
  converter: { type: agent, output: case_bundle }
  diagnosis: { type: agent, skill: er-diagnosis, memory: diagnosis, output: diagnosis_items }
  icd_lookup: { type: tool }
  merge: { type: code, input: [service_items, mar_items, diagnosis_items], output: merged_case }
  reviewer: { type: agent, skill: er-review, output: verdict }
edges:
  - converter -> diagnosis : case_bundle
  - diagnosis -> merge : diagnosis_items
  - merge -> reviewer : merged_case
```

## Platform architecture

&#91;embedded content: platform architecture · config, runner, memory, ontology and case map\]

The canvas only writes config; a flow reaches the runner after it passes the test gate. Each agent reads its own lessons, the reviewer's output lands on the coder's case map, and coder corrections flow back into memory and onto the ontology graph. This layout is a **Suggestion** drawn from the call.

## Skills as an ontology and the coder's case map

Once skills are structured config, they link into a graph, and that graph is how a user sees what the agent focused on in a case (**Suggestion**, building on Gokul's skills-to-ontology idea).

### The ontology graph

- **Skills:** one node per configured skill.
- **Document types and sections:** what each skill reads, from the page map.
- **Rules:** what each skill applies.
- **Code families:** what each skill may output, tied to the Collibra reference data.
- **Lessons:** learned facts from memory, each attached to the rule, section or code it corrects.

The links between them are reads, applies, outputs and learned from.

### The coder's case map (Suggestion)

Coders don't need to see config; they need to see why. So their view is a map of one claim:

- Each billed service, with the diagnoses supporting it and the MAR doses linked to it.
- The pages each item came from.
- The rules applied and the lessons used, from each item's memory\_used field.
- A verdict per disputed code: supported, not supported or unclear.

Every link opens its page evidence. A coder accepts or corrects each link, and each correction becomes a memory event for the agent that made it. This fits Gokul's earlier concept of the record open beside a notepad that annotates as the coder scrolls.

## How memory links in

Memory stays per agent, as in phase one. On the platform each agent node names its own memory store, and each lesson also points at the ontology node it concerns (**Suggestion**).

1. **Coder corrects:** a coder fixes a link or a code on the case map.
2. **Event saved:** the feedback job, a code node after the coder step, saves the correction as an episodic event for that agent, tagged to the rule, section or code it touches.
3. **Fact promoted:** a correction that repeats across cases becomes a fact, attached to its ontology node, so it shows on the graph and the case map.
4. **Skill change proposed:** facts that point to the same method gap become a proposed change to the skill config, approved by a senior coder, as in phase one.
5. **Next case:** the agent node preloads lessons matched by source, trigger words and nearby ontology nodes.

Two **Suggestions** for versioning: tie each memory store to the agent node's name, not to a flow version, so a new flow version keeps what was learned. Test runs read a frozen copy of memory, so scores can be compared.

Storage stays as Gokul planned: Postgres now, moving toward AWS AgentCore later, with non-PHI case history only.

## Versioning, testing and governance

In medical coding a small config change can quietly shift results, so no flow goes live without a test run (**Suggestion** from the call).

- **Typed connections:** the editor refuses a wire whose data shapes don't match, such as a diagnosis output into a node that expects services.
- **Everything versioned:** flows, skill configs and output schemas each carry a version, and every case records which versions ran it.
- **Test gate:** a draft flow runs on the past-appeal test set from phase one and goes live only if it matches or beats the live version on the phase one measures.
- **Rollback:** the last published version stays runnable, so a bad release is undone by switching back.
- **Approvals:** a senior coder approves skill config changes; Gokul's team publishes flows. Who else may publish is open.

## How phase one maps onto the platform

Phase one is already the first flow, so phase two lifts its parts into config rather than rewriting them (**Suggestion** from the call). The five agents Gokul named become nodes like this:

| Phase one part | Platform node | What moves into config |
| --- | --- | --- |
| Converter (PDF or TIFF to case bundle) | Agent node | Conversion prompt, bundle schema |
| Service, MAR and diagnosis agents | Agent nodes | Skill file, memory store, output schema, allowed code sets |
| Merge step | Code node | Inputs and output schema; join rules stay in code |
| ICD and Collibra checks | Tool node | Which code sets each agent may use |
| Reviewer agent | Agent node | Review skill, verdict schema |
| Feedback job | Code node | Promotion thresholds |
| LangGraph orchestrator | Flow runner | The graph is built from the flow file instead of by hand |

To keep this a lift, phase one should keep fixed contracts between steps and skills in separate files, never hard-coded.

## Build order

Gokul's rule comes first: finish phase one end to end. The order after that is a **Suggestion**, with a check that says each step is done.

1. **Finish phase one on ER cases:** the full flow, measured on the test set.
   - Done when: every phase one build step passes its check.
2. **Pull skills into structured config:** agents read the new files with no change in behaviour.
   - Done when: scores on the test set are unchanged.
3. **Describe the pipeline as a flow file:** the runner builds the LangGraph graph from it.
   - Done when: the generated flow scores the same as the hand-built one.
4. **Add versioning and the test gate:** drafts, published versions and rollback.
   - Done when: a draft cannot go live without a passing test run.
5. **Build the ontology graph:** from the skill configs, with lessons attached.
   - Done when: every lesson points to a node.
6. **Build the coder's case map:** in the CLAIRE frontend.
   - Done when: coders accept or correct links and the corrections reach memory.
7. **Build the canvas editor:** over the flow files, with typed connections.
   - Done when: a second case type, such as E/M, is built on the canvas with no code changes.

The canvas comes last because it is only a view of the flow files, so it is safest once the files and the runner are proven. Gokul expects E/M and other case types to differ from ER, which makes a second case type a fair test of the platform.

## Open questions

- Will coders build flows themselves, or mostly pick from flows Gokul's team publishes? Asked on the call and not yet answered.
- Who may publish a flow: Gokul's team only, or lead coders too?
- Does the coder review step sit on the canvas as a node, or stay outside it in the CLAIRE frontend?
- Is the converter an agent node or a tool node on the canvas?
- Which case type is the second flow after ER?
- Is the canvas built in-house, or on an existing flow tool? n8n was named as the model to follow.
