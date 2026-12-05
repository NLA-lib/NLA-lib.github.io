---
kind: statement
id: entry-f4d4d0ae-90be-549e-ada9-fcf1cc63b4af
uid: f4d4d0ae-90be-549e-ada9-fcf1cc63b4af
---
::: theorem result:spectral-bisection-diagonalization-bits name="The bit count of Hermitian diagonalization"
Let $\mathbf{A}$ be the decoded Hermitian input of order $n\ge1$, with $\|\mathbf{A}\|_2\le R_0$ and $R_0>0$. Choose a tolerance $0<\varepsilon\le 2^{-15}$ and a failure probability $0<\theta\le1$.

Under the conditions below, with probability at least $1-\theta$, the decoded output $(\mathbf{U},\mathbf{d})$ of `NLAlib.eigh` has both properties.

- **Residual.** The reconstruction $\widehat{\mathbf A}=\mathbf{U}\operatorname{diag}(\mathbf{d})\mathbf{U}^{\mathsf H}$ satisfies $\|\mathbf A-\widehat{\mathbf A}\|_2\le 2\varepsilon R_0$.
- **Orthogonality.** Every singular value of $\mathbf{U}$ lies between $1-\varepsilon/3$ and $1+\varepsilon/3$.

**Machine and samples.** Assume `NLAlib.FloatMachine.IsAccurate` with unit roundoff $u>0$, nonnegative monotone matrix multiplication and QR error functions $\mu_{\mathrm{MM}}$ and $\mu_{\mathrm{QR}}$, and norm constant $c_{\mathrm N}\ge0$. The uniform and Gaussian samplers have measurable fibres and countable ranges. The ideal node samples are independent, each with law `NLAlib.eighSampleLaw` at dimension $n$. Stored parameters below denote their decoded values.

**Depth and sign iteration.** Take $\ell\ge\lceil\log_2(1/\varepsilon)\rceil+5$. To specify the admissible sign accuracy $\beta$, set

$$m=\min(n,\ell+1),$$

$$D=\sqrt{nm\min(n,\mathrm e)},$$

$$\widehat T=2\sqrt{2n}+\sqrt{\ln\frac{96nm}{\theta}},$$

$$\widehat\beta=\frac{(\ell-1)^2\varepsilon\sqrt{\theta}}{52\ell^2(2\ell-1)D\widehat T}.$$

Choose $\widehat\beta/(1+2^{-6})\le\beta\le\widehat\beta$. The sign-iteration cap must be at least $N_*$, the value of `NLAlib.newtonSchulzSteps` at the two arguments $\theta/(12n\ell(\ell+1))$ and $\beta/(16n)$.

**Precision in bits.** Write $p=\log_2(1/u)$ and set $\nu=4\mu_{\mathrm{MM}}(n)+10+10\sqrt n$. The first requirement is

$$\begin{aligned}
p\ge{}&\log_2\frac1\varepsilon+\tfrac32\log_2\frac1\theta\\
 &+\log_2(n\nu D\widehat T)+13\\
 &+\log_2(\ell(\ell+1))\\
 &+\log_2\frac{\ell^2(2\ell-1)}{(\ell-1)^2}.
\end{aligned}$$

The second requirement accounts for the chosen sign accuracy and the matrix primitives. Define

$$\begin{aligned}
C={}&4\mu_{\mathrm{QR}}(n)\\
 &+4\sqrt n(c_{\mathrm N}+1)\\
 &+2\mu_{\mathrm{MM}}(n)+1.
\end{aligned}$$

The required precision is

$$p\ge\log_2\frac{S+16C}{\beta},$$

where $S=2048(n+N_*+1)\nu$.

**Error floor and range.** For the absolute-error floor $\tau\ge0$, write $f=100n^{3/2}\tau$. Require both $f\le\sqrt{\theta/(8nm)}$ and $f\le\varepsilon\min(R_0,1)$. The range $\Omega$ must satisfy

$$2R_0+n+2\ell+\widehat T\le\Omega/16.$$

Note: **Examples in bits.** Set $\mu_{\mathrm{MM}}=\mu_{\mathrm{QR}}=1$, $c_{\mathrm N}=\sqrt2$, $\ell=\lceil\log_2(1/\varepsilon)\rceil+5$ and $\beta=\widehat\beta$. The NLAlib column gives the larger of the two precision thresholds above. Both columns show thresholds rounded to one decimal place. For an integer precision, take the ceiling of the unrounded threshold.

| $n$ | $\varepsilon$ | $\theta$ | NLAlib | Shah |
| ---: | ---: | ---: | ---: | ---: |
| 1 | $2^{-15}$ | 1 | 49.1 | 48.3 |
| 10 | $2^{-15}$ | 1 | 58.6 | 63.6 |
| 1000 | $2^{-15}$ | 1 | 74.9 | 94.5 |
| 1000 | $2^{-40}$ | $1/2$ | 105.4 | 124.0 |

**Comparison with Shah’s Theorem 4.2.** In the paper’s precision bound, let $K$ be the largest of $n^{3/2}\mu_{\mathrm{QR}}(n)$, $n^2c_{\mathrm N}$ and $n^{9/2}\mu_{\mathrm{MM}}(n)$. With $q=\log_2(1/\varepsilon)$, the bound is

$$\begin{aligned}
q &+\log_2 K+2\log_2 q\\
  &+\tfrac32\log_2(1/\theta)\\
  &+\log_2\log_2(nq/\theta)+23.
\end{aligned}$$

The NLAlib analysis uses a corrected probability bound for avoiding a bad shift, which introduces a third power of $\ell$. Its bit count has the form $q+\tfrac32\log_2(1/\theta)+O(\log n+\log q)$ under the growth assumptions of the comparison. For $n\le\ell$, the dimension factor in the first precision requirement scales as $n^{5/2}\max(\mu_{\mathrm{MM}}(n),\sqrt n)$ up to logarithmic factors.
:::
