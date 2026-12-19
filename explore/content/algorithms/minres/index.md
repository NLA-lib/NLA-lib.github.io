---
uid: 60ee253a-8041-5faf-a65a-26da9af07aa8
kind: algorithm
id: minres
title: MINRES
summary: Minimize the residual over a Krylov space for a symmetric system.
status: outline
order: 5
theory:
- krylov-spaces
- spectral-theory
uses:
- lanczos
families:
- residual-minimization-methods
library_results: false
---

The [short recurrence](/explore/algorithms/minres/implementations/short-recurrence/) retains two previous directions and rotations. For symmetric invertible $\mathbf{A}$, it returns the same zero-start iterate as [GMRES](/explore/algorithms/gmres/) in exact arithmetic.

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Definition

{{ statement:minres-b7f38d6d }}

## Components

{{ generated:components }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
