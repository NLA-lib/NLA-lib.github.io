---
uid: 90f2cc0c-36d9-4ec0-8712-2f3f732e6ff7
kind: algorithm
id: stein-doubling
title: Stein doubling
summary: Double the number of terms in the solution series for a discrete Lyapunov equation.
status: ready
theory:
- matrix-equations
- matrix-norms
---

Given square matrices $\mathbf{A}$ and $\mathbf{Q}$ of the same order, seek $\mathbf{X}$ satisfying
$$\mathbf{X}-\mathbf{A}\mathbf{X}\mathbf{A}^{\mathsf{H}}=\mathbf{Q}.$$

## Implementations

{{ generated:implementations }}

The library defines a mathematical recurrence. This page has no certified execution or arithmetic budget.

## Recurrence

Start with $(\mathbf{P}_0,\mathbf{X}_0)=(\mathbf{A},\mathbf{Q})$. Compute both updates from the old pair.
$$
\mathbf{P}_{k+1}=\mathbf{P}_k^2,\qquad
\mathbf{X}_{k+1}=\mathbf{X}_k+\mathbf{P}_k\mathbf{X}_k\mathbf{P}_k^{\mathsf{H}}.
$$

## Mathematical analyses

{{ generated:analyses }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
