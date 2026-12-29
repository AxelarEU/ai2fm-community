# ai2fm R&D: Fine-Tuning of Fine-Tuning — Fixing a Local FileMaker Model in 4 Seconds, Without Retraining

Every FileMaker developer who has tried local AI knows the same frustration.

You spend hours fine-tuning a small, private model so it speaks real FileMaker: layouts, variables, transactions, `Execute SQL`, and the new FileMaker 2026 script steps. It gets 90% of the way there. Then you spot one stubborn habit: it forgets `Open Transaction []` before committing, or it saves a merged PDF to a file path when you asked for a container field.

Until now, fixing even one stubborn mistake meant going back to the start: editing datasets, retraining for hours on a GPU, and hoping that fixing one script did not quietly break ten others that already worked.

**This week in the ai2fm lab we tested a better way, which we call "Fine-Tuning of Fine-Tuning".**

Inspired by Ahmed Bahloul's 2026 paper [*Weight-Space Programming as Compilation*](https://www.alphaxiv.org/abs/2612.weight-space-programming-compilation), we tested whether we could apply instant, surgical "do this instead" corrections directly on top of an already fine-tuned, compact 2-billion-parameter local model, with **no retraining** and **no collateral damage**.

Here is what we achieved.

## 1. Fixing Real FileMaker Script Mistakes in Under 5 Seconds

We took one of our fine-tuned small FileMaker models, small enough to run locally on everyday hardware or an affordable CPU server, and picked two real mistakes it was making:

- **FileMaker 2026 `Close PDF`:** asked to save a merged PDF into a container field (`Reports::MergedPDF`), the model kept writing `Save to: File` with a file path. After a **4-second surgical patch**, with no retraining run at all, it wrote `Close PDF [ Save to: Target ; Target: Reports::MergedPDF ... ]`, and its `Open PDF` and `Append PDF` steps stayed exactly as before.
- **Transactions:** on an order-creation script, the model wrote `Commit Transaction` without ever opening a transaction. After the patch it inserted `Open Transaction []` once, at the right line, and finished the rest of the script cleanly.

## 2. No Collateral Damage: the Part That Matters Most

Anyone can force a model to repeat a phrase if they do not care what else breaks. The real test is whether everything else survives untouched.

The patches touched **less than 0.006%** of the model. Afterwards, on our checks:

- an untouched FileMaker `Execute SQL` script came out **character for character identical** to before;
- general FileMaker explanations and everyday prose came out **identical** to before.

## 3. Instant Defensive Guardrails for FileMaker Security

We tested the same no-training approach for **FM Shield**, our defensive FileMaker security work. In under 5 seconds, the same compact model got a defensive boundary that:

- refused offensive FileMaker attack requests it had never seen;
- raised **no false alarms (0%)** on legitimate FileMaker administration, OData hardening and auditing questions;
- left normal FileMaker scripting untouched.

## What This Means for the FileMaker Community

Small, private, offline models do not have to choose between being fast enough for real office hardware and reliable enough for real FileMaker work.

We now see two layers for **ai2fm localMagic**, our coming private, offline FileMaker model:

1. **Deep FileMaker training** gives a compact local model real fluency in FileMaker's calculation engine, scripting grammar and version differences.
2. **Instant surgical patching** corrects stubborn edge cases, adapts quickly to new Claris FileMaker releases, and enforces strict security boundaries in seconds, without tearing down what already works.

Our thanks to **Ahmed Bahloul** for the research in [*Weight-Space Programming as Compilation*](https://www.alphaxiv.org/abs/2612.weight-space-programming-compilation). More results soon.

- Our first R&D results: **[Training a Local AI Model for FileMaker on One Free Agent Pack Page](../local-llm-qwen4/README.md)**
- Learn about **ai2fm**: **[ai2fm.com](https://ai2fm.com/)**

*Note: these results come from our automated tests of the model's `.fmscript` output. They are not FileMaker Pro verification, which ai2fm does separately on real captures.*
