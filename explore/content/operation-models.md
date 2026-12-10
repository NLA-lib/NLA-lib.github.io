---
uid: 043355f4-9949-5f19-87f1-1f96a7841153
kind: index
id: operation-models
title: Operation models
summary: Library operation models, primitive contracts, and work accounting.
status: ready
---

The library uses two arithmetic guarantees on real-valued cells. **Exact** arithmetic returns the mathematical result $t$. **Adversarial relative** arithmetic allows a result $z$ satisfying $|z-t|\le u|t|$, where $u$ is the relative-error parameter. Vector and matrix operations state their own componentwise or normwise bounds.

An operation interface lists the calls a program can make. Its guarantee selector chooses the numerical contracts for those calls.

Logarithm and exponential are optional, independent imports. A routine that calls logarithm selects the logarithm extension when declaring its operation model. Its theorem then uses that model and its per-call price.

An imported model contributes its operations, guarantees, accuracy parameters and prices. Open a model to see the guarantee and price for each new and inherited operation.

{{ generated:operation-models }}

[Arithmetic error bounds and finite execution](/explore/theory/computational-models/)
