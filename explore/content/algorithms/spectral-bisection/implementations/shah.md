---
uid: c4c95246-b768-591e-9acc-0d7479c59c31
kind: implementation
id: shah
algorithm: spectral-bisection
title: Shah’s randomized Hermitian eigensolver
summary: Randomized Hermitian diagonalization by spectral bisection, with a spectral-norm residual and a bound on the loss of orthogonality.
status: ready
sections_collapsed: true
library_algorithm: spectral-bisection
library_results: false
arithmetic_models:
- id: float-machine
  title: Dense floating-point operations with matrix multiplication and full QR
search_aliases:
- Randomized, finite precision
- Shah bisection
- Randomized spectral bisection
result_ids:
- spectral-bisection-diagonalization
- spectral-bisection-diagonalization-bits
order: 0
source_guides:
- docs/algorithms/Spectral-Bisection.md
---

::: implementation-theorem
id: counted-diagonalization
label: Main theorem
title: Randomized diagonalization of a Hermitian matrix
input:
- name: $\mathbf{A}$
  type: Stored Hermitian matrix in $\mathbb C^{n\times n}$, $n\ge2$.
- name: $R$
  type: Positive upper bound on $\|\mathbf{A}\|_2$.
- name: $\delta,p$
  type: Accuracy parameter $0<\delta\le2^{-15}$ and failure probability $0<p\le1$.
- name: $L,\beta,c$
  type: Depth, sign tolerance and iteration cap chosen from $n,\delta,p$ in the guarantee.
- name: Random tape
  type: Independent uniform and real Gaussian draws, rounded by the machine samplers.
output:
- name: $\mathbf{Q}$
  type: Complex $n\times n$ basis matrix.
- name: $\mathbf{d}$
  type: Real vector of $n$ eigenvalue estimates, paired with the columns of $\mathbf{Q}$.
algorithm: |-
  Use zero-based indices and rounded word arithmetic. In Hermitian shifts and divisions, compute the upper triangle, make the diagonal real and fill the lower triangle by conjugation. The two dense kernels are matrix multiplication and full QR.

  1. Place $(\mathbf{A},n)$ in slot $0$ at depth $0$. Set $\rho_0=R$ and $\eta_0=\delta$. For each depth $h=0,\ldots,L$, perform steps 2–6.
  2. Put $\ell=L+h$, $t=\rho_h/2$, $\rho_{h+1}=(1/2+2/\ell)\rho_h$ and $\eta_{h+1}=(1-1/\ell)\eta_h$. Draw $n$ uniform words on $[-1,1]$, followed by $4n^2$ standard Gaussian words. Pair successive Gaussian words as real and imaginary parts of an $n\times 2n$ column-major array $\mathbf{Z}$. Visit occupied slots $a$ in increasing order. Write $\mathbf{B}$ for the matrix in slot $a$ and $k$ for its order.
  3. If $k=1$, record the leaf $(\mathbf{I}_1,[\operatorname{Re} B_{00}])$. Otherwise, if $\rho_h\le\eta_h R$, record $(\mathbf{I}_k,\mathbf{0})$. In either case continue to the next slot. For every other slot set $s=(\rho_h/\ell)u_a$ using uniform word $u_a$, and set $\mathbf{X}=(\mathbf{B}-s\mathbf{I})/(2\rho_h)$.
  4. Multiply $\mathbf{W}=\mathbf{X}\mathbf{X}$. Test whether every real and imaginary component of the Hermitian shift $\mathbf{W}-\mathbf{I}$ belongs to $[-\beta/(4k),\beta/(4k)]$. On a passing test or after $c$ updates, retain $\mathbf{X}$. Otherwise multiply $\mathbf{V}=\mathbf{X}(3\mathbf{I}-\mathbf{W})$, using a Hermitian shift for the second factor, set $\mathbf{X}=(\mathbf{V}+\mathbf{V}^{\mathsf H})/4$, and repeat this step.
  5. Form $\mathbf{P}_{\pm}=(\mathbf{I}\pm\mathbf{X})/2$. Add $1/2$ to the real trace of $\mathbf P_+$, clamp the result to $[0,k]$, and take its floor as $r$. The positive and negative child sizes are $r$ and $k-r$, with shifts $\sigma_+=t$ and $\sigma_-=-t$. If either size is zero, store $\mathbf{B}-\sigma\mathbf{I}$ in slot $a$ at depth $h+1$, using the shift of the nonempty child. Record that shift and continue.
  6. For each side $b=0,1$ (positive, negative), form the $k\times k$ matrix with entries $G_{ij}=Z_{i,2(a+j)+b}\sqrt{1/2}$. Compute full QR of $\mathbf{P}_b\mathbf{G}$ and keep the first $r_b$ columns of its basis as $\mathbf{V}_b$, where $r_b$ is that child’s size. Multiply $\mathbf{C}=(\mathbf{V}_b^{\mathsf H}\mathbf{B})\mathbf{V}_b$. Store $(\mathbf{C}+\mathbf{C}^{\mathsf H})/2-\sigma_b\mathbf{I}$ as the child matrix, in slot $a$ for the positive side and $a+r$ for the negative side. Save both bases and shifts.
  7. At depth $L+1$ assign $(\mathbf{I}_k,\mathbf{0})$ to each remaining slot. Visit depths $L,\ldots,0$ in reverse. Keep each leaf’s factors. At a one-child node copy its basis and add its signed shift to each child eigenvalue. At a split, multiply each stored $\mathbf{V}_b$ by its child basis, concatenate the resulting columns in positive-then-negative order, and concatenate the two eigenvalue vectors after adding their respective shifts. Return the root factors.
