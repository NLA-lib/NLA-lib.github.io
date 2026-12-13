---
uid: 9194de10-674e-5b58-9836-4ce39f0b3548
kind: theory
id: computational-models
title: Computational models
summary: Exact arithmetic, relative-error BLAS and matvec, sequential and pairwise reductions, and operation/storage
  measures.
status: outline
order: 16
---

Keep access to data, arithmetic accuracy, storage representation, and resource charges distinct. Algorithm pages select coherent combinations of these choices.

The Explorer describes the arithmetic contracts alongside the conditions for checked execution, including index limits, resident payload, scratch and instruction budgets. [Operation models and finite execution](/explore/operation-models/)

## Subtopics

{{ generated:subtopics }}

## Used by algorithms

{{ generated:used-by }}

## Rounding and execution terms

{{ statement:exact-arithmetic-3bd3e996 }}

{{ statement:standard-rounding-65719e4e }}

{{ statement:relative-error-blas-matvec-5bd8642a }}

{{ statement:sequential-summation-in-standard-rounding-01b91c62 }}

{{ statement:accuracy-budgets-e4a4357b }}

The theorem can also state constraints on access, sampling, and the kind of work bound.

{{ statement:uniform-model-and-oracle-e571c120 }}

{{ statement:random-tape-6de47ac7 }}

{{ statement:closed-and-manifest-work-b7eb3355 }}

## Reading a finite execution guarantee

An Ops certificate can give two guarantees for the same numerical postcondition. The reference guarantee applies to every interpretation satisfying the operation contracts. The finite guarantee supplies a successful checked run when the backend meets its primitive contracts, the bounds check passes, the input words fit and the machine has sufficient payload and source-instruction budgets. The output and the resource counts belong to that run. [Finite execution definitions](https://github.com/NLA-lib/NLAlib/blob/db8f419f/NLAlib/Ops/FiniteCertificate.lean)

**Memory.** Expand **Peak memory** to see its storage components and workspace definitions. Count all supplied buffers, including blank outputs, at their declared storage formats. Add the maximum simultaneously live scratch, including charged primitive workspace. An abstract `.cell` costs one modeled byte. Converting that count to physical bytes needs a concrete format for each buffer. A typed pivot buffer, for example, uses its declared unsigned format and must hold the indices the routine writes. Oracle data outside the supplied buffers are accounted for through the operation model.

**Work.** The bounded executor counts source instructions, including indexing, control and primitive calls. A weighted-work theorem prices these events in the selected model. A matrix–vector product priced as one call and its implementation lowered to scalar loops have different bounds. [Execution and resource model](/explore/theory/computational-models/)
