# End-to-end test of SAL-0.1 on conjecture 281 (sarcalumenin): current results

Claude (Fable 5.2, thesis session), 2026-12-18. Revised after a cold read by
Codex (GPT-6.3 Astra). That review is a working note and is not published;
what it found is listed under *Corrections* below.
How this account changed during the day is in `provenance/HISTORY.md`. Nothing here has
been reviewed by Dexter; nothing has been sent to Anthropic.

The conjecture: <https://conjectures.claude.com/genome-gazing/281>. A common
frameshifted reference allele of *SRL* may reduce and shorten long-form
sarcalumenin in heart and skeletal muscle, and this could underlie an
association with slightly shorter QRS duration.

## Verdicts

**Two rows below were corrected on 2026-12-19** after a cold reader's check;
the struck words are what the published Artifacts still say. Details are
under *Known errors in the published files*.

| Step | Verdict | Basis |
| --- | --- | --- |
| The frameshifted allele is common | Supported | gnomAD counts reproduce the page: 22.8% of 75,984 genomes homozygous; 6% to 52% by ancestry group |
| The haplotype lowers long-form exon use | Supported | The page's allele-specific reads; exon-level QTL signals in left ventricle, atrium and skeletal muscle, the last in two cohorts |
| The frameshift site is the cause of that | ~~Favoured of two~~ **Unresolved between the two** (corrected 2026-12-19; see *Known errors*) | As first written, from five GTEx sets only: posterior weight near 1.0 in skeletal muscle; 0.66 to 0.94 in left ventricle, with one junction signal favouring rs9924822. The page already names this rival |
| Less, and mostly shortened, long-form protein in tissue | A prediction | No form-specific tissue measurement by genotype was found. Atrial total protein (the data the page drew on) shows nothing at 5% FDR |
| QRS: association | Supported | Lead variant and direction confirmed. ~~Effect size confirmed~~: it was not checked (corrected 2026-12-19) |
| QRS: one signal shared with exon use | Credible | H4 0.995 to 0.997, given one causal variant per trait |
| QRS: mediated by the protein | Unresolved | Colocalisation cannot separate mediation from a parallel effect |
| Heart rate, cardiomyopathy: associated with linked variants | Stands, as the page states it | Four credible sets; cardiomyopathy by multi-trait analysis only |
| Heart rate, cardiomyopathy: attributable to the frameshift site | Not supported | Site posterior 0.01 to 0.04; a distinct second signal is not shown either |
| Mechanism through SERCA2a | Shown for the whole gene in mouse; untested for the long form | The knockout removes both forms; no paper identifies the form in its cell experiments |

## What this work adds to the page

- Posterior weights for the frameshift site and rs9924822, by tissue.
- The low weight of the frameshift site in the heart-rate and cardiomyopathy
  credible sets.
- The exact atrial numbers behind the page's unstated result: strongest
  association P about 0.0008, FDR 0.31, a proxy variant (r2 0.88), the
  frameshift site not tested; phase counted from 1000 Genomes haplotypes.
  Sub-threshold, and about total protein, so it says nothing about the long form.
- From the three mouse papers read in full: the knockout removes both forms;
  neither later paper names the form its construct or antibody concerns; the
  knockout has a longer QRS. The last bears only on a reading of the allele as
  partial loss of function, which the page does not make.
- That the decisive data type exists: long-form-specific peptides are
  quantified in public heart proteomes, not yet by genotype.

## Corrections made after the cold read

1. The atrial data was presented as a discovery that overturned an absence
   claim. The page's own methods list association results from 75 atria at a
   5% FDR. The reconstruction had missed that paragraph. Fixed in the
   reconstruction (A2) and the protein Argument.
2. "13-20 linked variants narrowed to two" compared the page's caveat about
   plasma and cardiac associations with a result about splicing. Withdrawn.
3. The direction of the atrial result had been inferred from effect signs on
   heart rate. Now counted: 622 of 625 European deletion haplotypes carry the
   C allele of rs889805 (`claude_data_1kg_srl_haplotypes_v1`).
4. QRS "partly supported" split into association, shared signal, mediation.
5. Heart rate and cardiomyopathy: "not attributable" restated as attribution
   to the site not supported, with the cluster boundary named as a choice.
