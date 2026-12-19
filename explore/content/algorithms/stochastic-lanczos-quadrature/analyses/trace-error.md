---
uid: 231a0cef-6dab-41c0-bc72-91de3c16cdbf
kind: analysis
id: trace-error
algorithm: stochastic-lanczos-quadrature
title: Stochastic Lanczos quadrature error
summary: Separate the sampling error from the cost of approximating each quadratic form.
status: ready
order: 0
theory: [orthogonal-polynomials, random-matrices]
analysis_dependencies: [lanczos-quadrature/exact]
---

The number of probes and the number of Lanczos steps per probe control different sources of error.

## Fixed probe matrix

{{ statement:stochastic-lanczos-quadrature-64e42acf }}

The first term below is the error of the trace estimator with exact quadratic forms. Only the second term depends on how many Lanczos steps approximate each form.

{{ statement:entry-aa94b434-afe8-51dd-a7bb-bd57f4fdb619 }}

## Random probes

{{ statement:entry-554960d5-6a7b-55d7-8526-db61dfbda89c }}


## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
