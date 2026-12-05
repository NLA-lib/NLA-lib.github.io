# Explorer readability review for Shah and BGS

## Shah spectral bisection

| What readers encountered | Change |
| --- | --- |
| The title “Randomized, finite precision” gave little context in search. The method overview described the same recursion twice. | Named the implementation for Shah and the Hermitian eigenproblem, kept the old title as a search alias, and linked the method overview to the precision theorem. |
| Readers had to expand a definition and interpret 15 consecutive instructions to see the algorithm. | Put splitting, compression and reconstruction on the page. Grouped initialization, terminal cases, the split and reconstruction in the detailed definition. |
| The simple bit bound, its general forms, and the transfer to the stored output had similar labels. The metadata also selected a theorem already imported by declaration. The renderer suppressed that extra card. | Moved precision ahead of resource accounting, put the 104-bit example beside the theorem, explained the transfer premise and removed the redundant selection. Kept the two general reference results. |
| The combined work bound was a single wide polynomial. Its probability qualifier made the resource guarantee easy to misread. | Displayed the three scalar polynomials separately from the matrix cost. Distinguished the work and storage guarantees on every tape from the numerical guarantee with probability at least $1-\theta$. |
| The [standalone bit-count theorem](/explore/statements/f4d4d0ae-90be-549e-ada9-fcf1cc63b4af/) ended after three of four example inputs. The fourth appeared under Commentary, and readers had to work through a single paragraph to find the two precision conditions and the conclusion. | Put the diagonalization guarantee first, grouped the hypotheses, and displayed the two bit thresholds separately. Recalculated the four examples and paired each input with the NLAlib and Shah values in a single table. |

## BGS shifted QR, the small-block solver and dense Schur

| What readers encountered | Change |
| --- | --- |
| The shifted QR overview described the programs several times before offering the implementation list. BGS III was easy to miss because it lives under inverse iteration. | Put the program links first, ordered exact QR, rounded QR and dense Schur, and linked BGS III beside them with its role in shift selection and terminal blocks. |
| On BGS II and dense Schur, the choice of small-block solver affected statements throughout the page, but the selector came after the algorithm. The dense Schur introduction repeated bounds from one model even when the other was selected. | Put the selector beside the introduction and linked to precision, work and accuracy for the chosen model. Kept the bound for each solver with its own assumptions. |
| BGS II and III mixed long explanations with deeply indented pseudocode. Dense Schur packed routine names, contracts and guarantees into four columns. | Kept the control flow in short pseudocode blocks, explained the shift searches in prose, and listed each dense Schur stage with its routine, contract and guarantee. |
| Some standalone results referred to assumptions or a theorem “above.” Two eigenvalue results put the entire failure event in a single typeset equation, requiring horizontal scrolling to read a sentence. | Linked to the applicable machine model, solver contract or theorem. Wrote the equivalent success events as ordinary wrapping prose, retaining the probability, write restrictions and spectral-norm error. |

The edits retain the implementation URLs, statement UUIDs, formal bindings and model IDs.

## Verification

Checked all eight method and implementation pages at 390 and 1280 pixels with statements expanded. Both solver selections on BGS II and dense Schur showed the corresponding statements. The existing Shah precision bookmark opened the theorem. The rendered pages and edited statement sources passed the link check. The 104-bit example rounds up from 103.775 bits.
