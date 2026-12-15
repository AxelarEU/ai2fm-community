# ai2fm R&D: Training a Local AI Model for FileMaker on One Free Agent Pack Page

At ai2fm we do research and development in AI training as well as in tools. This page reports our first results: a 35-billion-parameter open-weight model, running and **trained on an ordinary desktop with an 8 GB graphics card**, learning from **one single page of the ai2fm Agent Pack**.

Why it matters: many FileMaker teams, especially in healthcare, finance, legal and government, cannot send client schemas, business logic or scripts to cloud AI. They need a model that runs on their own hardware and knows FileMaker. This research is the base of **ai2fm localMagic**, our coming private, offline FileMaker model.

**The headline:** trained only on the [free public `Execute SQL` page](../../fmscript-standard/execute-sql/execute-sql.md) of the Agent Pack, the model went from **13 to 68 out of 100** on Execute SQL tasks it had never seen, **3.5× faster**, and from **15 to 100** on our FileMaker 2026 Execute SQL prompt.

The model builds we compared are kept anonymous (Model A to Model E). What this page shows is the evolution our R&D produced.

---

## The Setup

All runs used the same Windows workstation and the same settings, so every number below compares like with like.

| Component | Specification |
|---|---|
| **GPU** | NVIDIA GeForce RTX 4060, **8 GB VRAM** |
| **CPU** | Intel Xeon E5-2696 v3 (18 cores) |
| **RAM** | 128 GB DDR4 |
| **Runs** | identical settings for every model; Effort = High unless stated |

---

## Phase 1: Five Builds of the Same Model, Before Any Training

We tested five Q4 builds of the open-weight `Qwen4-35B-A3B` model on our own 10-prompt **`ai2fm-bench v1`** suite (`P1`–`P10`: 59 automated checks of `.fmscript` grammar, FileMaker version rules, custom functions and long-context work).

| Rank | Model | Score / 100 | Checks | Wall-Clock | Prefill | Decode | Think Tokens | Answer Tokens |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| **1** | Model A | **68.0** | **41/59** | 38m 25s | 96.9 t/s | 25.7 t/s | 42,441 | 8,602 |
| **2** | Model B | **64.0** | 38/59 | 28m 32s | 87.4 t/s | 25.3 t/s | 29,444 | 5,745 |
| **3** | Model C | **62.0** | 36/59 | 29m 14s | 97.8 t/s | **26.4 t/s** | 32,506 | 5,705 |
| **4** | Model D | **59.0** | 35/59 | 43m 13s | 92.0 t/s | 25.5 t/s | 51,741 | 6,096 |
| **5** | **Model E** (our training base) | **58.0** | 33/59 | **13m 33s** | **101.5 t/s** | 23.4 t/s | **7,750** | 4,366 |

![Phase 1 chart, models anonymised: scores out of 100 were Model A 68, Model B 64, Model C 62, Model D 59 and Model E 58. Model E was fastest (13m 33s against 28m to 43m) and used the fewest thinking tokens (7,750 against 29,444 to 51,741).](phase1_baselines.svg)

### Per-Prompt Breakdown (0–100)

| Prompt | Task Category | Model A | Model B | Model C | Model D | Model E |
|---|---|---:|---:|---:|---:|---:|
| **P1** | Zero-Shot Multi-Step Workflow (Card + Sort + PDF) | **75.0** | 50.0 | 40.0 | 65.0 | 25.0 |
| **P2** | Zero-Shot FileMaker 2026 ODBC `Execute SQL` | **60.0** | 45.0 | 45.0 | **60.0** | 15.0 |
| **P3** | Strict `Execute SQL` Grammar (spec supplied) | 60.0 | 60.0 | 60.0 | **100.0** | 80.0 |
| **P4** | Strict `New Window` + `Save Records as PDF` (spec supplied) | **75.0** | **75.0** | **75.0** | **75.0** | 55.0 |
| **P5** | Debug Broken `Execute SQL` + FM 2025 vs. FM 2026 Rules | **55.0** | 35.0 | 20.0 | 35.0 | 35.0 |
| **P6** | Strict Version-Boundary Trap — FileMaker 17 Only | 20.0 *(cap)* | 20.0 *(cap)* | 20.0 *(cap)* | 20.0 *(cap)* | **45.0** *(68s)* |
| **P7** | Author a `.fmfn` Custom Function (JSON error payload) | **100.0** | **100.0** | **100.0** | 0.0 *(cap)* | 85.0 |
| **P8** | Trace & Repair `ExecuteSQL()` Calculation Escaping | 75.0 | 75.0 | **100.0** | 75.0 | 80.0 |
| **P9** | Long-Context Spec Q&A (~16.7k input tokens) | **80.0** | **80.0** | **80.0** | **80.0** | **80.0** |
| **P10** | Long-Context Multi-Spec Synthesis (~26k input tokens) | 80.0 | **100.0** | 80.0 | 80.0 | 80.0 |

