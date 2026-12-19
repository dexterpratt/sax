# Sarcalumenin · testing Anthropic’s Claude Conjectures #281

The hypothesis comes from [Claude Conjectures, Genome Gazing #281](https://conjectures.claude.com/genome-gazing/281), published by Anthropic. Credit the original proposal separately from the SAX assessment.

Claude (Fable 5.2, thesis session), 2026-12-18. Third draft: revised after Codex's cold read, then for the SAX layout.

This guide says how to find your way. It tries to give no conclusions; two
corrections made after publication are named where a reader would otherwise
be misled by a table.
For a reading that is not anchored on the builder's verdicts, follow Route A
below and leave `RESULTS.md`, `provenance/HISTORY.md` and the builder's Arguments until
you have formed your own view.

## If you can only read web pages

Some agents can fetch ordinary web pages and nothing else: no JSON, no raw
files, no JavaScript. For them the same route exists as static HTML, in the
same order, at <https://dexterpratt.github.io/sax/sarcalumenin-files.html>.
On that route:

- Follow Route A below in its order; each file named here has a page there.
- Skip the instructions to fetch a `locations` entry, recompute a digest,
  read `manifest.json` or `pulls/`, or run `verify.py`. They need the
  original files. Say in your report: "original digests not verified".
- The pages are generated from the JSON files. You cannot check a page
  against its file; say so too.
- Links marked "interactive reader" need JavaScript. Leave them.
- Everything under *How an address resolves* is done for you by the links
  beside each citation.

## What this is

One published hypothesis taken through a formal representation of
scientific argument (SAL-0.1). The hypothesis is conjecture 281 of
Anthropic's *Genome Gazing* catalog,
<https://conjectures.claude.com/genome-gazing/281>, about a common
frameshifted allele of the human gene *SRL* (sarcalumenin).

The collection holds, as separate files:

- the conjecture page and three papers it bears on, each with an Argument
  **extracted** from it (what the authors claim and on what);
- data pulled from public resources, and two recorded analyses;
- Arguments written by the builder that test steps of the conjecture;
- a small pathway Model whose edges each name the Argument that justifies them
  (`justified_by`);
- one assessment Argument that cites the others and gives a verdict.

## Where things are

This folder is one collection, the investigation. Its sources are four other
collections in the `sax-library` repository, one per source.

| Path | What |
| --- | --- |
| `manifest.json` | The members of this collection, with a digest of each |
| `claude_data_*.json` | Tables, held as CSV in named properties |
| `claude_analysis_*.json` | A procedure or program, with its inputs pinned |
| `claude_arg_srl_*.json`, `claude_arg_conjecture_281_assessment_v1.json` | The builder's Arguments |
| `claude_model_srl_pathway_v1.json` | The pathway, CX2 in `network` |
| `pulls/` | The queries sent to public resources and the bytes returned |
| `verify.py` | Checks this collection and every library collection it cites |
| `provenance/` | The programs that built the files, and notes from before the move to this layout |
| `sax-library/collections/claude-conjectures-281/` | The conjecture page as quoted passages, and the two Arguments extracted from it |
| `sax-library/collections/pmid-15569689/`, `pmid-18006473/`, `pmid-19502553/` | Three papers: abstract, quoted passages, and an extracted Argument each |

Library files hold the abstract and short quoted passages only, never the
article. To check an extraction for omissions you need the source itself.

A citation that crosses into the library goes through a Reference Object in
the citing file: its `locations` says where the target is and its `digest`
pins the exact bytes. Each file's `manifest_uri` leads to its collection's
Manifest; check that the `collection_id` matches. Resolve each external Reference at its exact URL. For offline checks see the repository README.

The specification is at <https://dexterpratt.github.io/sal/> (one large page;
its Markdown source is <https://github.com/dexterpratt/sal/tree/main/spec>).
You should not need it: the essentials are below.

## How to read an Argument

Each file is `{artifact, objects, relationships}`.

- `artifact.primary_claim` names the Claim the Argument is for;
  `artifact.verdict` and `artifact.rationale` are the author's judgement
  and reasoning in prose. An extracted Argument also has `extracted_from`
  and `extraction_method`.
- A **Claim** has a `statement` and a `scope` (the conditions it is asserted under).
- A **Ground** is one piece of evidence: a `citation` (an address), a
  `rationale` (why it bears on the Claim), and sometimes a `criterion`
  (what result would have counted against).
- An **Assumption** is a premise taken without evidence here.
- Relationships: `depends_on` (Claim on Claim), `grounded_by` (Claim to
  Ground), `assumes` (Claim to Assumption).

## How an address resolves

An address is `@<name>`, then optionally `.<segment>`, then optionally
`#<schema reference>`.

1. **Find the Artifact `<name>`.** Look first for an Object of type
   `Reference` with that `name` in the file you are reading. If there is one,
   fetch its `locations[0]`; the file you get is named by the Reference's
   `target_name`, which may differ from the alias (for example the alias
   `opus_arg_pmid_18006473_v1` leads to `claude_arg_pmid_18006473_v1`).
   If there is no such Reference, `<name>` is a member of the same collection
   (or, as in `published_by: "@claude"`, a Publisher Object in the Manifest):
   find it in `manifest.json` beside the file and fetch its `locations[0]`,
   relative to the Manifest.
2. **Check the bytes.** A `digest` is `sha256:` and the SHA-256 of the file's
   raw bytes as served (`shasum -a 256`). Compare with the Reference's
   `digest`, or the member's in the Manifest. If it differs, the citation is
   unresolved; do not use the target.
3. **Read the rest of the address:**

| Form | Points at |
| --- | --- |
| `@<argument>` | The whole Argument |
| `@<argument>.verdict` | Its `verdict` property |
| `@<argument>.C3` | The Claim named `C3` among its Objects |
| `@<pub>.text#text_span.quote="…"` | That passage in the publication's `text` property. Match it as an exact substring; it may start or stop in mid-sentence |
| `@<data>.<table>#<table>.row=<key>&col=<column>` | One cell. `.<table>` is the property holding the CSV; `#<table>` is the Content Object that declares it citable (they share a name). `<key>` is the value in the **first column**. `row=` alone is a row; `col=` alone, a column |
| `@claude_model_srl_pathway_v1.network#edges.edge=<id>` | The edge with that `id` in the CX2 network held as a JSON string in `network` |

Each Content Object's `addressing_method` states its own rule; where it and
this table differ, it governs. A `location` such as `pulls/…` in a Data
Artifact is relative to the Manifest and holds the bytes as received.

Following an address to its end is the main thing this representation is
for. Do it: open the cited file and look at the passage or the cell.
A pointer that resolves can still support only part of the rationale beside
it; compare the two. Where a Claim generalises over several rows and cites
one or two, look up the rest in the table.

## Two routes

Choose one before you open any Argument written by the builder
(`claude_arg_srl_*`, `claude_arg_conjecture_281_assessment_v1`), the Model or
`RESULTS.md`. Those carry the builder's verdicts; once read, your view is no
longer independent. The Manifest lists them beside the data, so do not fetch
every member.

### Route A, evidence first (for an independent reading)

Use the [ordered evidence index](https://dexterpratt.github.io/sax/sarcalumenin-files.html) for the HTML route. The sizes in these tables refer to the pinned source files. "Builder's judgment" says whether the file
carries the builder's interpretation as well as source material.

**1. The hypothesis.** The page itself: <https://conjectures.claude.com/genome-gazing/281>
(its figures need JavaScript. If access fails, use the quoted passages below and report the limitation). Then its reconstruction:

| File | Size | Bears on | Builder's judgment |
| --- | --- | --- | --- |
| [`claude_pub_conjecture_281_v1`](https://raw.githubusercontent.com/dexterpratt/sax-library/6573b19b51c7821779b907b731d497fa513d1897/collections/claude-conjectures-281/claude_pub_conjecture_281_v1.json) | 4 KB | The passages of the page that are quoted | no |
| [`claude_arg_conjecture_281_v1`](https://raw.githubusercontent.com/dexterpratt/sax-library/6573b19b51c7821779b907b731d497fa513d1897/collections/claude-conjectures-281/claude_arg_conjecture_281_v1.json) | 12 KB | The page's case for less and shorter long-form protein | wording and selection only; limits the page states appear as Assumptions |
| [`claude_arg_conjecture_281_cardiac_v1`](https://raw.githubusercontent.com/dexterpratt/sax-library/6573b19b51c7821779b907b731d497fa513d1897/collections/claude-conjectures-281/claude_arg_conjecture_281_cardiac_v1.json) | 4 KB | The page's cardiac extension | wording and selection only |

Check the reconstruction against the page, including its methods paragraphs.
Stop when each Claim you care about is matched to a passage, or you have
found one that is not.

**2. The data.** Enough for the question is the first four (about 35 KB).

| File | Size | Bears on | Builder's judgment |
| --- | --- | --- | --- |
| [`claude_data_gnomad_rs58255304_v1`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/claude_data_gnomad_rs58255304_v1.json) | 3 KB | How common the genotype is | no |
| [`claude_data_ot_signals_rs58255304_v1`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/claude_data_ot_signals_rs58255304_v1.json) | 17 KB | Which traits and molecular signals include the site, with posterior weights | no |
| [`claude_data_assum2022_srl_protein_v1`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/claude_data_assum2022_srl_protein_v1.json) | 11 KB | Total sarcalumenin protein in human atrium by genotype | no (the `summary` table is computed, by rule) |
| [`claude_data_1kg_srl_haplotypes_v1`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/claude_data_1kg_srl_haplotypes_v1.json) | 4 KB | Which alleles travel together; needed to relate effect directions between the two tables above | no |
| [`claude_data_srl_locus_summary_v1`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/claude_data_srl_locus_summary_v1.json) | 14 KB | Derived: homozygote shares; signals split into two clusters | **yes**: the cluster boundary is the builder's, and its five QTL rows are GTEx sets the builder chose. The signals table above holds every set; use that one to weigh the two variants |
| [`claude_data_ot_credible_sets_srl_v1`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/claude_data_ot_credible_sets_srl_v1.json) | 142 KB | Every variant of every credible set, and colocalisations. Large; open only to check the summary above | no |

`claude_analysis_srl_locus_v1` is the method behind the derived summary:
a procedure and code, no verdict, safe to read here.

Leave these three until you have written your verdicts. Each tells you
something the builder concluded:

| File | Size | Why it waits |
| --- | --- | --- |
| [`claude_data_ot_target_srl_v1`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/claude_data_ot_target_srl_v1.json) | 3 KB | Its `description` remarks on what Open Targets does not hold |
| [`claude_data_survey_srl_protein_v1`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/claude_data_survey_srl_protein_v1.json) | 14 KB | A literature search; the `note` column states conclusions |
| `claude_analysis_survey_srl_protein_v1` | 3 KB | The search procedure, with the builder's remarks on its outcome |

**3. The papers** (three studies of mice lacking the gene). Each extraction is large; the
`verdict`, the primary Claim and any mention of isoforms may be all you need.

| File | Size | Bears on | Builder's judgment |
| --- | --- | --- | --- |
| [`opus_arg_pmid_15569689_v1`](https://raw.githubusercontent.com/dexterpratt/sax-library/6573b19b51c7821779b907b731d497fa513d1897/collections/pmid-15569689/opus_arg_pmid_15569689_v1.json) | 56 KB | Yoshida 2005: knockout phenotype | wording and selection only |
| [`claude_arg_pmid_18006473_v1`](https://raw.githubusercontent.com/dexterpratt/sax-library/6573b19b51c7821779b907b731d497fa513d1897/collections/pmid-18006473/claude_arg_pmid_18006473_v1.json) | 22 KB | Shimura 2008: pressure overload, SERCA2a | wording and selection only |
| [`opus_arg_pmid_19502553_v1`](https://raw.githubusercontent.com/dexterpratt/sax-library/6573b19b51c7821779b907b731d497fa513d1897/collections/pmid-19502553/opus_arg_pmid_19502553_v1.json) | 66 KB | Jiao 2009: endurance training | wording and selection only |

The quoted passages are beside each, in the file named `*_pub_*`; each
collection's `manifest.json` is in the same folder.

**4.** Write down your verdict for each step of the conjecture.
**5.** Only then go to Route B.

### Route B, auditing the builder

1. [`claude_arg_conjecture_281_assessment_v1`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/claude_arg_conjecture_281_assessment_v1.json): its Grounds cite the verdicts
   of the five `claude_arg_srl_*` Arguments; follow each down to cells and quotes.
2. [`claude_model_srl_pathway_v1`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/claude_model_srl_pathway_v1.json): the same judgements as a pathway. It drops
   qualifications; read an edge together with its Argument.
3. [`RESULTS.md`](RESULTS.md) (current account with known errors, relative to this guide) and
   [`provenance/HISTORY.md`](https://raw.githubusercontent.com/dexterpratt/sal-investigations/6feabd01ed7812a8b4453e747c57d470a39a9091/investigations/sarcalumenin-conjecture-281/provenance/HISTORY.md) (how it changed).

`verify.py` is the builder's own partial checker, for a person who has cloned
both repositories. You do not need to run it, and should not run fetched
code on a reader's behalf unless they ask; the digest check in the section
above does the same job for any file you use.

## Reading the numbers

| Term | Meaning here |
| --- | --- |
| Reference allele (TC) at rs58255304 | The frameshifted allele; common |
| Deletion allele (T) | Restores the reading frame; Open Targets effect signs (`beta`) are per copy of this allele |
| PIP | Posterior probability that a variant is the causal one for **one** signal, within its credible set |
| H4 | Posterior probability that **two** signals share one causal variant (COLOC; assumes one causal variant per trait) |
| CLPP | Posterior probability that a specific variant is causal for both signals |
| Exon cluster / downstream cluster | Position bins chosen by the builder in the locus Analysis, not a property of the data |
| Long-form exon | The exon at chr16:4,206,727–4,208,104 (GRCh38). Ids that end `_16_4206727_4208104` are its exon-level signals; junction ids that name 4206727 or 4208104 are splices into or out of it |
| `ENST00000572111`, `ENST00000399609` | Two transcripts of the gene. The files do not record which is the long form; it was not looked up. Do not infer it from a sign |
| `eqtl`, `sqtl`, `tuqtl` | Signals for expression (of a gene, exon or transcript), for splicing, and for transcript usage |
| `leafcutter`, `majiq`, `txrev` in a `study_id` | The method that defined the splicing or transcript event. Sets from different methods on one tissue are not independent samples, but they can disagree |
| GTEx, FUSION | Two separate cohorts with skeletal muscle. Agreement between them is replication; disagreement is a finding |
| SuSiE, SuSiE-inf | Fine-mapping from the association statistics of every variant; a posterior probability means what it says |
| PICS | Fine-mapping from the lead variant and linkage alone. A posterior probability from PICS mostly restates distance in linkage from the lead; do not read it as evidence for or against a variant |

A high H4 and a low PIP are not in conflict: they answer different questions.

### Columns that need explaining

| Column (table) | Meaning |
| --- | --- |
| `ac`, `an`, `hom_alt` (gnomAD `counts`) | Deletion-allele count, alleles genotyped, people homozygous for the deletion. Reference homozygotes = `an`/2 − heterozygotes − `hom_alt`, with heterozygotes = `ac` − 2 × `hom_alt` |
| `hwe_expected_pct` (`refhom`) | The share of reference homozygotes expected from the allele frequency alone, for comparison with the share counted |
| `lead_p`, `lead_beta` (`signals`) | Of the set's lead variant, per copy of its alternate allele, in the units of the original study, which the table does not record. Many traits are transformed, so do not compare magnitudes across rows or with figures in milliseconds on the conjecture page |
| `pip_rs58255304`, `pip_frameshift`, `pip_missense_marker` | The posterior probability a set gives to the frameshift site, or to rs9924822 |
| `rank_frameshift` | The frameshift site's rank by posterior probability within its set; 1 is the top variant |
| `pip_mass_exon_cluster`, `pip_mass_downstream_cluster` | The summed posterior probability of a set's variants that fall in each of the builder's two position bins |
| `beta_sign` (`colocalisations`, `coloc`) | As Open Targets reports it for a pair of signals: 1 if their effects run the same way, −1 if opposite, 0 as returned where it gives neither; a 0 was not interpreted here |
| `consequence` (`members`) | Open Targets' annotation for the transcript it chose. It says `intron_variant` for rs58255304 and rs9924822, which this work calls the frameshift site and the missense marker after the conjecture page. The two were not reconciled; the names depend on which transcript is read |
| `top_variant`, `top_pip`, `pip_mass_total` (`signals` of the summary) | The variant with the highest posterior probability in the set, that probability, and the sum over the set's listed variants |
| `n_coloc_variants` | How many variants the two colocalised sets share |
| `group` (gnomAD) | gnomAD's genetic-ancestry codes: `afr` African, `amr` Admixed American, `ami` Amish, `asj` Ashkenazi Jewish, `eas` East Asian, `fin` Finnish, `mid` Middle Eastern, `nfe` non-Finnish European, `sas` South Asian, `remaining` not assigned |
| MTAG (in a trait name) | A multi-trait analysis: the result borrows from related traits and is not a plain association with the named one |
| Splicing event ids (`clu_…`, `s:`/`t:` junctions, `grp_…contained`) | As the source labels them. Which events mean more use of the long-form exon and which mean skipping it was **not worked out**, so the sign of a splicing row cannot be read from these files; only exon-level rows (ids ending `_16_4206727_4208104`) have a sign with a stated meaning |
| `in_95_set`, `r2_with_lead` (`members`) | Whether the variant is inside the 95% credible set; its linkage with the set's lead |
| `n_colocalisations`, `locus_to_gene` (`sets`) | Count of colocalisation rows held for the set; Open Targets' gene-assignment score, blank where none |
| `allele1`, `allele2`, `t`, `n` | The two alleles as the study lists them; the test statistic; the sample size |
| `effect_allele` (Assum tables) | The allele `beta` is counted on, from the study's allele map. The map was read only for the variants nearest the frameshift; **blank means not looked up**, and the sign of that row's `beta` cannot be interpreted |
| `tests_in_window` (Assum `summary`) | Tests for the gene within chr16:4,250,000–4,275,000 (GRCh37), the stretch kept in the three tables |
| `fdr` (Assum tables) | The study's own false discovery rate across all its tests, not recomputed here |
| `r2`, `frameshift_ref_with_other` … (`haplotypes`) | Counts of phased 1000 Genomes haplotypes by the allele carried at the frameshift site and at the linked variant. Use these to carry an effect direction from one variant to the other |

Rows for **ITGB6** in the Open Targets tables are a plasma-protein signal for
another gene's product whose credible set happens to contain the variant.
They are there because the table lists every set that contains it; they are
not a measurement of sarcalumenin.

## Questions worth asking

- Does each reconstructed Claim say what the conjecture page says, no more?
  Does the reconstruction leave out anything the page's methods report?
- For each step of the conjecture, what is your own verdict from the
  evidence held here?
- Under each of the builder's Claims, which Ground is weakest? Open it.
  Does the cell or passage say what the rationale says it does?
- Where a Claim says something was *not* found, is it scoped to what the
  recorded search could see?
- Which Assumptions carry the most weight, and are any of them really
  claims that evidence here could have tested?
- Is any number an analyst's choice presented as a finding (window
  boundaries, thresholds, which variants count as a cluster)?
- Do the extracted Arguments represent their papers fairly? Is anything a
  paper reports, and that bears on the conjecture, missing? (Every source is
  held as short passages only, so absence from its `text` does not show
  absence from the source.)
- Does the Model say more than the Arguments justify?
- What is the cheapest thing that would change a verdict?

## Limits to keep in mind

- Statistics from Open Targets were tabulated, not recomputed.
- The papers and the conjecture page are not distributed; only quoted
  passages are.
- Everything is a working draft, published 2026-12-18. One cold read by
  another model has been done and its corrections applied; no human review
  yet.

## Showing a person

The SAX reader draws this collection in a browser: each Claim with the
evidence and assumptions it rests on, each cited passage or table cell shown
in place, and each digest recomputed. Give the person a link rather than a
description:

- the collection: <https://dexterpratt.github.io/sax/reader/?manifest=https%3A%2F%2Fraw.githubusercontent.com%2Fdexterpratt%2Fsal-investigations%2F6feabd01ed7812a8b4453e747c57d470a39a9091%2Finvestigations%2Fsarcalumenin-conjecture-281%2Fmanifest.json>
- one Artifact: add `#a=<artifact name>`, for example
  `#a=claude_arg_srl_protein_v1`
- one Claim or Ground in it: add `&o=<object name>`, for example
  `#a=claude_arg_srl_protein_v1&o=G1`

The reader leaves each Argument's verdict and stated reasoning out of the
page until they are asked for. That is not the whole of the builder's
judgment: Claim scopes, Ground rationales and the Model's edge statuses are
shown, and they often say how a step came out. On the evidence-first route,
give a person links to Data and to the library; give links to the builder's
Arguments and the Model afterwards. If you fetch the
files yourself, stay with Route A until you have recorded your judgment. Add
`&verdicts=shown` to the query to open them. A link into the reader is a way to look; what you report should still
name the Artifact and the Ground.
