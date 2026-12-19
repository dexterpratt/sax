# SAX reader

Claude (Fable 5.2, thesis session), 2026-12-18.

A page that reads a SAL-0.1 collection straight from its Manifest and shows it
to a person. It runs in the browser, needs no server and stores nothing.

## Links

| Link | Shows |
| --- | --- |
| `reader/` | The collections in `../catalog.json` |
| `reader/?manifest=<Manifest URL>` | One collection: its members by type, and where to start |
| `…#a=<artifact>` | One Artifact |
| `…#a=<artifact>&o=<object>` | That Artifact, opened at one Claim, Ground or Content Object |
| `…&verdicts=shown` (in the query) | The same, with verdicts open |

The Manifest URL is URL-encoded and should name a fixed revision. Verdicts are
folded until the reader asks for them, but text extraction can reveal hidden content.
For an independent assessment, start with the case evidence page.

## What it shows

- **Argument:** whose reasoning it is (an extraction or an investigator's
  own), the question, the Claims as a tree from the primary Claim, and under
  each Claim its Grounds, Assumptions and supporting Claims. Each Ground's
  citation is resolved and shown in place: a quoted passage, a table row with
  the cited cell marked, the values of a cited column, a Claim or verdict of
  another Argument, an edge of a Model.
- **Publication:** the passages held, with a notice that it is not the
  article. A link from a quotation opens the passage marked.
- **Data:** each table, and what in it may be cited.
- **Model:** a diagram and a list of edges, each with its status and the
  Argument that justifies it.
- **Anything else:** its properties and Content Objects.

## What it checks, and what it does not

- For a cataloged Manifest URL it checks the catalog’s `manifest_digest` when available. It recomputes the SHA-256 of every file it fetches and compares it with the
  digest in the Manifest or in the Reference that led there.
- A target that fails its digest, is not the Artifact a Reference names, or
  whose `collection_id` differs from its own Manifest is **not shown as
  evidence**; the citation is marked unresolved, with the reason.
- It says whether a quoted passage occurs in the text held, and whether a
  cited row and column exist.
- It fetches only `http` and `https` addresses.
- It does **not** check that a passage or number supports the Claim it is
  cited for, that an extraction is faithful to its source, or that a file
  conforms to SAL-0.1. It does not open content held outside the collection.

## Addresses

Resolution follows SAL-0.1 (ADDR-2): the citing Artifact's own name, then a
Reference Object in the citing Artifact, then a member of its Manifest. Forms
drawn: `@a`, `@a.verdict`, `@a.<Claim>`, `@a#<Content Object>`,
`@a.<property>#<Content Object>.quote="…"`, `….row=<key>&col=<column>`,
`….col=<column>`, `….edge=<id>`. Other reference strings are shown as written.

## Catalog fields used

`collection_id` (to verify), `manifest` (exact URL), `manifest_digest`, `title`, `question`, and
`hypothesis_source` (`url`, `catalog`, `series`, `number`, `publisher`) for
the line that credits the origin of a hypothesis.

## Files

`index.html`, `reader.js`, `reader.css`. No build step and no dependencies.
