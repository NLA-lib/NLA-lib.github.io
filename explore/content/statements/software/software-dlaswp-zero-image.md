---
kind: statement
id: software-dlaswp-zero-image
uid: 97efbf40-90b7-5f44-b5a1-05606bbcf90d
---

::: theorem decl:NLAlib.Fortran.RowSwaps.dlaswp_zero_image name="Return on a zero pivot increment"
Let $\mathbf{A}$ be any matrix encoded in the specified DLASWP caller layout, with its valid pivot-row interval, leading dimension and integer bounds. If the signed pivot increment is zero, then for every tape and external binding the whole generated routine terminates with

$$\mu_{\rm out}=\mu_{\rm in}.$$

No hypothesis on the contents of the pivot vector is needed.
:::
