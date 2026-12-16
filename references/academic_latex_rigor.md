# Academic & LaTeX Rigor Reference

Load this guide alongside `SKILL.md` when humanizing journal papers, conference manuscripts, literature reviews, grant proposals, technical reports, or LaTeX/Markdown tables.

## 1. Strict Evidence-Bound Rules (Overrides General Fact-Addition)

Unlike personal essays or web copy, scientific and technical writing forbids adding unverified outside details during a style pass:

- **No silent invention:** Never insert statistics, mechanisms, benchmark scores, or citations that are absent from the draft or verified sources. If a claim feels unsupported or vague, simplify it to what the draft supports or flag it for the author.
- **Taxonomy ownership:** Clearly distinguish the authors' own organizing framework from field consensus.
  - *Avoid:* "Medical reasoning consists of seven mechanisms..." (implies universal agreement).
  - *Prefer:* "We organize medical reasoning methods into seven training and inference families..."
- **Citation discipline:** Every historical milestone, empirical generalization, or comparison claim needs an existing citation or explicit scope qualifier. Never drop or relocate a first-use `\cite{}` in ways that break numeric reference order unless requested.

## 2. Scientific Precision Traps During Rewriting or Compression

When tightening prose or scrubbing AI tells, double-check these six high-frequency failure points:

1. **Primary endpoints:** Keep the study's exact measured endpoint (e.g., *diagnostic reasoning score*, not loosely paraphrased as *differential diagnosis score*).
2. **Randomized arm vs. universal baseline:** Do not blur what was randomized. If all participants completed 20 hours of training before being randomized to AI access vs. control, state *"Among physicians who had completed 20 hours of training, access to the model..."* rather than *"When clinicians completed training, the model..."*.
3. **Statistical null results:** Never shorten *"no significant change"* (with a non-zero point estimate and wide confidence interval) to *"without changing"* or *"no change"*.
4. **Unit-of-analysis precision:** Distinguish *20 studies reporting within-study comparisons* (where one table row may report multiple contrasts) from *20 comparisons*, and match source verification wording to actual sources (*text, tables, figures, and appendices*, not just *tables and figures* if a finding comes from main-text narrative).
5. **Scope & category alignment:** Keep taxonomy labels, table groupings, figure captions, and body text aligned (e.g., do not classify a fixed-query retrieval benchmark under *Interactive benchmarks* if the model never chooses follow-up questions).
6. **Abbreviation first-use hygiene:**
   - Standalone abstracts (e.g., IEEE, Nature) must expand domain abbreviations on first use independently of the main body (`electronic health record (EHR)`).
   - When deleting a redundant paragraph or sentence, check whether it held the *first* expansion of an abbreviation (such as `vision--language models (VLMs)`); if so, move the expansion to the new first occurrence.
   - Check that every table/figure caption defines all non-standard abbreviations appearing inside that float.

## 3. Table, Caption, and Cross-Section Micro-Syntax

- **Self-contained table cells (§32):** Eliminate dangling `The` at the start of table cells (`The verifier can...` → `Candidate verifiers can...`). Keep cell phrasing parallel within a column without repeating the column header verbatim inside every cell.
- **Non-redundant captions:** Avoid repeating the first sentence's list of columns in the second sentence. If a second sentence clarifies scope, add new information (*"Right-hand columns show one representative assumption, failure point, and constraint per family"* instead of re-listing all column titles).
- **Non-repetitive section overviews (§34):** If Section I ends with a paper roadmap, Section II's opening paragraph must NOT repeat the subsection list. Use 2 concise sentences explaining *why* the upcoming components form one logical scaffold.
- **No non-sequiturs inside numbered lists:** If a paragraph announces *"Three gaps explain X"*, every sentence in that paragraph must belong to one of those three gaps—never wedge an unrelated observation (such as visual token compression inside a static-vs-interactive argument) in the middle.
- **Cross-section handoffs:** When the last paragraph of a subsection synthesizes earlier subsections and transitions to the next major section, open with an explicit zoom-out cue (*"Across all seven families, ..."*) so readers do not think it still describes only the last subsection.
- **Terminology lock:** Pick one exact term for a core concept and keep it consistent across sections and tables (e.g., if inference controls include temporary test-time updates, use *"avoid permanent weight updates"* consistently instead of *"extend frozen models"* elsewhere).

## 4. LaTeX & Publication Layout Guardrails

- **Do not alter commands or keys:** Keep `\cite{}`, `\earlyfloatcite{}`, `\ref{}`, `\eqref{}`, `\label{}`, `\emph{}`, math environments, `~` non-breaking spaces (`Section~II`, `Fig.~\ref{}`), `--` numeric/compound ranges (`Sections~III-A--III-C`, `clinician--AI`), and table column specs intact.
- **Protect BibTeX numbering order:** In numeric-unsorted styles (`IEEEtran`), deleting or reordering a citation may shift reference numbers and break figure overlays or frozen snapshots. Only edit prose around citations unless citation edits are requested.
- **Respect strict word/page caps without compression relapse (§35):**
  - Check both whitespace-split and hyphen-split word counts for strict limits (e.g., 200-word IEEE abstracts: aim for <=195 under both).
  - Recover lines by deleting cross-section echoes, redundant lead-ins, and filler modifiers—never by creating 4-word noun stacks (§27) or dropping statistical/methodological qualifiers.
  - Watch for visual regressions after trimming (such as deleting a short intro paragraph between `\section` and `\subsection` creating an orphan heading at the bottom of a column).

## 5. Deterministic Audit Workflow

Before and after editing academic files, run the bundled zero-dependency checker:

```bash
python scripts/audit_prose.py --mode latex main.tex sections/*.tex tables/*.tex
```

Review every flagged buzzword cluster, long sentence (>32 words), suspected noun stack, dangling table `The`, repeated opener, staccato run, and abbreviation first-use warning, and verify that zero regressions remain after the final pass.
