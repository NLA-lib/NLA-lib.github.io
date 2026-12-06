# LAPACK and BLAS catalog

The Explorer builds from `catalog.json`, `evidence.json` and `software_axioms.json` offline. Catalog entries use the exact memberships, order and identifiers of Reference LAPACK 3.12.1. This includes both top-level packages, all topics, the upstream section dividers, empty topic pages, the Fortran constants module, and every indexed function in these topics. The website’s Software paths are independent of Netlib’s hashed Doxygen URLs.

## Regenerate the catalog

From the site checkout:

```sh
curl -fL https://codeload.github.com/Reference-LAPACK/lapack/tar.gz/6ec7f2bc4ecf4c4a93496aa2fa519575bc0e39ca -o /tmp/lapack-3.12.1.tar.gz
python3 explore/software_data/update_catalog.py /tmp/lapack-3.12.1.tar.gz --check
```

Omit `--check` to regenerate the JSON. The generator validates SHA-256 for the source archive and the included Netlib index snapshot before reading either. It checks every hierarchy edge against both `DOCS/groups-usr.dox` in the pinned source and the published topic table. Each concrete member of a topic is bound to its individual Netlib documentation and to the matching Fortran declaration and group annotation in the source archive. The generic x-name aliases use the family stem and actual member names. The precision variants of mixed and nonstandard groups are kept under their declared upstream topic.

`netlib-index-3.12.1.zip` preserves the published Doxygen 1.11.0 topic table (`topics.html`), search manifest (`search/searchdata.js`), all 14 function index shards (`search/functions_0.js` through `functions_d.js` in hexadecimal order) and the constants-module topic page. Paths in the zip are relative to the [Netlib documentation root](https://netlib.org/lapack/explore-html/). Retaining these files keeps the 3.12.1 catalog reproducible when the public website moves on. Upstream documentation and source descriptions are distributed under the [LAPACK license](LAPACK-LICENSE.txt).

## Refresh proof evidence

From the site checkout:

```sh
python3 explore/software_data/update_evidence.py /path/to/nlalib-lapack --check
```

This checks the fixture and theorem snapshots using Git blobs at the revision recorded in `evidence.json`. To refresh after a source or proof change, review and publish the library commit, then rerun with `--revision FULL_COMMIT_SHA` and omit `--check`. The NLAlib checkout's `tools/fortran/README.md` documents the Lean validation and Fortran round-trip checks.

Each verified theorem has an editable mathematical statement in
`../content/statements/software/`. Its Lean source declaration and source hash
come from the revisions recorded in the evidence file. To reproduce the
transitive axiom audit, check out each distinct library revision and run

```sh
python3 explore/software_data/audit_software_axioms.py /path/to/lapack-pin /path/to/blas-pin /path/to/gemm-pin --check
```

An individual provider can be updated with `update_evidence.py --family-revision gemm=FULL_COMMIT_SHA`
alongside the library checkout argument. Other providers retain their published source revisions.
When changing the pinned evidence, regenerate the audit by omitting `--check`.
The audit builds the modules, checks the source and dependency revisions and runs
Lean's `#print axioms` for every declaration. The site checks that the audit
covers exactly the selected theorems at their pinned revisions.

## Implementation theorems

`implementation_theorems.yaml` describes the headline shown on each Software implementation page. Its keys identify the specific provider or imported source routine. Each arithmetic model selects the Lean declarations for that program and guarantee. For example, DGETF2’s exact result covers the first iteration, while its standard-model result covers the entire returned factorization. The fuller editable statements and the downstream results linked under **Used by** retain their own proof scope.

A storage frame identifies the caller’s words that can change. Workspace accounting bounds temporary storage during execution and carries the unit of the cited model, such as scalar cells for sequential DOT. The `cost` and `memory` source roles identify supplemental accounting theorems. When adding one, use the evidence refresh and native Lean audit commands above for the program’s pinned revision.
