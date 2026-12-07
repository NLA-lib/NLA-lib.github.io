---
uid: 043355f4-9949-5f19-87f1-1f96a7841153
kind: index
id: arithmetic-models
title: Arithmetic models
summary: Definitions of the arithmetic contracts used by the algorithm pages.
status: ready
---

An algorithm specifies which operations are performed. An arithmetic model specifies
what each operation may return. These choices are separate from the storage format,
matrix-access model, and resource charges.

The library states a model as hypotheses of a theorem or certificate: a property of the
scalar machine, and contracts for the vector and matrix operations that the program
calls. The pages mark a statement with the facts that its Lean signature or the
library's certificate record establishes, and [search](/explore/search/) filters on them.
A statement without a mark has no established fact; it is not thereby exact or
deterministic.

{{ statement:exact-arithmetic-3bd3e996 }}

{{ statement:standard-rounding-65719e4e }}

{{ statement:relative-error-blas-matvec-5bd8642a }}

{{ statement:sequential-summation-in-standard-rounding-01b91c62 }}

{{ statement:accuracy-budgets-e4a4357b }}

Access, randomness and work are not arithmetic. They are marked separately, and a
statement can carry several of these facts.

{{ statement:uniform-model-and-oracle-e571c120 }}

{{ statement:random-tape-6de47ac7 }}

{{ statement:closed-and-manifest-work-b7eb3355 }}

## Standard operation models

A signature fixes the operations a program may call. A certificate of the form `Algorithm M S` also names the model whose primitive contracts suffice for the specification. A custom contract can be related to a preferred model by implementing its primitives or proving that the preferred contracts suffice.

{{ generated:operation-models }}

## Dense kernel prices and scalar counts

A dense model assigns work and workspace to each of its listed matrix kernels at the actual call dimensions. Its total work adds those prices to the charges for scalar operations, samples, index operations, tests and bookkeeping. A theorem using a cubic kernel price states the constant and dimension that bound each call. [Dense signature](/explore/library/declarations/NLAlib.Ops.DenseOp/) · [Dense resources](/explore/library/declarations/NLAlib.Ops.Dense.resources/)

Linking a kernel to a scalar routine exposes the operations inside it. The scalar model charges the expanded program, including its temporary storage and control instructions. A cost breakdown can then give whole-algorithm bounds for addition, multiplication, division and the other instruction families as functions of the input dimensions.

## Reading a finite execution guarantee

An Ops certificate can give two guarantees for the same numerical postcondition. The reference guarantee applies to every interpretation satisfying the operation contracts. The finite guarantee supplies a successful checked run when the backend meets its primitive contracts, the bounds check passes, the input words fit and the machine has sufficient payload and source-instruction budgets. The output and the resource counts belong to that run. [Finite execution definitions](https://github.com/NLA-lib/NLAlib/blob/db8f419f/NLAlib/Ops/FiniteCertificate.lean)

**Memory.** Count all supplied buffers, including blank outputs, at their declared storage formats. Add the maximum simultaneously live scratch, including charged primitive workspace. An abstract `.cell` costs one modeled byte. Converting that count to physical bytes needs a concrete format for each buffer. A typed pivot buffer, for example, uses its declared unsigned format and must hold the indices the routine writes. Oracle data outside the supplied buffers are accounted for through the operation model.

**Work.** The bounded executor counts source instructions, including indexing, control and primitive calls. A weighted-work theorem prices these events in the selected model. A matrix–vector product priced as one call and its implementation lowered to scalar loops have different bounds. [Execution and resource model](/explore/theory/computational-models/)

[Computational-model theory](/explore/theory/computational-models/)
