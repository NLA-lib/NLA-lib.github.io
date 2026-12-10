---
uid: ef64853b-00cd-4d99-bbee-48083b56d022
kind: implementation
id: shah-eigh-automatic-scaling
algorithm: hermitian-spectral-bisection
title: Shah’s EIGH with automatic scaling
summary: Estimate the Frobenius scale and select both iteration budgets using adversarial relative arithmetic.
order: 1
status: ready
sections_collapsed: true
requires_certificate: NLAlib.SpectralBisection.RelativeAutomatic.run_resources
arithmetic_models:
- id: classical-dense
  title: Adversarial relative arithmetic
  requires_program: NLAlib.SpectralBisection.RelativeAutomatic.scalar
  library_model:
    declaration: NLAlib.Ops.StdModel
    program: NLAlib.SpectralBisection.RelativeAutomatic.scalar
    check: NLAlib.SpectralBisection.RelativeAutomatic.scalar_stdCalls
  guarantees: &scalar_law >-
    For unit roundoff $u\ge0$ and scalar target $t$, the computed real value $z$ satisfies $|z-t|\le u|t|$. This applies to literals, addition, subtraction, multiplication, division by a nonzero value and square root on nonnegative values. Negation, copy and comparisons are exact. Draws read the sample tape. [Scalar operation contracts](/explore/operation-models/real-scalar/#rounded-real)
- id: supplied-kernels
  aliases: [float-machine]
  title: Adversarial relative arithmetic with supplied matrix kernels
  custom_model: true
  requires_program: NLAlib.SpectralBisection.RelativeAutomatic.dense
  guarantees: *scalar_law
---

::: implementation
id: counted-diagonalization-automatic
label: Main theorem
title: Relative accuracy of automatic diagonalization
input:
- name: $\mathbf A$
  type: Stored Hermitian matrix of order $n$, with real and imaginary components in real-valued cells.
- name: $\delta,p$
  type: Relative accuracy request and failure probability, both in $(0,1]$.
- name: $\tau$
  type: Sample tape for shifts and Gaussian sketches.
output:
- name: $\mathbf Q,\mathbf d$
  type: Basis matrix and vector of eigenvalue estimates on a successful return.
algorithm: |-
  1. Compute the Frobenius norm estimate $z$ of $\mathbf A$. If $z=0$, return the identity and zero eigenvalues.
  2. Double $z$ twice in the selected arithmetic to obtain the scale $s$. Divide each component of $\mathbf A$ by $s$ in magnitude and restore its sign.
  3. Compute the inner tolerance from $\min\{2^{-16},\delta/[64(\sqrt n+1)]\}$ in the selected arithmetic. Compute the sign threshold and iteration limits using scalar operations. For each logarithm estimate, double from one until the stored value reaches its target, then add two to the number of doublings. The run configuration fixes nonnegative capacities $a,b$. Each search permits $32(n+a+b+16)$ doublings and reports failure if the target is still out of reach.
  4. Run unit-radius bisection with the computed parameters. The depth and step index reads are bounded by $n+a+32$ and $16a+32n+8b+512$, respectively. Multiply the eigenvalue estimates by $s$.
assumptions: |-
  Let $\mathbf A$ be Hermitian of order $n\ge2$, with $0<\delta,p\le1$. Unit roundoff $u$ satisfies $(2n^2+2)u\le1/2$ and $u\le\delta/[1024(\sqrt n+1)]$. Integer literals through $\max(n,4)$ are exact.
  Assume the multiplication and sampling contracts for the selected model. With supplied matrix kernels, assume the QR backward-error contract stated below. The ideal tape supplies independent samples with the prescribed uniform and Gaussian laws. Choose capacities $a,b$ with $2^{-a}\le\delta$ and $2^{-b}\le p$. With $S=n+a+b+16$, require $(32S+10)u\le1/64$ and the input-only multiplication, QR and sampling inequalities in [the precision contract](/explore/library/declarations/NLAlib.SpectralBisection.RelativeAutomatic.ParameterPrecision/).
accuracy: |-
  With probability at least $1-p$, the program returns $\mathbf Q,\mathbf d$ satisfying
  $$\|\mathbf A-\mathbf Q\operatorname{diag}(\mathbf d)\mathbf Q^{\mathsf H}\|_2\le\delta\|\mathbf A\|_2,\qquad 1-\delta/3\le\sigma_i(\mathbf Q)\le1+\delta/3\quad(1\le i\le n).$$
  For $\mathbf A=0$ the program returns the identity and zero eigenvalues on every tape.
models:
  classical-dense:
    model_note: |-
      Classical multiplication and full Givens QR execute as scalar Ops routines. Lean proves the QR backward-error law for every rectangular call. The multiplication and sampling contracts remain hypotheses, including Hermitian symmetry of Gram products. [Remaining local assumptions](/explore/library/declarations/NLAlib.SpectralBisection.RelativeAutomatic.ProductAndSamplingAccuracy/) · [Gram-product counterexample](/explore/library/declarations/NLAlib.SpectralBisection.RelativeAutomatic.exists_nonhermitian_gram/)
      For an $m\times r$ QR call, write $d=\max(m,r)$. Its proved error coefficient is $\mu_{\rm QR}(d)=24d^2(1+24u)^{d^2}$. When $24d^2u\le1/2$, $\mu_{\rm QR}(d)\le48d^2$. [Full Givens QR backward error](/explore/library/declarations/NLAlib.GivensQR.program_backward/)
    algorithm_sources:
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.scalar
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.schedule
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.run
    cost:
      if_declaration: NLAlib.SpectralBisection.RelativeAutomatic.run_partition_work
      present: For a completed run at fixed $\delta,p$, the bound is $O(n^3\log_2^2 n)$ ops.
      absent: This static upper bound charges every block slot at maximum size and uses the guards on both iteration counts. It uses $a=\lceil\log_2(1/\delta)\rceil$ and $b=\lceil\log_2(1/p)\rceil$.
    operations:
    - name: Total work
      total: true
      count:
        if_declaration: NLAlib.SpectralBisection.RelativeAutomatic.run_partition_work
        present: $O\!\left(n^3\log_2\!\frac{n}{\delta}\;\log_2\!\frac{n+\log_2(1/\delta)}{p}\right)$
        absent: $O\!\left(n^4[n+\log_2(1/(\delta p))]^2\right)$
      unit: ops
      guarantee: A whole-program upper bound for a returning execution.
      operations:
      - name: Scalar program instructions
        count:
          if_declaration: NLAlib.SpectralBisection.RelativeAutomatic.run_partition_work
          present: $\le H+1{,}020{,}000(n+1)^3(D+1)(C+1)$
          absent: $\le 9{,}670{,}213(n+1)^4(n+a+b+1)^2$
        guarantee: One joint instruction budget for arithmetic, random draws, stored indices, queries and control.
        contract: In this model arithmetic, sampling, index, query and control instructions each cost one op.
    work_breakdown_note:
      if_declaration: NLAlib.SpectralBisection.RelativeAutomatic.run_partition_work
      present: For $n\ge2$ and $0<\delta,p\le1$, configure $a=\lceil\log_2(1/\delta)\rceil$ and $b=\lceil\log_2(1/p)\rceil$. Integer literals through $\max(n,4)$ must be exact and $[32(n+a+b+16)+10]u\le1/64$. The depth is at most $D=a+\lceil\log_2(n+1)\rceil+34$. The Newton–Schulz step count is at most $C=2b+7\lceil\log_2(n+a+b+16)\rceil+54$. The driver includes the norm pass, identity and zero initialization on the zero branch, and normalization, parameter selection and output rescaling on the nonzero branch. Its total work outside bisection is at most $H=158n^2+2110n+2080(a+b)+34237$ ops. The inner solve costs at most $1{,}020{,}000(n+1)^3(D+1)(C+1)$ ops. At each depth, the orders $j_i$ of the active blocks sum to at most $n$, so their cubic contributions sum to at most $n^3$.
      absent: The instruction bound covers scaling, parameter selection, the bisection and output rescaling. For fixed requests, the static count allows $O(n)$ depths and $O(n)$ Newton–Schulz updates at each depth. In the scalar expansion it allows $n$ blocks of order $n$ per level, charging $O(n^4)$ per update. For actual block orders $k_i$, the supplied-radius analysis uses $\sum_i k_i\le n$ and hence $\sum_i k_i^3\le n^3$.
    peak_memory: $O\!\left(n^2[n+\log_2(1/\delta)]\right)$ cells
    storage:
    - name: Resident input and output buffers
      count: $4n^2+n+2$ cells
      details: The input and basis matrices each occupy two real cells per entry. The remaining buffers hold the eigenvalue vector and two request words.
    - name: Peak program scratch
      count: $\le 6n^3+6n^2a+286n^2+4na+137n+2a+315$ cells
      details: Maximum simultaneously reserved by the program, including temporaries.
    sources:
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.run_parameters_givensQR
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.run_admitted_givensQR
    cost_sources:
    - if_declaration: NLAlib.SpectralBisection.RelativeAutomatic.run_partition_work
      present: decl:NLAlib.SpectralBisection.RelativeAutomatic.run_partition_work
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.run_resources
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.run_work_le
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.run_peak_le
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.run_totalMemory_le
  supplied-kernels:
    model_note: The program calls supplied matrix multiplication and full QR.
    operation_guarantees: |-
      Multiplication takes an $l\times m$ and an $m\times r$ matrix and returns an $l\times r$ product. The accuracy theorem assumes the normwise multiplication contract, including exactly Hermitian Gram products.
      Full QR of $\mathbf B\in\mathbb C^{m\times r}$ returns $\widehat{\mathbf Q}\in\mathbb C^{m\times m}$ and upper trapezoidal $\widehat{\mathbf R}\in\mathbb C^{m\times r}$ under the QR contract. Write $a=\mu_{\rm QR}(\max(m,r))u$. For $\|\mathbf B\|_2\le\Omega$ there is a unitary $\mathbf U$ with
      $$\mathbf B+\Delta\mathbf B=\mathbf U\widehat{\mathbf R},\qquad \|\Delta\mathbf B\|_2\le a\|\mathbf B\|_2,\qquad \|\widehat{\mathbf Q}-\mathbf U\|_2\le a.$$
      The same $\mathbf U$ appears in the factorization and the basis error bound. [Library QR contract](/explore/library/declarations/NLAlib.DenseRelative.qr_iff_exists_perturbation/)
    algorithm_sources:
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.dense
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.runDense
    cost:
      if_declaration: NLAlib.SpectralBisection.RelativeAutomatic.runDense_partition_work
      present: For a completed run, $T(j)$ bounds the price of each supplied multiplication or full QR whose largest dimension is $j$. The bound uses a nondecreasing $T$ with $T(i)+T(j)\le T(i+j)$.
      absent: $T(n)$ bounds one supplied multiplication or full QR call with dimensions at most $n$. The headline uses $a=\lceil\log_2(1/\delta)\rceil$ and $b=\lceil\log_2(1/p)\rceil$.
    operations:
    - name: Total work
      total: true
      count:
        if_declaration: NLAlib.SpectralBisection.RelativeAutomatic.runDense_partition_work
        present: $O\!\left([n^2+T(n)]\log_2\!\frac{n}{\delta}\;\log_2\!\frac{n+\log_2(1/\delta)}{p}\right)$
        absent: $O\!\left(n[n^2+T(n)][n+\log_2(1/(\delta p))]^2\right)$
      unit: ops
      guarantee: A whole-program upper bound for a returning execution.
      operations:
      - name: Nonkernel instructions
        count:
          if_declaration: NLAlib.SpectralBisection.RelativeAutomatic.runDense_partition_work
          present: $\le H+10^6(n+1)^2(D+1)(C+1)$
          absent: $\le 6{,}405{,}527(n+1)^3(n+a+b+1)^2$
        guarantee: One joint instruction budget for arithmetic, random draws, stored indices, queries and control.
        contract: In this model arithmetic, sampling, index, query and control instructions each cost one op.
      - name: Matrix multiplication and full QR
        count: $\le 51{,}249(n+1)(n+a+b+1)^2$ calls across all dimensions (static call-count bound)
        work_per_call: $T_o(\mathbf d)$ ops for operation $o$ with operand dimensions $\mathbf d$
        guarantee: For each operation $o$ and shape $\mathbf d$, let $c_o(\mathbf d)$ count calls on that shape. Total kernel work is $\sum_{o,\mathbf d}c_o(\mathbf d)T_o(\mathbf d)$ ops.
        contract: true
    work_breakdown_note:
      if_declaration: NLAlib.SpectralBisection.RelativeAutomatic.runDense_partition_work
      present: For $n\ge2$ and $0<\delta,p\le1$, configure $a=\lceil\log_2(1/\delta)\rceil$ and $b=\lceil\log_2(1/p)\rceil$. Integer literals through $\max(n,4)$ must be exact and $[32(n+a+b+16)+10]u\le1/64$. The depth is at most $D=a+\lceil\log_2(n+1)\rceil+34$. The Newton–Schulz step count is at most $C=2b+7\lceil\log_2(n+a+b+16)\rceil+54$. The driver includes the norm pass, identity and zero initialization on the zero branch, and normalization, parameter selection and output rescaling on the nonzero branch. Its total work outside bisection is at most $H=158n^2+2110n+2080(a+b)+34237$ ops. At each depth the active block orders sum to at most $n$. The complete solve charges at most $H+10^6(n+1)^2(D+1)(C+1)$ nonkernel ops and $(D+1)(2C+11)T(n)$ kernel ops. For $m_o(\mathbf d)$ calls of operation $o$ at dimensions $\mathbf d$, the actual kernel work is $\sum_{o,\mathbf d} m_o(\mathbf d)T_o(\mathbf d)$.
      absent: For $c_o(\mathbf d)$ calls of operation $o$ at shape $\mathbf d$, the work charged to kernels is $\sum_{o,\mathbf d}c_o(\mathbf d) T_o(\mathbf d)$. The headline applies $T(n)$ once per executed call. The instruction bound covers scaling, parameter selection, the bisection and output rescaling. For fixed requests, the static count allows $O(n)$ depths and $O(n)$ Newton–Schulz updates at each depth. In the scalar expansion it allows $n$ blocks of order $n$ per level, charging $O(n^4)$ per update. For actual block orders $k_i$, the supplied-radius analysis uses $\sum_i k_i\le n$ and hence $\sum_i k_i^3\le n^3$.
    peak_memory: $O\!\left(n^2[n+\log_2(1/\delta)]\right)+E(n)$ cells
    storage:
    - name: Resident input and output buffers
      count: $4n^2+n+2$ cells
      details: The input and basis matrices each occupy two real cells per entry. The remaining buffers hold the eigenvalue vector and two request words.
    - name: Peak program scratch
      count: $\le 6n^3+6n^2a+260n^2+4na+137n+2a+177$ cells
      details: Maximum simultaneously reserved by the program, including temporaries.
    - name: Supplied kernel workspace
      count: $\le E(n)$ cells
      details: $E(n)$ is the largest supplied workspace for one compatible multiplication or full QR with all dimensions at most $n$.
    sources:
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.runDense_parameters
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.runDense_admitted
    cost_sources:
    - if_declaration: NLAlib.SpectralBisection.RelativeAutomatic.runDense_partition_work
      present: decl:NLAlib.SpectralBisection.RelativeAutomatic.runDense_partition_work
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.runDense_resources
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.runDense_work_le
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.runDense_calls_le
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.runDense_work_envelope_le
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.runDense_peak_le
    - decl:NLAlib.SpectralBisection.RelativeAutomatic.runDense_totalMemory_le
::: end-implementation

## Request conditions

For configured capacities $a,b$, suppose $2^{-a}\le\delta\le1$ and $2^{-b}\le p\le1$. One sufficient choice is $a=\lceil\log_2(1/\delta)\rceil$ and $b=\lceil\log_2(1/p)\rceil$. Write $S=n+a+b+16$. If $(32S+10)u\le1/64$, Lean proves that all five doubling searches finish, both index reads fit, and the internally selected tolerance, sign threshold and iteration counts meet the numerical requirements of bisection. This holds for every permitted rounding with the stated exact literals. [Parameter selection theorem](/explore/library/declarations/NLAlib.SpectralBisection.RelativeAutomatic.parameters/)

**Precision for the solve.** Let $L=n+a+32$, $C=16a+32n+8b+512$ and $\beta_0=2^{-16S}$. These are upper bounds on depth and iterations and a lower bound on the selected threshold. The main theorem uses these worst cases to bound the rounding errors of multiplication, QR and sampling. At adequate kernel range, each positive request admits a positive roundoff budget. The sufficient precision can be conservative. [Existence of a precision budget](/explore/library/declarations/NLAlib.SpectralBisection.RelativeAutomatic.exists_parameterPrecision/) · [Full input-only precision inequalities](/explore/library/declarations/NLAlib.SpectralBisection.RelativeAutomatic.ParameterPrecision/)

**Tighter request test.** An alternative theorem encloses each parameter operation in an interval and tests the endpoints for every possible integer depth. A passing test proves success uniformly over the allowed rounding, and can certify requests beyond the worst-case precision bound. [Interval calculation](/explore/library/declarations/NLAlib.SpectralBisection.RelativeAutomatic.Request.enclose/) · [Endpoint checks](/explore/library/declarations/NLAlib.SpectralBisection.RelativeAutomatic.EndpointChecks/) · [Admission theorem](/explore/library/declarations/NLAlib.SpectralBisection.RelativeAutomatic.AdmittedRequest.certified/)

For example, take $n=4$, $\delta=2^{-40}$ and $a=0$ in exact arithmetic. The first target is $192\cdot2^{40}$, reached after 48 doublings. The resulting depth is $48+2+5=55$, above the configured maximum of $4+0+32=36$. A tighter accuracy request can therefore exceed a capacity even for a small matrix.