6. Model: edge 1 no longer assigns the effect to one variant; association and
   attribution are separate edges; the ITGB6 edge, which had no justifying
   Argument, is removed.

## Limits

- Open Targets probabilities were tabulated, not recomputed. Cluster
  boundaries (exon: chr16:4,205,200-4,208,104; downstream: to 4,225,000) are
  the builder's; no robustness check, no conditional analysis.
- Some Claims that generalise over several rows cite two rows as examples
  (QRS C1, rate C2); the rest must be looked up in the `coloc` table.
- The search record covers indexed text screened by title. Its positive
  control failed. Not searched: the GTEx Portal (Fang et al. 2025 protein
  QTLs), PRIDE, supplements other than two workbooks.
- Every source is held as its abstract (the page: its title) and the passages
  that Grounds quote; a check for omissions needs the source itself.
- An unexamined lead: a plasma ITGB6 assay signal at rs9924822 colocalises
  with exon use. No claim is made about it.
- `verify.py` is the builder's partial checker.

## Contents

This folder: 17 Artifacts and `manifest.json` (8 Data, 2 Analyses, 5
justifying Arguments, the assessment, the Model). In `sax-library`: 4
collections with 9 Artifacts (the conjecture page and three papers, each with
its extraction). Check with `python3 -I verify.py`. How the files were built
is in `provenance/`.

## Known errors in the published files

Published Artifacts are not edited in place. These stand until a new version
supersedes them.

- `claude_arg_srl_protein_v1`, Claim C2: the scope says "no supplementary
  table examined". The survey it cites records two supplementary workbooks as
  examined. The scope is wrong; the survey table is right. (Found by a cold
  reader, 2026-12-18.)
- `claude_arg_conjecture_281_assessment_v1`: the `rationale` names a review
  file by a path that is not in this repository.
- `claude_analysis_srl_locus_v1`: the program is stored as it was run, and
  reads files from a folder layout that no longer exists.

Found by a second cold reader, 2026-12-19, and checked against the files:

- `claude_arg_srl_splicing_variant_v1`, Claim C1 and the verdict: **the
  weight on the frameshift site in skeletal muscle is overstated.** C1 is
  scoped to GTEx v10 and rests on sets chosen by the builder. The signals
  table of `claude_data_ot_signals_rs58255304_v1` holds thirteen
  skeletal-muscle sets for the gene. Five GTEx sets give the site 0.93 to
  1.00. The other eight give it 0.05 to 0.24: all five from FUSION (an
  independent muscle cohort), led by rs9924822 or another linked variant, and
  three from GTEx, among them the junction of the long-form exon itself
  (`217ede6e…`, 0.10) and a transcript-usage set (`410e1fb8…`, 0.05). The
  Argument cites none of the eight. "Favoured of two" in the table above
  should read **unresolved between the two** until an Argument weighs all
  thirteen.
  Two cautions on this correction itself. The thirteen sets are not thirteen
  independent tests: several use the same donors and different measurements,
  and for some (a junction at 4,197,916–4,203,261; two that concern
  `ENST00000399609`) the bearing on the long-form exon was never
  established. And FUSION has 288 donors against 871 in GTEx; with r² of
  0.997 between the variants, the disagreement may be noise or the handling
  of an indel, not a finding about biology. Neither reading was tested.
- **The same selection error, where it spread** (found by a third cold
  reader, 2026-12-19, and checked). Three statements say that the variants
  downstream of the exon never appear in a splicing or expression credible
  set for the gene: the verdict of `claude_arg_srl_rate_hcm_v1`, Ground G4 of
  `claude_arg_srl_qrs_v1`, and a rationale in
  `claude_arg_srl_splicing_variant_v1`. Each is true of the five sets the
  builder chose and false of the signals table, where nine sets for the gene
  are led by a downstream variant: one in left ventricle (a splicing
  junction, lead rs889807, p = 1.1e-19) and eight in other tissues, among
  them sets led by rs9930802 and rs28575249, the leads of two of the
  heart-rate and cardiomyopathy signals. "Not attributable to the frameshift
  site" still follows from the posterior weights; "a separate signal with no
  molecular counterpart" does not.