algorithm_sources:
- decl:NLAlib.SpectralBisection.bisectionProgram
- if_declaration: NLAlib.SpectralBisection.bisectionWithRadius
  present: decl:NLAlib.SpectralBisection.bisectionWithRadius
- if_declaration: NLAlib.SpectralBisection.relativeBisection
  present: decl:NLAlib.SpectralBisection.relativeBisection
assumptions: |-
  Let $\mathbf{A}\in\mathbb C^{n\times n}$ be stored Hermitian, $n\ge2$, and let $R>0$ satisfy $\|\mathbf{A}\|_2\le R$. Fix $0<\delta\le 2^{-15}$ and $0<p\le1$. Choose $L=\lceil\log_2(1/\delta)\rceil+5$, $B/2\le\beta\le B$ and $c=\lceil s\rceil$ as defined below. Assume Shah’s floating-point precision and sampling conditions.
accuracy: |-
  With probability at least $1-p$, spectral bisection returns $\mathbf{Q},\mathbf{d}$ such that
  $$\|\mathbf{A}-\mathbf{Q}\operatorname{diag}(\mathbf{d})\mathbf{Q}^{\mathsf H}\|_2\le2\delta R,\qquad 1-\delta/3\le\sigma_i(\mathbf{Q})\le1+\delta/3\quad(1\le i\le n).$$
parameter_definitions: |-
  Put $m=\min(n,L+1)$, $g=\sqrt{\ln(96nm/p)}$, and choose the stored sign tolerance at most
  $$B=\frac{(L-1)^2\delta\sqrt p}{52L^2(2L-1)\sqrt{nm\min(n,\mathrm e)}\,(2\sqrt{2n}+g)}.$$
  Set $x=p/(12nL(L+1))$, $y=\beta/(16n)$ and $s=5/2+2\log_2(1/\min(x,1/2))+\log_2\log_2(1/y)$. The guarantee also holds for $L\ge\lceil\log_2(1/\delta)\rceil+5$, $0<\beta\le B$ and $c\ge s$, evaluating $B$ and $s$ at the chosen parameters.

  Use the accurate floating-point model with multiplication and QR error factors $\mu_M,\mu_Q$, normal-sampler constant $c_N$, unit roundoff $u$, absolute-error floor $f\ge0$ and range $\Omega$. Dimension literals through $\max(n,4)$ are exact. The samplers have independent uniform and standard Gaussian laws before measurable, countable-range rounding. With $a=4\mu_M(n)+10+10\sqrt n$ and $b=4\mu_Q(n)+4\sqrt n(c_N+1)+2\mu_M(n)+1$, require
  $$146nL(L+1)au\le p\beta,\qquad 2048(n+s+1)au\le\beta,\qquad 16bu\le\beta,$$
  $$100n\sqrt n\,f\le\min\{\sqrt{p/(8nm)},\delta\min(R,1)\},\qquad 16(2R+n+2L+2\sqrt{2n}+g)\le\Omega.$$
