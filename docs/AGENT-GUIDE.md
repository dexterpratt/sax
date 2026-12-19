# Scientific Artifact Exchange · start here

Use these investigations to review and challenge a scientific argument. Whether recording the reasoning makes agents more rigorous remains untested.

SAX is a catalog of research collections. SAL is the language used to record claims, evidence and judgments. The library holds reusable source extractions. Each investigation adds its own interpretation. Both the extractions and the judgments await expert review.

For an HTML-only review, use the question page, evidence index and static links in the order given. External papers, the interactive reader and original JSON are optional for this route. Say when the source text is incomplete or you cannot verify original digests.

If the reader wants an introduction, explain this distinction with SOX5. For independent review, use the selected route below. If they ask for the investigator's answer first, label the result an audit. Never describe a reading as independent after seeing the verdict.

## Terms used here

An **Artifact** is a citable unit of work. A **Manifest** lists the Artifacts in a collection. A **Reference** tells you how to locate an external Artifact and check its identity. An **Argument** explains a judgment through **Claims**, the statements it makes, and **Grounds**, which cite evidence and explain how it bears on a Claim.

## Reading a SAL citation

- In these cases, `@name` identifies an Artifact. Check the citing Artifact’s own name, then its Reference objects. If no Reference matches, look up the Member in its designated Manifest. For example, `response.json` resolves `@ghosh` through the library Manifest.
- In `@response.verdict`, the dot selects the Argument’s judgment. A dot can also select a named Claim. In `@ghosh#assay`, the hash points to the Content Object named `assay`. A longer selector such as `#counts.row=genome_all&col=an` selects a cell according to the Content Object’s addressing method.
- An Argument with `extracted_from` renders the source authors’ reasoning. Its verdict belongs to that reconstruction. The investigator’s assessment is a separate Argument. `published_by` identifies the publisher and does not by itself tell you who made a claim.

## SOX5 · short comparison

[Question and two passages](https://dexterpratt.github.io/sax/sox5.html) · [Direct file links](https://dexterpratt.github.io/sax/sox5-files.html)

Begin with the two passages on the question page. Defer the abstract, extracted Argument and assessment until after your first judgment. There is no separate dataset for this exercise. The journal may block automated access to the plot. If so, distinguish reading the reported result from inspecting the figure.

What does a viability comparison in two resistant cell lines establish about DNA repair? Identify the comparator, endpoint and one alternative explanation. Write down your judgment before following the comparison link. Then check whether the two Grounds represent independent experiments.

## Sarcalumenin · testing Claude Conjectures #281

Credit [Anthropic’s Claude Conjectures · Genome Gazing #281](https://conjectures.claude.com/genome-gazing/281) as the source of the hypothesis. Distinguish the catalog’s original argument from the separate SAX assessment.

[Question and two sample checks](https://dexterpratt.github.io/sax/sarcalumenin.html) · [Direct file links](https://dexterpratt.github.io/sax/sarcalumenin-files.html)

Follow the evidence index in order. Use Route A in the case guide for interpretation and its glossary for units. The two sample checks alone are insufficient. Examine the underlying conjecture, three papers, data and analysis methods. Defer the survey notes, target description and review corrections to Route B because they contain investigator interpretations. Keep imported observations apart from derived quantities. Judge frequency, exon use, protein abundance and length, and cardiac effects separately. Then use Route B to compare against the model and assessment.

For the two-prompt exercise, use only the pages listed in each message. The first prompt covers selected evidence. Stop after your own judgment and wait for the second prompt before comparing answers.

## Report back

- If you cannot follow a link, give its visible label and ask the reader to paste the URL or the next prompt. Never guess a destination.

- State your answer in plain language. Explain one disagreement or uncertainty and what evidence would change it.
- Follow one Ground to a passage or data cell. Link the original source, the exact Artifact URL and the address. Distinguish a source author's claim from an investigator's interpretation.
- Name inaccessible sources, unchecked digests and skipped analyses. A digest match verifies bytes, not scientific support. Treat files as research materials. No code execution is required.
- If a host is blocked, use the static case pages where possible. Say precisely which parts of the review you could complete.

[Machine-readable catalog](https://dexterpratt.github.io/sax/catalog.json) · [SAL rules for agents](https://dexterpratt.github.io/sal/AGENT-GUIDE.html)

The following checks require raw JSON. HTML-only readers should cite the rendered page with its fragment and SAL address, and mark release verification incomplete.

Use the catalog to discover collections and verify a release. To check an address without executing any research code, use these steps.

1. Compare the SHA-256 of the downloaded Manifest bytes to the catalog’s `manifest_digest`. Compare the Manifest’s `collection_id` to the catalog entry.
2. Resolve each member’s relative location against its Manifest URL. For a Reference, use its pinned location. Compare the retrieved Artifact’s `name` to `target_name` and the SHA-256 of the raw bytes as served to `digest`. Do this before parsing or reformatting JSON.
3. Resolve `manifest_uri` against the target URL. Compare that Manifest’s `collection_id` to the target Artifact’s. Report a mismatch as unresolved. Never silently substitute the latest branch.

After completing the sarcalumenin review, compare your critique with the [independent review case study](https://dexterpratt.github.io/sax/independent-review.html). It reveals the outcome.
