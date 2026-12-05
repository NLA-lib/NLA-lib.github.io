---
kind: statement
id: software-first-iteration-of-blas
uid: 6f1212be-ea5c-5c27-948d-eb35a464df7f
---

::: theorem decl:NLAlib.Fortran.Lu.first_iteration_of_blas name="The first exact LU elimination step"
Start the first loop iteration of generated DGETF2 on a nonempty rectangular rational matrix with the call layout and `INFO = 0`. Assume the magnitude search returns the first maximum in the first column and the three updating BLAS operations satisfy their exact storage contracts. Write $p$ for that first maximizing row (using one-based indices), and let $\mathbf{C}$ be the input with rows $1$ and $p$ exchanged.

If $c_{11}\ne0$, the routine records $p$ and returns the following packed first step, with `INFO = 0`:

$$\begin{aligned}
a'_{1j}&=c_{1j},\\
a'_{i1}&=\ell_{i1}=c_{i1}/c_{11} &&(i>1),\\
a'_{ij}&=c_{ij}-\ell_{i1}c_{1j} &&(i,j>1).
\end{aligned}$$

If $c_{11}=0$, it records the first row as pivot, leaves the matrix unchanged and sets `INFO = 1`. This theorem executes one iteration, starting after input validation and the safe-minimum query.
:::