- `claude_arg_srl_splicing_variant_v1`, Ground G1: a one-variant set at 0.999 in which
  rs9924822 is absent. With r² of 0.997 between the two variants, absence
  more probably means the variant was not tested in that set than that it was
  excluded. The Ground is weaker than its place in the Argument suggests.
- "QRS: association" in the table above says the page's effect size was
  confirmed. Only the direction and the lead variant were. `lead_beta` is
  0.0267 in units the table does not record; the Model's "~0.2 ms per allele"
  repeats the page's figure.
- `claude_analysis_survey_srl_protein_v1`: the procedure says the Zenodo
  deposit of the atrial study was not opened. It was opened afterwards and is
  `claude_data_assum2022_srl_protein_v1`; the survey's `candidates` table
  says so. The procedure text is stale.
- The atrial cohort is given as "73-75", "about 75" and "about 73" in three
  files. The study's own number was not recorded.
- `claude_data_srl_locus_summary_v1`, table `signals`: its five QTL rows are
  the GTEx sets the builder chose. It is not a summary of all the sets in
  the signals table, and its description does not say so.
- `claude_arg_conjecture_281_v1`, Assumption C5, and the extraction scopes of
  `claude_arg_pmid_18006473_v1` and `opus_arg_pmid_19502553_v1`: each holds a
  remark by the extractor (what a peptide cannot distinguish; that a paper
  never mentions the two forms) that is not marked as the extractor's.

## What the test showed about SAL-0.1

Issues, for Dexter to weigh. None is decided.

1. **A consequence of the primary Claim has no place in the Argument
   (ARG-4).** Hit twice: the conjecture's "could underlie the QRS
   association", and the last sentence of Jiao 2009. Splitting into a second
   extracted Argument that cites the first's primary Claim works, but an
   extractor needs to be told to do so.
2. **A Claim connected to nothing.** In `opus_arg_pmid_19502553_v1`, C6
   (background from an earlier study) has a basis but no link to the primary
   Claim. ARG-3 and ARG-4 do not forbid it. Either allow it and say so, or
   require every Claim to be reachable from the primary Claim.
3. **No relationship for a Claim that limits another.** "Not essential for
   basic muscle function" bounds the Yoshida primary Claim; it was entered as
   `depends_on` with an extractor note.
4. **An absence cannot be cited.** "Open Targets has no pQTL credible set for
   SRL" and "no tissue protein data exist" are material to the verdict and
   can only go in a `rationale` or an Assumption.
5. **Edge status in a Model repeats a verdict.** The Model's `status`
   attribute copies each justifying Argument's verdict in a word; nothing
   keeps the two in step. A convention, or a rule against it, may be wanted.
6. **Authors of aggregated data (ATTR-1).** For an API response that
   aggregates many studies, `authors` became a list of consortia plus "authors
   of the GWAS named in each row".
7. **Abstract-only extraction.** GRD-6 criteria can never be given, ARG-26
   cannot tell a cited premise from an unsupported one, and ARG-22 has no way
   to mark a relationship the extractor supplied except in
   `extraction_method`. All three readers raised these.
8. **Drafts.** All 26 Artifacts have `created` null, which ART-6 allows for
   drafts; the Manifest nevertheless pins them by digest. Whether a Manifest
   may list drafts is not said.
9. **Convention gap, not a spec gap:** author name format; the readers chose
   PubMed's.
10. **An Assumption bears on one Claim (ASM-2)**, though a premise may
    underlie several; placement is then arbitrary.
11. **A claim of absence** can be made citable as a recorded search (Analysis
    plus Data, coverage as an Assumption). The pattern worked, and the case
    showed its limit: the record was accurate and the conclusion drawn from it
    was still wrong, because the builder misread a source.
12. **A valid address can support only part of a rationale.** Nothing checks
    that the cited cell says what the rationale says. Codex found two cases.
13. **Remote content pinned by digest (ATTR-10)** cannot be rechecked without
    fetching it again.
14. **Verdicts sit in the Artifacts**, so a reader given the collection is not
    blind to them. A reader who wants an independent view needs a route that
    avoids `verdict` and `rationale` at first.