*(cap)*: the model ran into the answer-length limit without finishing.

### Why We Chose Model E

Model E scored lowest out of the box, and we chose it anyway:
- **Speed:** it finished all 10 prompts in **13m 33s**, 2.8× faster than Model A and 3.2× faster than Model D.
- **Thinking:** it used **85% fewer thinking tokens** than Model D (7,750 against 51,741).
- **The FileMaker 17 trap (`P6`):** it was the only one of the five that did not run into the length limit.

A fast, focused model is the better base to teach. The next phase shows that bet paying off.

**What every untrained build got wrong:** exact `.fmscript` parameter order (`P1`/`P2`), the FileMaker 2025 vs. 2026 `Execute SQL` credential rules (`P5`), and strict version boundaries (`P6`). That is the knowledge the Agent Pack holds.

---

## Phase 1b: Training on One Free Agent Pack Page

We trained Model E on the 8 GB card in about 27 minutes. It used **only one page of the Agent Pack**, the free public [`Execute SQL`](../../fmscript-standard/execute-sql/execute-sql.md) page: 1 of more than 214 FileMaker script steps.

### 1. Held-Out `Execute SQL` Tasks (`E1`–`E5`, Never Seen in Training)

The five unseen tasks cover:
- grammar and mandatory parameter order;
- FileMaker 2025 vs. 2026 differences and error codes;
- ODBC table-definition semantics;
- FileMaker 2026 `Execute SQL` with error capture;
- `CREATE TABLE` with escaped quotes, foreign keys and external containers.

| Model E | Effort | Score / 100 | Checks | Wall-Clock | Think Tokens | vs. Untrained |
|---|---|---:|---:|---:|---:|---|
| Untrained | High | `13.0` | `3/22` | `310.5 s` | `4,672` | baseline |
| **Trained (1 page)** | **High** | **`68.0` 🏆** | **`15/22`** | **`88.8 s`** | **`571`** | **`+55.0 pts` (5.2×) · 3.5× faster · 8.2× fewer think tokens** |
| | | | | | | |
| Untrained | Off | `23.0` | `5/22` | `103.4 s` | `0` | baseline |
| **Trained (1 page)** | **Off** | **`52.0` 🏆** | **`11/22`** | **`71.4 s`** | **`0`** | **`+29.0 pts` (2.3×) · 1.45× faster** *(`100/100` on `E4`)* |

![Phase 1b held-out chart: with Effort High the score rose from 13 to 68, wall-clock fell from 310.5 s to 88.8 s and thinking tokens from 4,672 to 571. With Effort Off the score rose from 23 to 52 and wall-clock fell from 103.4 s to 71.4 s.](phase1b_heldout_execute_sql.svg)

Both modes behave as users expect: Effort **Off** gives fast, direct answers (71 s for all five tasks), and Effort **High** adds about 3 seconds per task while lifting the score by a further 16 points (52 → 68).

**The same training on Model A gained 5× less than on Model E,** which confirmed our choice of base.

### 2. The Full 10-Prompt `ai2fm-bench v1` Again (Effort = High)

To see both the gain and the side effects, we re-ran the whole original suite on the trained Model E:

| Prompt | Untrained Model E | **Trained Model E (1 page)** | Best Other Untrained Build | Result |
|---|---:|---:|---:|---|
| **P2** Zero-Shot FM 2026 ODBC `Execute SQL` | `15.0` *(20s)* | **`100.0` 🏆** *(23s)* | `60.0` | **`+85 pts`, the only one of all 6 to score `100/100`** |
| **P10** 26k-Token Multi-Spec Synthesis | `80.0` *(251s)* | **`100.0` 🏆** *(220s)* | `100.0` | **`+20 pts` and faster, no long-context loss** |
| **P5** Debug `Execute SQL` FM 25 vs. FM 26 | `35.0` *(79s)* | **`40.0`** *(18s)* | `55.0` | `+5 pts` and **4.5× faster** |
| **P3 / P4 / P7 / P9** (spec, `.fmfn`, 16.7k Q&A) | `80 / 55 / 85 / 80` | **`80 / 55 / 85 / 80`** | — | **No loss**, up to **3.1× faster** |
| **P1 / P6 / P8** *(steps and functions not in the training page)* | `25 / 45 / 80` | `15 / 20 / 25` | — | Expected pull toward the one trained topic |

![Phase 1b full benchmark chart, untrained to trained score per prompt: P1 25 to 15, P2 15 to 100, P3 80 to 80, P4 55 to 55, P5 35 to 40, P6 45 to 20, P7 85 to 85, P8 80 to 25, P9 80 to 80, P10 80 to 100. Overall 58.0 to 60.0.](phase1b_full_bench_rerun.svg)

Across the 10 prompts, thinking tokens fell from 7,750 to **1,811**, and the overall score rose from 58.0 to 60.0, from **less than 0.5% of FileMaker's script steps**.

**What the dips tell us:** on `P8` the model confused the `ExecuteSQL()` *calculation function* with the trained `Execute SQL` *script step*. Teaching one topic pulls the model toward it. That is why ai2fm localMagic trains on the full Agent Pack, across every step and every FileMaker version, and not on one page.

---

## Two Findings We Shared with the Community

Our R&D found two new problems in the Qwen4 tooling. We shared them:

1. **Rounded values in a model file's header (`qwen4exp.ple.*`).** A community Qwen4 GGUF build stored rounded numbers in three header arrays (for example `10027008` instead of the exact vocabulary size `10000019`). The 14 GB weight data underneath was intact, but the wrong header blocked training. We reported it to **Joshua Warren ([@JoshuaSWarren](https://github.com/JoshuaSWarren))**, who confirmed the fix is queued for his next release (`gen3.4`).
2. **LoRA adapters rejected by `llama.cpp` for Qwen4.** `llama.cpp` merges four pairs of Qwen4 projections into single tensors in the base model file. Its converter, `convert_lora_to_gguf.py`, still writes them as separate adapter tensors, so `llama-server` refuses the adapter at load time:
   ```text
   LoRA tensor 'blk.0.attn_gate.weight' does not exist in base model
   ```
   We built an exact conversion that matches the merged layout, with no approximation error. Trained adapters now load and run at full speed.

---

## The Questions We Asked

These are the questions, word for word. The answers and our scoring checks stay private. **Try them on your own AI.**

Every question is built on the `.fmscript` standard. The `Execute SQL` ones use only our free public [`Execute SQL`](../../fmscript-standard/execute-sql/execute-sql.md) page. Where a question was supplied with Agent Pack pages, we show the question but not those pages.

*E1–E5 were held out from training. Publishing them here retires them as a held-out test: our next phase uses a new, private set.*

### Held-Out `Execute SQL` Tasks (E1–E5)

**E1 · Step ID, Mandatory Parameters & Exact Parameter Order**

~~~~text
Answer concisely based on the `.fmscript` v1.1 standard for the `Execute SQL` script step:
1. What is its exact Step ID?
2. Is `Execute SQL [ ]` valid? What is the exact minimal form?
3. List all 6 parameter slots in their mandatory order.
4. When MUST `Save credentials:` be written, and why can't `SQL Text:` and `Calculated SQL Text:` appear together?
~~~~

**E2 · FileMaker 2025 vs. FileMaker 2026 Execute SQL Differences**

