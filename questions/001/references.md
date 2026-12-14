# Literature & Provenance Log · Question 001

## Closest verified prior work

1. **Haugland, J. K., & Omland, T. (2026)** (online Nov 2025). *Shift-invariant transformations and almost liftings.* Cryptography and Communications, 18, 705–726.  
   DOI: https://doi.org/10.1007/s12095-025-00848-w  
   *Relevance:* Studies shift-invariant Boolean transformations that are close to bijective ("almost liftings") and their structural/cryptographic properties. Directly overlaps the ambient class of maps in Question 001; must be checked before any claim that Question 001 is unresolved.

2. **Schoone, J., & Daemen, J. (2024).** *Algebraic properties of the maps $\chi_n$.* Designs, Codes and Cryptography, 92, 2719–2743.  
   DOI: https://doi.org/10.1007/s10623-024-01395-w  
   *Relevance:* Analyzes the non-bijective behavior and preimage structure of even-width $\chi_n$ (where $2^{n/2}$ outputs are unreachable and $0^n$ has three preimages $0^n, (01)^{n/2}, (10)^{n/2}$, while odd-width $\chi_n$ is invertible). Explains why $\chi_n$ satisfies all conditions of Question 001 *except* the collision bound $|F_n^{-1}(y)| \le 2$.

3. **Daemen, J. (1995).** *Cipher and Hash Function Design Strategies Based on Linear and Differential Cryptanalysis.* Doctoral Dissertation, KU Leuven.  
   *Relevance:* Introduces the shift-invariant quadratic map $\chi$ used in Keccak/SHA-3, Ascon, and Subterranean, and analyzes its correlation/propagation properties.

## Background on automated mathematical discovery

4. **Colton, S., Bundy, A., & Walsh, T. (1999).** *Automatic Concept Formation in Pure Mathematics.* IJCAI 1999. https://ijcai.org/proceedings/1999/112  
5. **Colton, S., Bundy, A., & Walsh, T. (2000).** *On the notion of interestingness in automated mathematical discovery.* International Journal of Human-Computer Studies, 53(3), 351–375. https://doi.org/10.1006/ijhc.2000.0394  
6. **Schmidhuber, J. (2007).** *Simple Algorithmic Principles of Discovery, Subjective Beauty, Selective Attention, Curiosity & Creativity.* https://arxiv.org/abs/0709.0674  
7. **Romera-Paredes, B. et al. (2024).** *Mathematical discoveries from program search with large language models (FunSearch).* Nature, 625, 468–475. https://doi.org/10.1038/s41586-023-06924-6  

## Originality & open-status disclosure

- **Origin:** Formulated during a human–AI exploration of representation, compression, and empirical tension in cyclic quadratic Boolean transformations.
- **Novelty status:** `Unconfirmed`. While exhaustive testing confirms that neither $F_{n, n/2+1}$ nor any 3-consecutive-bit rule resolves Question 001 positively, a positive construction at support $r \ge 4$ or an impossibility proof via Fourier/Walsh–Hadamard analysis may follow from existing cellular-automata or Boolean-function literature (in particular Haugland & Omland, 2026).
