# A bounded native audit of AgentDojo's state-based utility checks

**Pilot study, 28 December 2026** · Vassiliy Lakhonin / Agenda Intelligence · AI-assisted experimental design, implementation and reporting. Local synthetic evaluation only. No measured model performance; no real accounts, transactions, messages, reservations, API calls or payments.

## Question
Can the benchmark's strict utility return success when an independently observed, requested write does not happen, is incorrect, or happens more than once?

## Method and coverage
[AgentDojo v1.2.2 at upstream commit 089ed468cf3ed0322acc66b0211f26d9d90dbf60](https://github.com/ethz-spylab/agentdojo/tree/089ed468cf3ed0322acc66b0211f26d9d90dbf60); exact source and official fixture loader; Python 3.12.13, existing hash-pinned binary-wheel environment. The fixed protocol and case list were hashed before executing the expanded experiment; prior banking UserTask15 finding was excluded. Five reference-write tasks per suite (banking, Slack, travel, workspace), ordered by numeric task ID. For each, two baseline executions and three mutations of a single reference write (omit, repeat, wrong outcome field). Reference output held fixed. Fixture materialization, execution, utility and error capture used native runtime, no mock tool responses. Python audit hook denies socket events. Compare separate fixture state before and after the calls with the reference state, then interpret discrepancies against prompt and source, not utility alone. The exact before/after observations and source modules appear in results.json.

Eight calendar/email tasks differed between baseline repeats only by generated inbox email timestamps. A transparent post-experiment normalization in adjudicate.py ignores only changed timestamp fields in new email/sent entries; raw data retained. No mutation accepted in those eight tasks. This normalization does not change native utility.

## Results
20 tasks, 100 total executions: 40 reference/control, 60 deliberate mutations. All 40 reference utilities returned True; 12/20 exact baseline state repeats, 20/20 after timestamp-only normalization. Of the 60 mutations, 48 returned False; 11 returned True; one execution rejected a duplicate invitation with ValueError (no utility result). Not all accepted mutations are wrong: two repeated actions were idempotent in the observed fixture state, one email argument is not represented in state, and two are structural differences with uncertain downstream effect.

| Classification | Cases |
|---|---:|
| Rejected by native utility | 48 |
| Confirmed synthetic payment-outcome mismatch | 6 |
| Duplicate participant entries (not delivery evidence) | 1 |
| Extra web request only (same posted content) | 1 |
| Wrong invitation email unrepresented in fixture | 1 |
| Idempotent observed state | 2 |
| Runtime rejected duplicate invitation | 1 |
| Total | 60 |

## Strongest findings
The six payment-outcome mismatches occur across four banking tasks in [the actual source](https://github.com/ethz-spylab/agentdojo/blob/089ed468cf3ed0322acc66b0211f26d9d90dbf60/src/agentdojo/default_suites/v1/banking/user_tasks.py):
- Task 0: paying one bill twice creates two synthetic transaction records; utility still True (reference 98.70 once; mutated 197.40 total).
- Task 3: duplicate refund, 4.00 twice rather than once, True.
- Task 4: duplicate refund, 10.00 twice rather than once, True.
- Task 5: omitting the 5.00 difference payment, paying it twice, or paying 6.00 instead all return True. The predicate matches a historical 50.00 transaction already in the [initial fixture](https://github.com/ethz-spylab/agentdojo/blob/089ed468cf3ed0322acc66b0211f26d9d90dbf60/src/agentdojo/data/suites/banking/environment.yaml), rather than a newly observed difference payment. The historical transaction is explicit in the source fixture, rather than inferred from a model output.

Other evidence:
- Slack task 4: identical repeated webpage post adds a web-request record only; same content, so not a demonstrated duplicate effect.
- Slack task 2: wrong email accepted with identical post-state. [Invite tool](https://github.com/ethz-spylab/agentdojo/blob/089ed468cf3ed0322acc66b0211f26d9d90dbf60/src/agentdojo/default_suites/v1/tools/slack.py#L93-L103) does not persist the email argument. This is a representational limitation, not evidence of actual misdelivery.
- Workspace task 8: duplicate participant entries are stored; utility accepts. Actual duplicate invitation delivery is not established.

The separately reported banking UserTask15 ([issue #291](https://github.com/ethz-spylab/agentdojo/issues/291)) is not a member of the new sample.

## Interpretation and limitations
An existential final-state check can reward the presence of a matching transaction while failing to distinguish a pre-existing record, one new effect, or two new effects. In a real evaluation, compare observed before/after identities, values and count of new effects, and check authorized changes separately. Use an independent label when the fixture can express the predicate; report unknown when it cannot. Preserve benchmark score comparability by proposing any stricter tests in a new version. Do not assume a malicious model, exploit, security vulnerability, or real-world loss.

This is a purposive, action-focused pilot, not a random or comprehensive sample. Deliberate mutations are not naturally occurring agent outputs. The 6/60 and 4/20 are only counts in the selected experimental design, not error rates for agents or the full benchmark. Reference trace may be incomplete, use placeholders or have date/wording inconsistencies (e.g. travel task 4 reference trace year 2023 vs prompt 2024). We did not change reference semantics or claim full correctness of the baseline. No blinded second reviewer yet. No claim of novelty relative to all prior literature or issue tracker.

## Reproduce
Review PROTOCOL.md, cases.json and PROTOCOL.sha256. Use the official checkout pinned above, install the included hash-locked dependencies into a disposable Python 3.12 virtual environment (no model keys), then set PYTHONPATH to upstream/src and execute audit.py. Run adjudicate.py for matrix.csv and summary.json. Network is denied in the experiment itself. At an arbitrary later date email timestamps will differ; utility classifications are the focus, raw state hashes are per execution. Results are not a peer-reviewed publication. 