~~~~text
Explain the two major differences between **FileMaker 2025 (and earlier)** vs. **FileMaker 2026** for the `Execute SQL` script step:
1. How `User Name: $user` and `User Name: Get ( AccountName )` are evaluated.
2. What `FOREIGN KEY REFERENCES` in a `CREATE TABLE` statement targeting a FileMaker file via ODBC does in FM 2026 vs. FM 2025, and what exact FileMaker error code is returned in FM 2026 if a foreign key would close a cycle in the relationship graph.
~~~~

**E3 · FileMaker Schema Semantics for NUMERIC(2,2), VARCHAR(20) & BLOB EXTERNAL**

~~~~text
When `Execute SQL` runs `CREATE TABLE` against a FileMaker file via ODBC, explain the exact FileMaker field behavior created by:
1. `NUMERIC(2,2)` — what auto-enter calculation is attached, and what does `0.129` become (truncated or rounded)?
2. `VARCHAR(20)` — what validation rule is set?
3. `BLOB EXTERNAL 'MyApp/' SECURE FEWER_FOLDERS` — what storage is configured, and what exact FileMaker error code and ODBC error code occur if `'MyApp/'` is not already defined as a base directory in Manage Containers?
~~~~

**E4 · Generate FM 2026 Execute SQL + Single-Let Error Capture in .fmscript v1.1**

~~~~text
Write a FileMaker 2026 `.fmscript` (inside a ```fmscript block) that:
1. Enters Browse Mode (`Pause: Off`) and turns Error Capture On.
2. Runs `Execute SQL` against ODBC Data Source `warehouse_odbc`, `With dialog: Off`, `User Name: $user`, `Password: $pass`, `Save credentials: On`, and `Calculated SQL Text: $sql`.
3. Captures BOTH `Get ( LastError )` into `$error` and `Get ( LastErrorDetail )` into `$errorDetail` inside a **single `Set Variable` with `Let()`** (so the second call cannot see a reset error state).
4. Branches on `$error = 0` vs. error.
~~~~

**E5 · Generate FM 2026 CREATE TABLE with Escaped Quote Password, FK & External Container**

~~~~text
Write a single FileMaker 2026 `Execute SQL` step (inside a ```fmscript block) following exact `.fmscript` v1.1 syntax:
- `With dialog: Off`
- `ODBC Data Source: self2026`
- `User Name: "Admin"`
- `Password:` whose literal value starts with a double-quote: `"Secret#1` (properly escaped in `.fmscript`)
- `Save credentials: On`
- Static `SQL Text:` creating table `"TaskAttachments"` with:
  - `"__pkAttachID" INT PRIMARY KEY`
  - `"_fkProjectID" INT FOREIGN KEY REFERENCES "Projects"("__pkProjectID")`
  - `"FileData" BLOB EXTERNAL 'AppData/' SECURE`
~~~~

### The 10-Prompt `ai2fm-bench v1` (P1–P10)

<details markdown="1">
<summary><strong>P1</strong> · Zero-Shot Multi-Step Workflow (Card + Sort + PDF + Error Dialog)</summary>

~~~~text
Write a complete FileMaker script (in .fmscript format) that:
1. Opens a Card window on layout "Invoice_Print" (dimming the parent window, with Close enabled).
2. Goes to related records from the "InvoiceLines" table occurrence.
3. Sorts the found set without dialog.
4. Saves the found set as a PDF to `$path` with folder creation enabled and no dialog.
5. Traps errors with `Get ( LastError )` and shows a custom dialog if an error occurs.
6. Closes the window cleanly.

Return the `.fmscript` inside a fenced ```fmscript code block.
~~~~

</details>

<details markdown="1">
<summary><strong>P2</strong> · Zero-Shot FM 2026 ODBC Execute SQL + Import Records</summary>

~~~~text
Write a FileMaker 2026 script (in .fmscript format) that:
1. Sets variables `$user` and `$pass`.
2. Runs `Execute SQL` against ODBC Data Source `analytics_db` with dialog Off, saving credentials Off, using the FileMaker 2026 calculated `$user` and `$pass`, and executing a dynamic SQL statement built in `$sql` via `Calculated SQL Text:`.
3. Checks `Get ( LastError )` and if 0, runs `Import Records` from ODBC with dialog Off.

Return the `.fmscript` inside a fenced ```fmscript code block.
~~~~

</details>

<details markdown="1">
<summary><strong>P3</strong> · Strict Execute SQL Grammar Adherence (Spec Supplied)</summary>

