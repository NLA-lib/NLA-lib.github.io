---
title: Implementation pages
description: A draft convention for reading an Ops program, its work bounds and its numerical guarantees.
tab-title: NLA-lib · Implementation pages
menu:
  - Home: ../
  - Explorer: ../explore/
  - Design: ./
  - GitHub: https://github.com/NLA-lib/nlalib
---

An implementation page describes a whole Ops program. Selecting an operation model fixes the program being priced, including which calls expand into smaller routines. The page presents the model, algorithm, costs and results in that order.

## Operation model

A library model gets a one- or two-sentence description and a link to its model page. A custom model documents its imports, additional operations, operand and result shapes, domains, guarantees, accuracy parameters and prices in a local disclosure. Each imported model keeps its library link. When the operation names come from a library signature, link that signature and display each supplied operation in the same card as on the operation-model page, with its price and guarantee. A supplied price can depend on the dimensions of the call.

## Algorithm

List the stored inputs and returned quantities, including their shapes. Identify configuration separately from values computed inside the program. For a data-dependent loop, give the stopping test. When its iteration count supplies a later size, show where the program computes it. Any bound used to prove termination belongs in the theorem. Explain where the random inputs come from. Pseudocode follows the actual branches, including early returns.

## Costs

Show the whole-program bound first, with its unit and execution scope. An upper bound is sufficient. Put long constants and the proof's split into phases behind a disclosure.

The work breakdown starts closed. Expanding it follows the model imports down to primitive operations. Every group shows its subtotal or a bound on it, expressed in the inputs and supplied prices used by the headline. Give each charged event one owner, including queries and control instructions. A shared import appears once in the accounting tree. Linked kernels contribute through the leaves of their implementations.

A primitive row shows its own count or work bound and its price per call. Sum that primitive across the executed phases and kernel calls at their actual dimensions. If only some contributions are known, label their scope. Use a logarithmic count when the operation occurs only in a logarithmic search. A joint budget can cover many rows. Mark the bound as shared wherever it recurs; adding those upper bounds would count the same budget repeatedly. Mark a primitive unused when the program or a certificate establishes zero calls.

For recursive QR let $N(m,r)$ count calls on $m$ by $r$ inputs. Its contribution is $\sum_{m,r}N(m,r)T_{\rm QR}(m,r)$. A bound on the sum is sufficient even if individual multiplicities depend on the run. For an unpriced matvec oracle, give oracle calls and the remaining work in their respective units.

Peak memory is the largest simultaneous footprint. Its breakdown identifies resident storage and live scratch, including supplied workspace. Sequential phases can reuse the same scratch. Use big O or a leading term plus big O for the visible memory quantities.

For precision, use the available bits $\log_2(1/u)$ for positive unit roundoff. Give the sufficient inequality directly in the input parameters when the proved constants fit on one line. Preserve a leading coefficient on the accuracy logarithm when summarizing the sharper bound. A headline may summarize its growth in big O when a cited Lean result bounds that same threshold. State which parameters are fixed. Put the explicit formula, constants, and auxiliary quantities in a closed disclosure alongside the theorem.

## Results

An accuracy theorem defines its input domain, parameter choices, arithmetic and sampling assumptions, and output inequalities inside the card. State the probability space for a randomized result. State which kernel properties have been proved for the selected implementation and which are hypotheses. Long numerical conditions can be expanded within the statement. The zero-input result and alternative sufficient conditions have their own place after the main theorem.

[Read the Shah automatic-scaling example](/explore/algorithms/hermitian-spectral-bisection/implementations/shah-eigh-automatic-scaling/).
