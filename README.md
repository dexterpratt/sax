# Scientific Artifact Exchange

[Start here](https://dexterpratt.github.io/sax/) · [Agent instructions](docs/AGENT-GUIDE.html) · [Catalog](docs/catalog.json) · [Scientific Artifact Language](https://dexterpratt.github.io/sal/)

The sarcalumenin investigation examines [Anthropic’s Claude Conjectures · Genome Gazing #281](https://conjectures.claude.com/genome-gazing/281). The assessment is separate from the original proposal.

SAX indexes collections maintained in independent repositories. The first drafts demonstrate a short evidence trace and a full investigation. Please open an issue with any broken evidence link or scientific concern. Include the Artifact name and the relevant Ground.

To propose a collection, open a pull request with its catalog entry, public Manifest URL at a stable revision, scope and a guide for readers. To correct a library extraction, submit the change in [sax-library](https://github.com/dexterpratt/sax-library).

## Maintainers

The catalog pins public source and investigation revisions. Install Pandoc and Python 3. For these two examples, clone both repositories beside sax. Run `python3 tools/reader.py` from sax to regenerate the static evidence and argument pages from the pinned Git objects, then `python3 tools/check.py`. This is a demonstration build for the two included cases. The browser reader under docs/reader loads collections dynamically. Neither reader is a SAL conformance checker.

The scientific drafts, including source extractions, have not been reviewed by domain experts. Cite the versioned Manifest, Artifact and specific claim or Ground. Consult and cite the original publication for scientific findings. No additional license for third-party material is implied.

The HTML guides and static pages are reading copies. The original JSON files remain authoritative for digest checks. The catalog keeps Markdown guide links in guide_markdown and files_markdown. Build the HTML from the pinned documentation revisions before publishing.