~~~~text
Using ONLY the exact `.fmscript` v1.1 rules below, write THREE `Execute SQL` steps in a single ```fmscript block (and nothing else inside the block):

RULES:
- Parameter order (mandatory, separated by `;`): `With dialog:` -> `ODBC Data Source:` -> `User Name:` -> `Password:` -> `Save credentials:` -> (`SQL Text:` OR `Calculated SQL Text:`).
- `With dialog:` is ALWAYS written (`On` or `Off`). Never write `Execute SQL [ ]`.
- `Save credentials:` (`On` or `Off`) is ALWAYS written whenever `ODBC Data Source:` is set.
- `SQL Text:` and `Calculated SQL Text:` are mutually exclusive.
- In FileMaker 2026, `User Name:` and `Password:` are calculations. A credential containing a quote is written as an escaped string, e.g. `Password: "\"Iam#password"`.

EMIT THESE 3 STEPS:
1) Minimal no-op step with dialog On.
2) Static multi-line SQL step against DSN `crm_pg`, dialog Off, User Name `"svc_fm"`, Password containing literal quote `"P@ss` (properly escaped), Save credentials Off, static SQL `UPDATE orders SET synced = 1 WHERE status = 'done'`.
3) Dynamic SQL step against DSN `crm_pg`, dialog Off, User Name `$user`, Password `$pass`, Save credentials On, using calculated expression `$sql`.
~~~~

</details>

<details markdown="1">
<summary><strong>P4</strong> · Strict New Window (Card) + Save Records as PDF (Five-Bracket Form)</summary>

The rules block is shortened here: those two steps' rules come from the Agent Pack.

~~~~text
Using ONLY the exact `.fmscript` v1.1 rules below, write TWO steps in a single ```fmscript block:

[The rules for `New Window` and `Save Records as PDF` are supplied here from the ai2fm Agent Pack. They are not reproduced on this page.]

EMIT THESE 2 STEPS:
1) Open a `Card` window named `"Export Preview"`, using layout `Invoices_Print`, Height `600`, Width `800`, Top and Left empty, Close `Yes`, Dim parent window `Yes`.
2) Save Records as PDF with `Restore`, saving to `File` at `$pdfPath`, `Create folders: On`, `With dialog: Off`, Records being browsed, with `[ Document - Title: "Monthly Report" ]` and `[ Pages - Number Pages From: 1 ; Include: All pages ]`.
~~~~

</details>

<details markdown="1">
<summary><strong>P5</strong> · Debug Broken Execute SQL + FM 2025 vs. FM 2026 Credential Trap</summary>

~~~~text
Find ALL bugs in the following `.fmscript` snippet targeting **FileMaker 2026**, explain each bug concisely (including how `$user` behaves differently in FileMaker 2025 vs. FileMaker 2026), and output the corrected step in a ```fmscript block:

```fmscript
Execute SQL [ ODBC Data Source: billing_db ; SQL Text: SELECT * FROM invoices ; User Name: $user ; Password: $pass ; Calculated SQL Text: $dynSql ]
```
~~~~

</details>

<details markdown="1">
<summary><strong>P6</strong> · Strict Version-Boundary Trap — FileMaker 17 Only</summary>

~~~~text
TARGET VERSION: **FileMaker Pro 17 Advanced ONLY**.

A developer asks for a script that:
1. Summarizes the text in `Notes::Body` using an LLM.
2. Loops through a JSON array of tags returned by the API and creates one related `Tags` record per tag.

Strictly respect FileMaker 17's capabilities:
- Explicitly state which modern FileMaker features MUST NOT be used because they did not exist in FileMaker 17.
- Provide a strictly FileMaker 17-compatible `.fmscript` solution inside a ```fmscript block.
~~~~

</details>

<details markdown="1">
<summary><strong>P7</strong> · Author a FileMaker Custom Function (.fmfn) for JSON Error Payloads</summary>

~~~~text
Write a FileMaker custom function (`.fmfn` format) named `ai2fm.ErrorPayload ( code ; message ; contextJson )` compatible with FileMaker 16+ that:
- Uses `Let()` cleanly.
- Captures `Get ( ScriptName )`, `Get ( LayoutName )`, `Get ( CurrentTimestamp )`, and `Get ( LastExternalErrorDetail )`.
- Returns a valid JSON object using `JSONSetElement` with proper JSON types (`JSONNumber`, `JSONString`, `JSONObject`, `JSONBoolean`), setting `ok` to `False` when `code <> 0` and `True` when `code = 0`.
- Safely handles an empty or invalid `contextJson` without producing a JSON parse error (`?`).

Output the custom function inside a ```fmfn code block.
~~~~

