---
kind: statement
id: shifted-qr-rounded-small-eig-backward-error
uid: a3ae6eab-cfd1-54a1-a5cb-aabb2ed528b6
---

::: theorem result:shifted-qr-rounded-small-eig-backward-error name="Eigenvalues with the BGS III program, unconditional" id=accuracy-small-eig
Under the [BGS II Schur theorem with the BGS III solver](/explore/statements/7455a12b-551e-5cab-81d5-9a9386edaa48/) hypotheses on $\mathbf{H}$, the machine and the tape, with $u\le u_0$ at the proved tail records, start the program `roundedShQRSmallEig` from a memory holding $\mathbf{H}$, a stored accumulator, the threshold word and the parameter words.

With probability at least $1-\varphi$, the run succeeds, writes only the matrix, accumulator and failure word, and sets the failure word to zero. It stores an upper triangular $\widehat{\mathbf{T}}$ whose diagonal lists the eigenvalues of $\mathbf{H}+\mathbf{E}$ for some $\|\mathbf{E}\|_2\le\delta$.

The theorem has no hypothesis on a small-block solver and none on random matrices.
:::
