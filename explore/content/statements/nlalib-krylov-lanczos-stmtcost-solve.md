---
kind: statement
id: nlalib-krylov-lanczos-stmtcost-solve
uid: 3318f77c-2fb6-5ae5-a52e-c7239d83ab69
---

::: theorem decl:NLAlib.Krylov.Lanczos.stmtCost_solve name="Operation budget" id=operations
For dimension $n$ and cap $k$, the static budget permits $\leq k$ matvecs, $\leq 1+2k$ length-$n$ dot products, $\leq 2k$ vector updates, $\leq 1+2k$ vector copies, and $\leq 1+k$ vector normalizations.

It also permits $\leq 1+k$ square roots, $\leq 2k$ scalar negations, $\leq (k+2)n+2k+2$ zero literals, and $\leq 1+2k$ positivity queries. The budget includes initialization. Early stopping can reduce the actual calls. The work charges each call according to the chosen primitive costs. The Lean statement identifies the complete primitive-call budget.
:::