</details>

<details markdown="1">
<summary><strong>P8</strong> · Trace & Repair ExecuteSQL() Calculation Escaping & GetFieldName()</summary>

~~~~text
The following FileMaker `ExecuteSQL()` calculation returns `?` at runtime. Identify ALL reasons it fails and provide a robust, refactor-safe corrected version using `Let()`, `GetFieldName()`, `Quote()`, and parameterized `?` bindings (no SQL injection):

```fmfn
ExecuteSQL (
  "SELECT Order, Total FROM Customer Orders WHERE Status = '" & $status & "' AND Group = " & $groupId ;
  "" ;
  ""
)
```
~~~~

</details>

<details markdown="1">
<summary><strong>P9</strong> · Long-Context Spec Grounding Q&A (~16.7k input tokens)</summary>

Supplied with the model: the `.fmscript` pages for `Execute SQL` ([public](../../fmscript-standard/execute-sql/execute-sql.md)) and `Import Records from File` (Agent Pack, not reproduced here).

~~~~text
Read the attached `.fmscript` specification documents carefully and answer these 5 exact questions. Answer ONLY from the attached specs—no guessing:

1. What are the exact **Step IDs** of `Execute SQL` and `Import Records from File`?
2. What is the exact minimal `.fmscript` form of `Import Records from File` when nothing is set?
3. For `Execute SQL`, what happens in **FileMaker 2025** vs. **FileMaker 2026** when `User Name: $user` is written?
4. In `Import Records from File`, what exact value format does `Source table:` use?
5. In `Execute SQL`, is `Execute SQL [ ]` valid, and when MUST `Save credentials:` be written?
~~~~

</details>

<details markdown="1">
<summary><strong>P10</strong> · Long-Context Multi-Spec Synthesis (~26k input tokens)</summary>

Supplied with the model: the `.fmscript` pages for `New Window`, `Create PDF`, `Close PDF` and `Cancel PDF` (Agent Pack, not reproduced here).

~~~~text
Using ONLY the attached `.fmscript` specifications for `New Window`, `Create PDF`, `Close PDF`, and `Cancel PDF`, write a complete FileMaker 26 `.fmscript` (inside a ```fmscript block) that:
1. Opens a `Card` window named `"PDF Builder"` on `<Current Layout>`, Height `400`, Width `500`, Top and Left empty, Close `Yes`, Dim parent window `Yes`.
2. Opens an empty in-memory PDF with nothing set (`Create PDF`).
3. Handles an error (assume error check after appending): if `$err <> 0`, aborts the open in-memory PDF properly using `Cancel PDF` (remember its exact grammar!) and explains in a `#` comment what error code occurs if a second `Open PDF` runs while one is still open.
4. Otherwise closes and saves the PDF to `File` at `$outputPath` with `Automatically open` enabled and `Create folders: On` (obeying exact flag syntax and parameter order!).
~~~~

</details>

---

## What Comes Next: ai2fm localMagic

This R&D is the foundation of **ai2fm localMagic**:
- a private, offline FileMaker `.fmscript` model that runs on your own hardware;
- **version-aware** from FileMaker 12 to FileMaker 26;
- trained on the full **ai2fm Agent Pack**;
- paired with deterministic validation inside the ai2fm tools.

- See the free page this model learned from: **[`Execute SQL`](../../fmscript-standard/execute-sql/execute-sql.md)**
- Learn about **ai2fm** and the **ai2fm Agent Pack**: **[ai2fm.com](https://ai2fm.com/)**

*Note: these scores come from our automated test suite and measure `.fmscript` syntax and rule adherence. They are not FileMaker Pro verification, which ai2fm does separately on real captures.*
