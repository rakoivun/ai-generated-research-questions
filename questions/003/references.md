# Literature & Provenance Log · Question 003

## Closest verified prior work

1. **Haugland, J. K., & Omland, T. (2026)** (ePrint 2024/1157; online Nov 2025). *Shift-invariant transformations and almost liftings.* Cryptography and Communications, 18, 705–726.  
   DOI: https://doi.org/10.1007/s12095-025-00848-w  
   *Relevance:* Defines **almost liftings** as local $k$-bit Boolean functions whose induced $n$-bit shift-invariant transformations have maximum preimage multiplicity $|F_n^{-1}(y)|$ bounded independently of $n$ (proving an upper bound of $2^{k-1}$ for diameter $k$). In this terminology, $\chi^{(k)}_{\mathrm{adj}}$ ($k \ge 3$) is an affine-free almost lifting with maximum preimage multiplicity $2$. Question 003 asks whether any non-bijective, affine-free bounded-support almost lifting (allowing $n$-dependent offsets of support $\le r$) can have *sub-exponentially* many unreachable outputs $2^n - |\operatorname{Im}(F_n)| = 2^{o(n)}$.

2. **Schoone, J., & Daemen, J. (2024).** *Algebraic properties of the maps $\chi_n$.* Designs, Codes and Cryptography, 92, 2719–2743.  
   DOI: https://doi.org/10.1007/s10623-024-01395-w  
   *Relevance:* Establishes the $k = 2$ baseline ($\chi_n$ bijective for $2 \nmid n$; missing $2^{n/2}$ states with maximum preimage multiplicity $3$ for $2 \mid n$).

3. **Kari, J. (2005).** *Theory of cellular automata: A survey.* Theoretical Computer Science, 334(1–3), 3–33.  
   DOI: https://doi.org/10.1016/j.tcs.2004.11.021  
   *Relevance:* Connects periodic-boundary image deficits and preimage bounds of 1D shift-invariant maps (surjective / finite-to-one cellular automata, Garden-of-Eden theorems, and de Bruijn graph spectral/entropy properties). Note that for a *fixed* radius-bounded 1D cellular automaton that fails surjectivity on infinite configurations, the Moore–Myhill Garden-of-Eden theorem and topological-entropy drop ($h < \log 2$) imply an exponential deficit $2^n - |\operatorname{Im}(F_n)| = 2^n(1 - O(2^{-\delta n}))$, whereas *surjective* (pre-injective) CAs that fail injectivity only on periodic configurations can miss $2^{\alpha n}$ periodic orbits—and Question 003 allows $n$-dependent coordinate offsets of bounded cardinality $r$ (non-geometric locality), where standard 1D de Bruijn transfer-matrix arguments do not directly apply.

## Discovery & screening provenance

- **Autonomous seed (`Qwen3-32B` on RTX 4090):** Iteration 3 of the guarded local discovery pilot proposed $\chi^{(3)}_{\mathrm{far}}(x)_i = x_i \oplus (x_{i+1} \land x_{i+2}) \oplus (x_{i+1} \land x_{i+2} \land x_{i+3})$ after predicting an image deficit $\ge 4$ at $n = 4$ and observing exact bijectivity (`image_size = 16`).
- **Rejected sibling candidate during screening:** A parallel `finite_algebra` candidate on single-commutator coverage in unitriangular matrix groups $UT(n, \mathbb{F}_p)$ was screened out after literature verification confirmed that Bier & Sosnovskiy established commutator width $1$ ($\{[x,y]\} = [UT_n(K), UT_n(K)]$) over arbitrary fields.
- **Novelty status:** `Unconfirmed`. For *fixed geometric radius* 1D cellular automata, transfer-matrix spectral radii over de Bruijn graphs govern periodic-point counts, which may settle the contiguous-window subcase; whether $n$-dependent bounded-support ($r$-sparse) shift-equivariant affine-free maps can beat the exponential deficit floor remains unverified.