models:
  float-machine:
    algorithm:
      if_declaration: NLAlib.SpectralBisection.relativeBisection_success
      present: |-
        **Automatic scaling.** Round the entries of $\mathbf A$ and compute their rounded Frobenius norm $z$. If $z=0$, return $(\mathbf I,\mathbf 0)$. Otherwise set $\alpha=2^{\lfloor\log_2 z\rfloor+2}$, divide the stored matrix by $\alpha$, and run steps 1–7 with $R=1$ and $\varepsilon=\min\{2^{-15},\delta/[64(\lfloor\sqrt n\rfloor+1)]\}$ in place of $\delta$. Return the basis and $\alpha\mathbf d$.
    accuracy:
      if_declaration: NLAlib.SpectralBisection.relativeBisection_success
      present: |-
        **Corollary (automatic scaling).** Let $\mathbf A$ be any Hermitian matrix of order $n\ge2$ and let $0<\delta\le1$ be rational. Use the parameter and precision bounds at radius $1$ and the internal tolerance $\varepsilon$ specified in the algorithm. Assume sign-symmetric relative input rounding, unbounded-exponent relative arithmetic at unit roundoff $u$, $(2n^2+2)u\le1/2$ and $2nu\le\delta/2$. With probability at least $1-p$, the returned factors satisfy
        $$\|\mathbf{A}-\mathbf{Q}\operatorname{diag}(\mathbf{d})\mathbf{Q}^{\mathsf H}\|_2\le\delta\|\mathbf{A}\|_2,\qquad 1-\delta/3\le\sigma_i(\mathbf{Q})\le1+\delta/3.$$
    operation_measure: work
    operations:
    - name: Supplied-radius bisection
      total: true
      count: $O((n^3+T(n))\log(1/\delta)\log(n/(\delta p)))$
      guarantee:
        if_declaration: NLAlib.SpectralBisection.relativeBisection_success
        absent: |-
          Work and sequential span on every tape are each at most $H+(L+1)(2c+11)T(n)$. For the displayed choices $L=O(\log(1/\delta))$ and $c=O(\log(n/(\delta p)))$. Here $T$ is a monotone superadditive upper bound on a dense kernel’s work as a function of its largest dimension.
        present: |-
          Work and sequential span on every tape are each at most $H+(L+1)(2c+11)T(n)$. For the displayed choices $L=O(\log(1/\delta))$ and $c=O(\log(n/(\delta p)))$. Here $T$ is a monotone superadditive upper bound on a dense kernel’s work as a function of its largest dimension. For automatic scaling evaluate the bisection bound at the internal tolerance $\varepsilon$. Its Frobenius norm pass takes at most $120n^2$ additional instructions. Binary rescaling and output decoding lie outside the native instruction count.
      operations:
      - name: Matrix multiplication
        count: $\le(L+1)(2c+9)T(n)$
        guarantee: |-
          A product of shapes $i\times j$ and $j\times k$ costs at most $T(\max\{i,j,k\})$. A node of order $k$ uses at most $2c+1$ sign products, two projector products, four compression products and two basis products. The occupied orders sum to at most $n$ at each depth.
      - name: Full QR
        count: $\le2(L+1)T(n)$
        guarantee: |-
          Factoring a $k\times k$ matrix into explicit $k\times k$ factors costs at most $T(k)$. Each two-child split makes one such call for each projected Gaussian matrix.
      - name: Scalar and structural instructions
        count: $H=O((L+1)(c+1)n^3)$
        guarantee: |-
          At unit cost per instruction, $H=(L+1)cP(n)+LQ(n)+S(n)$, where $P(n)=362n^3+146n^2+222n$, $Q(n)=1587n^3+760n^2+2429n+305$ and $S(n)=1599n^3+818n^2+2509n+680$. The program certificate bounds all of the following instructions jointly.
        operations:
        - name: Scalar arithmetic
          count: $O((L+1)(c+1)n^3)$
          guarantee: The unit-cost arithmetic instructions form a subset of the $H$ instructions. Their individual upper bounds below inherit this aggregate estimate unless an exact count is given.
          operations:
          - name: Addition
            count: $O((L+1)(c+1)n^3)$
            guarantee: Sum projector traces, average conjugate entries and restore eigenvalue shifts.
          - name: Subtraction
            count: $O((L+1)(c+1)n^3)$
            guarantee: Form shifted diagonals, Hermitian averages and the tolerance update.
          - name: Negation
            count: $O((L+1)(c+1)n^3)$
            guarantee: Conjugate complex entries, negate shifts and form the negative projector.
          - name: Multiplication
            count: $O((L+1)(c+1)n^3)$
            guarantee: Scale Gaussian components and update radii, thresholds and sampled shifts.
          - name: Division
            count: $O((L+1)(c+1)n^3)$
            guarantee: Normalize sign iterates, average Hermitian entries and form projectors.
          - name: Square root
            count: $1$
            guarantee: Compute the shared Gaussian scale $\sqrt{1/2}$ once at initialization.
        - name: Random draws
          count: $(L+1)(n+4n^2)$
          guarantee: Each level consumes exactly $n$ uniform words followed by $4n^2$ Gaussian words.
        - name: Comparisons and bookkeeping
          count: $O((L+1)(c+1)n^3)$
          guarantee: The same aggregate $H$ bounds comparison and index queries, word literals, conversions, copies, allocation, control flow and frames.
    peak_by_format:
    - name: Machine-word cells
      holds: Interleaved complex entries, real parameters and samples, node indices, outputs and kernel scratch.
      peak: $6n^2L+36n^2+4nL+8n+2L+27+E(n)$
    memory_notes: |-
      $E(n)$ is the largest declared workspace of a multiplication or QR call with dimensions at most $n$. The peak includes the $4n^2+n+3$ supplied input and output cells.
    sources:
    - result:spectral-bisection-operation-count-accuracy
    - if_declaration: NLAlib.SpectralBisection.bisectionWithRadius_success
      present: decl:NLAlib.SpectralBisection.bisectionWithRadius_success
    - if_declaration: NLAlib.SpectralBisection.relativeBisection_success
      present: decl:NLAlib.SpectralBisection.relativeBisection_success
    - decl:NLAlib.SpectralBisection.bisectionRoutine_meets
    - decl:NLAlib.SpectralBisection.initialBytes_add_staticPeak_workspaceEnvelope_le
    finite_execution:
      source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
      statement: |-
        Fix the input and backend before sampling. If its indices and stored words are admitted, its capacities cover the certified resident storage and instruction budget, and its interpretation, arithmetic and finite primitives satisfy the claim on the prescribed tapes, the bounded run returns factors satisfying the supplied-radius guarantee with probability at least $1-p$.
::: end-implementation-theorem

## Precision in bits

{{ statement:nlalib-floatmachine-isaccurate-measurereal-not-isapproxdiagonalization-eigh-bisectiondepth-le-of-logb-le-of-haslaw-eighsamplelaw }}

## Source guide

{{ generated:source-guides }}
