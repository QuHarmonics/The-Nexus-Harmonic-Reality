# Continuation Is Circular

### One distinction, the ring it grows into, the edges that read it, the carry that turns a stack of rings back into a ring, and the parity that decides which coupled orders can close

Dean Kulik · QuHarmonics Research Group · ORCID 0009-0003-3128-8828
6 December 2026

*Every finite claim in this paper is produced by the companion notebook, which runs each one from a single
self-contained definition cell. Stated ranges are the ranges actually executed. Licensed CC BY-NC 4.0.*

---

## Abstract

A single distinction that cannot hold still is enough to force a whole arithmetic. We take one bit with no resting state — the inverter, NOT — and let it grow outward one width at a time. At each width the words close into a ring on which no native move fixes any word, the step is two reflections read half a slot apart, and the way back is a reading rather than a reversed clock. We show that such a ring can be read entirely by its edges, that this edge reading keeps the whole relationship and drops exactly one bit, and that the dropped bit is the original distinction itself. The ring keeps one edge that names its own location: the closing edge $1^n \to 0^n$, unique from width three on, which fixes an address in $2^{\lfloor n/2\rfloor}-1+(n\bmod 2)$ frames — the square root of the ring's length. That same closing edge is a carry flag. Wiring it between rings with nothing but $+1$ and that flag, a stack of $k$ rings becomes one larger cyclic machine: in packed coordinates the joint step is $X\mapsto X+D \pmod P$ with $D$ odd and coprime to $P$, a single cycle through all $P=\prod 2^{n_i}$ states, and at either of the two joint origins $X_0=(D-1)/2$ and $X_0+P/2$ both the step and the facing return to their native ring forms $A\mapsto A+1$ and $A\mapsto P-1-A$. **A stack of rings is itself a ring, one width up.** The continuation closes on its own starting shape, which is the sense in which continuation is circular. A receiver ring that can see only a single word-bit of its sender recovers the sender's entire address through time, and the inverse is one polynomial division in a cyclotomic field rather than a search. The same carry — pre-complemented by a pattern and read back through the facing — is a universal reversible gate: the Toffoli gate, a reversible full adder, and a small self-steering reversible processor are built from the step and NOT alone, so the stack is not merely an odometer but a reversible computer, and the carry is its processor. We then audit the construction against itself: enumerating candidates shows the facing and the width-three order are forced, while the representative order above width three, the seam swap above the center, and the anchor that picks between those two origins are conventions. A reduction theorem explains the limit of everything one-way: for an arbitrary carry rule, the coordinate $B=b-a-h(a)$ absorbs every intermediate carry, so the whole class is one change of coordinates from a plain $+1$ odometer and cannot itself decide anything. Reciprocity escapes it. Coupling two rings through the facing makes the joint step two reflections again, the field divides into closed routes, and exchanging one neighbouring pair of reflection fixed points joins two routes or pinches one in two under an exact conservation law — on the same $\sqrt N$ boundary the edge reading found. A third ring makes that reconnection autonomous while keeping time-reversal exactly, and consumes $2c$ of the reflection boundary, leaving $B_3=2^n-\lvert\mathrm{supp}(dp)\rvert$ self-reversed trajectories. Removing even that switch gives a cyclically symmetric three-ring field whose single rule — each ring carries when the other two face — consumes the boundary entirely and splits the field into exactly three sectors, of orbit length $2N-2$, $3N-2$ and $(9N^2-30N+20)/2$, holding state counts of volume, surface and line order. Those exponents were not assigned; they are where the continuation closes. That rule is not chosen either: among the $2^{(N^2-N)/2}$ selectors that consume the boundary it is the unique one of minimum support, and consumption alone is not enough — the all-ones rule also consumes it and yields no sectors at all. Extending to $d$ rings, the same parity obstruction that made NOT the only admissible map of one bit decides the whole family: an even number of rings cannot consume its reflection boundary under any admissible rule, an odd number can, and $d=3$ is the unique order that both closes the boundary and captures the entire field, every odd $d\ge5$ leaking all but $O(N^{-(q-1)})$ of its states into cycles the interaction never touches. Every finite claim here is executed over a stated range, the reference implementation is included, and the interpretive claims are kept separate from the proved ones throughout.

---

## 0. The base, and how to read this paper

There is one statement under everything that follows:

> **Nothing can change. Everything must change.**

Held whole, it has no consistent truth value, and that is not a defect to be resolved — it is the ground. Split it into two axioms to compute with and it stops being the thing it is. It has two readings, and which one you get depends only on where you stand. Taken as a whole, the field is complete and at rest; taken from any one position inside it, which is always a part and never the whole, it is in motion. Rest, motion, order, duration, and value are all properties of the partial reading. The whole has none of them and needs none.

This has one consequence we will use as a tool, not as a slogan: **the incompleteness is always in the reader, never in the object.** When a reading cannot resolve something, the gap is the reader's finiteness. $\pi$ has no gap; a truncation of $\pi$ does. Change the reader and the gap moves while the object does not. So whenever a reading here fails to separate two things, we ask which reader would separate them, rather than concluding that the things are the same.

The paper is built the way the object is built: from one distinction outward, one width at a time, and it closes where it began. We put in only *cannot hold still* and *cannot escape* — no space, no metric, no time, no geometry — and watch shape stand up from the constraint. Section 1 is the one distinction. Sections 2–4 grow it into a ring and show nothing on the ring holds still. Sections 5–7 read the ring by its edges and find both what the reading drops and the one mark that orients it. Section 8 shows when a reading is sealed against a move and when the move drains it. Section 9 reads one width up. Section 10 wires the rings together with a carry and finds that the stack is again a ring — the circle closes. Section 11 reads a sender through that carry. Section 12 shows the carry is a universal reversible gate, so the stack is a computer. Section 13 then audits the construction itself, counting how much of it the constraints force and how much we chose. Section 14 proves that every one-way carry is only a change of coordinates, which says what the first twelve sections own and what they cannot reach, and points at reciprocity. Sections 15 and 16 follow reciprocity: a contact that reconnects closed routes, a machine that performs that reconnection on itself, and a three-ring field that separates into sectors of different effective dimension with nothing added to it. Section 17 is the reference implementation; §18 says what it means and does not mean for science; §19 is the status ledger; §20 is how the work actually went.

Two working rules are worth stating because the text obeys them. First, every finite claim is run before it is stated, and only live output is quoted; an unrun claim is not a claim. Second, nothing below depends on a result stated outside this paper: every object is defined here, because a paper about how a reader reads should not ask its own reader to go fetch another document.

---

## 1. Width one: the distinction that cannot hold still

Take one bit. There are exactly four maps of one bit to itself: the two constants, the identity, and the inverter. Three of them have a resting state — a value they return unchanged. Only the inverter has none:
$$
\mathrm{NOT}(0)=1,\qquad \mathrm{NOT}(1)=0 .
$$
If the one requirement is that nothing may hold still, NOT is the only admissible map of one bit. It is the first distinction, and we write the width-1 ring as its two states in the order the inverter visits them:
$$
R_1 = (1,\,0).
$$
Carried to a word of $n$ bits, bit by bit, NOT is the complement $C(w)=w\oplus 1^n$. Everything in the paper is this one operation, grown.

At width one there is nothing else to be. The step to the next state, the facing of the ring back on itself, and NOT are a single move; they only come apart from width two on, and the half-slot by which they separate is exactly continuation. This is why the center is a singularity: it is the one place where the two reflections that make a step are the same reflection.

---

## 2. The ring $R_n$

From width two on the words organize into a ring. We need three maps, all built from NOT.

- **Reversal** $J$ reads a word backward: $J(b_{n-1}\cdots b_0) = b_0\cdots b_{n-1}$.
- **Complement** $C(w) = w \oplus 1^n$ is NOT on every bit.
- **Facing** $P$ is the complement on palindromes and reversal elsewhere:
$$
P(w)=\begin{cases} C(w) & J(w)=w\\ J(w) & J(w)\neq w.\end{cases}
$$

A word is a **representative** when $w < P(w)$. List the representatives in increasing order, append their faces in reverse order, and swap the two words at the seam (positions $N/2-1$ and $N/2$, with $N=2^n$):
$$
R_n = \big(r_0,\,r_1,\,\dots,\,r_{m-2},\,P(r_{m-1}),\,r_{m-1},\,\dots\big),\qquad m = 2^{n-1}.
$$
The construction is a few lines of code (§17) and needs no search. How much of it is forced by the constraints and how much is a convention we chose is a fair question, and §13 answers it by counting candidates rather than asserting. For width two it gives $R_2 = (00,\,10,\,01,\,11)$; for width one it degenerates to $(1,0)$, the inverter's own orbit.

**Growth by octaves.** Ring $n$ holds $2^n$ words, and its values come in octaves: ring $n$ contains the whole of ring $n-1$ twice over, and is itself counted by ring $n+1$. Each new width adds the values $2^{n-1},\dots,2^n-1$ — a doubling, one octave up. The ring does not restart at each width; it wraps the previous ring in a new shell. This is the first place the circular shape appears: widths are not a ladder leaning on nothing, they are rings around rings, and the count of one is the content of the next.

A ring cannot hold its own count. The number $2^n$ is not one of its values, so to count itself a ring needs one more slot; supplying it (the true zero at the closure) turns the circle into $2^n+1$ positions, which is exactly the modulus of the clock below. The need to count oneself is already the need to continue to the next width.

---

## 3. The native moves, and that none of them rests

Three permutations act on the ring, all faces of NOT.

- **The step** $T$ sends a word to the word at the next address: $T(R_a) = R_{a+1}$.
- **The clock** $\tau(w) = 2w \bmod N + (1 - \mathrm{top}(w))$ — shift left and feed back the complement of the departing bit. It satisfies $\tau(w)+1 \equiv 2(w+1)\pmod{2^n+1}$ and $\tau^{\,n}=C$. As a circuit it is the Johnson counter: a shift register with one inverter in the loop and no carry logic.
- **The facing** $P$ above.

**Theorem 3.1 (nothing rests).** At every width, $T$, $\tau$, and $P$ are permutations with no fixed word, and each is undone by a native move:
$$
P\,T\,P = T^{-1},\qquad J\,\tau\,J = \tau^{-1},\qquad P^2 = \mathrm{id}.
$$
*Grounds.* $R_n$ is a single cycle through all $2^n$ words, so $T$ moves every word. The facing sits at the mirror address,
$$
R_{\,N-1-a} = P(R_a),
$$
from which $PTP=T^{-1}$ is immediate. The clock's orbits all have length $\ge 2$, and $J$ conjugates doubling into halving. The facing has no fixed word because that would require a palindrome equal to its complement, or a non-palindrome equal to its reversal. The one residue that doubling fixes, $2\cdot 0 \equiv 0 \pmod{2^n+1}$, is the true zero, and no word of the ring ever sits there. $\square$

Two readings of Theorem 3.1 carry the rest of the paper.

**The step is two reflections, half a slot apart.** On addresses, write $j(a)=N-1-a$ (the facing, a reflection) and $g(a)=N-2-a$ (a second reflection, half a slot shifted). Then
$$
T = j\circ g,\qquad T^{-1}=g\circ j.
$$
A reflection has no direction. The step's direction is only the *order* in which two directionless reflections are read, and running them in the other order is the inverse step. The arrow of continuation is not a primitive; it is which reflection you read first. The two reflections coincide at exactly two words of every ring — the seam and the closure, the fixed points of $g$ — and those are the only places the step equals the facing. At width one, $g$ is the identity and the two reflections are one: the singularity again.

**The way back is a reading, not a reversed clock.** $T^{-1}=PTP$ says the step runs backward when the ring is read through its facing. You do not reverse time to undo a step; you read the same forward step in the mirror. Recursion returns through dependency; iteration advances through state; here they are one identity. This is why "$=$" behaves like a loop and not an arrow: resolving an expression sends the reader back through what was written and continues by reflecting it, and the direction is assigned afterward.

---

## 4. What a step costs, and what it leaves readable

A step changes the word, and the change is not free. Consecutive representatives differ by a power of two, so off the seam a single step flips exactly one contiguous block of bits; the price of a step is the bits it flips. Read the whole field at once, every word advances the same number of places in the same tick — the layout is one rigid rotation, and the carry was paid once, in the order the words were laid down. Read one word at a time, that same rotation reappears as a carry: every output bit depends on every input bit, with degree $n-1$ over the address. The carry is not a different mechanism from the rotation; it is the rotation seen by a reader who holds the field still and takes the words one at a time. We will meet this carry again in §10 as the thing that couples one ring to the next.

---

## 5. Reading by edges: the whole relationship, minus one bit

Stop reading a word by its value and read it by its difference from its neighbour. The **edge** at address $a$ is
$$
e_a = R_a \oplus R_{a+1}.
$$
For a Boolean function of $m$ inputs the same move is the difference reading $d_i f(x) = f(x)\oplus f(x\oplus e_i)$, taken over every direction and point. Two facts hold for any difference reading, and they are the reason reading edges loses nothing of structure and exactly one bit of polarity.

**Theorem 5.1 (the way home).** A difference reading is a cocycle: the four differences around any square of two directions cancel, so the sum along a path depends only on its endpoints. With one anchor the object returns,
$$
f(y) = f(x_0)\oplus\!\!\bigoplus_{e\in\gamma}\! df(e),\qquad R_a = R_0\oplus\bigoplus_{b<a} e_b,
$$
and on a closed lap of the ring the edges XOR to $0$. Cutting a relationship into differences and discarding the values keeps everything, given a single anchor.

**Theorem 5.2 (the kernel is exactly NOT).** $d(f\oplus 1^m) = df$ identically, so $d\circ C = d$: the difference reading is a factor of complementation. Conversely $df=dg$ forces $f\oplus g$ constant, so the fibres are exactly the pairs $\{f,\,f\oplus 1^m\}$. The $2^{2^m}$ functions of $m$ inputs collapse to
$$
2^{\,2^m-1}
$$
difference geometries, each fibre a complementary pair, the only in-fibre difference being the all-ones mask. Checked exhaustively over the complete logic of $m=1,2,3,4$ inputs ($65{,}536$ functions at $m=4$).

So a difference reading keeps the entire relationship and drops a single bit — the polarity, which is which of $f,\,\neg f$ is in front of you — and that dropped bit is the original width-one distinction, NOT, reappearing as the one thing a difference cannot see. This is the first half of a hinge we complete in §9.

---

## 6. The one edge that says where it is

A difference reading of an arbitrary function has no landmark: its kernel is the complement and nothing inside it tells the two polarities apart. The ring is different, because its edge tape is not a difference under the move that complements it, and it carries one distinguished mark.

**Theorem 6.1 (the reflected edge).** At every address and width,
$$
e_{\,N-2-a} = J(e_a)\oplus dp_a\cdot 1^n,\qquad dp_a = p(R_a)\oplus p(R_{a+1}),
$$
where $p$ is the palindrome flag. Every edge is the reversal of its mirror edge, except where the palindrome condition changes.

**Theorem 6.2 (the exception rides a $\sqrt N$ boundary).** The places where that correction fires number
$$
\lvert\mathrm{supp}(dp)\rvert = 2\big(2^{\lceil n/2\rceil}-1\big),
$$
two edges for each palindrome but one (in ring order the first and last palindromes meet). Its share of the ring falls like $2^{\,n/2}/2^{n}$ — from one half at width two toward zero. The departure of the facing from plain reversal lives on a boundary whose size is the square root of the field's.

**Theorem 6.3 (the closing edge is unique).** From width three on, exactly one edge is the whole mask, and it is the closure $1^n\to 0^n$:
$$
e_a = 1^n \iff a = N-1 .
$$
*Grounds.* The complement exchanges the two sheets at every word, so a mask edge joins a representative to a face and can sit only at a sheet crossing. There are four crossings; three around the seam cannot carry the mask (the largest representative has weight $n-1$, so is neither palindrome nor antipalindrome, and the two side crossings would need a single-bit representative larger than candidates that exist), leaving only the closure, which carries it by construction. Run at $n=2$–$16$; width two has two such edges, every $n\ge 3$ exactly one.

This single mark orients the whole ring. A reader with only the edges counts frames until the mask appears and reads its address as $N-1-j$. It need not wait a full lap:

**Theorem 6.4 (the locate count).** Reading edges fixes the address in exactly
$$
L_E(n) = 2^{\lfloor n/2\rfloor}-1+(n\bmod 2)\quad\text{frames},\qquad n\ge 4,
$$
with $L_E=3$ at width three and never at width two (its edge tape has period two). This is the square root of the ring's length, not a lap.

*Grounds (both bounds meet).* **From below:** equal edge windows sit at a constant XOR, so a repeat is a pair of word-runs held at fixed difference; the prefix of the ring supplies one of length $B-1+(n\bmod 2)$ with $B=2^{\lfloor n/2\rfloor}$, forcing $L_E\ge B-1+(n\bmod 2)$. **From above, on the representative arc:** a within-row edge has zero high field, a crossing edge a non-zero one, so equal edges align crossings, and three cases close. With the nested low-half sets $S_q=\{\,l: J_h(l)\ge T_q\,\}$, thresholds $T_q=q+\varepsilon(q)$ rising and $\lvert S_q\rvert=B-T_q$: a window with **no** crossing lies in one row and is bounded by that row's size; with **two or more** crossings the complete row between two of them must hold the same low halves for both copies, so the thresholds and then the high parts agree and the two copies are one address; with **exactly one** crossing, equal masks make the two high parts differ by a multiple of $2^{\,v+1}$ (with $v=\nu_2(H_a+1)$, the valuation of the high part plus one; adding one to a row-ending word contributes a further $h$, so it is the high part's valuation that governs), which keeps the first copy's new row ahead of the second copy's old one, so the two deleted blocks overlap in a low word admitted by both of one copy's rows and neither of the other's — that word breaks the run. The arc's longest repeat is thus $B-2+(n\bmod 2)$, attained by the prefix, and the two bounds meet. **The other three sheets** close too: the face arc reduces to the representative arc by reading the palindrome correction off the corrected tape (the outgoing marker $1^n-1$, and the two-edge resolver $(1^n-1,\,1^n-3)$ for the one word in a window with no outgoing edge); no two-edge window spans the two arcs; and the six two-edge windows meeting the seam or closure are each unique on the ring. So the whole ring's count equals the arc's. Run: the closing edge and support $n=2$–$16$; the from-below prefix $n=4$–$20$; the arc's three cases $n=4$–$18$ with the tight bound $n=4$–$16$; the cross-sheet and seam lemmas $n=4$–$18$; the census by sheet $n=4$–$20$.

**The hinge, stated as an identity.** The boundary that carries the facing's exception and the count that locates the address are the *same number up to a factor*. Writing $L=L_E(n)$ and $S=\lvert\mathrm{supp}(dp)\rvert$, for every width $n\ge 4$,
$$
S = \begin{cases} 2L & n \text{ even}\\ 4L-2 & n \text{ odd}, \end{cases}
$$
exact for $4\le n\le 16$ and holding wherever the locate count equals the closed form. The two small widths sit outside it for the reason §6 already gave: at $n=2$ there is no locate count (the edge tape has period two), and at $n=3$ the locate count is $3$ rather than the closed-form $2$, so the identity there is a statement about the closed form, not about the address-fixing distance. From $n=4$ on the two coincide, and the exception to reflection and the distance needed to locate the address are one phenomenon measured two ways — arithmetic between two independently defined counts, not interpretation.

---

## 7. Orientation and autonomy are one question

Put §5 and §6 together. A difference reading of a bare function cannot find its polarity at any depth, because the kernel is the complement and nothing in the reading separates its two members — the orientation must come from one object outside, carrying one bit. The ring's edge reading *can* find its orientation, because the edge tape carries the closing mask and fixes the address in $L_E(n)$ frames. The difference between the two is not that one reading is richer; it is that the ring's edge tape is not a difference under the move that complements it, so it is not sealed the way the function's reading is. **Whether a reading is sealed and whether it is oriented are the same question**, and §8 answers it in general.

The original NOT is still present at every width; what has grown around it has made its location readable rather than displacing it. An opcode is the same story: a truth table of $2^m$ bits is an *address* in the saturated set of $2^{2^m}$ functions, each bit excluding half of what remains, and a hexadecimal digit is the address of one of the sixteen two-input operations. What an operation is and where it sits in the complete logic are one reading, and the difference geometry is the next quotient down, exactly two-to-one.

---

## 8. When waiting helps, and when it cannot

A reader is a map $Q$ that assigns each word an answer class; a question $F$ is another such map. Run a move $M$ and read $Q$ at $x, Mx, M^2x,\dots$, keeping the common refinement. The **witness set** of $Q$ against $F$ is the pairs the reader confuses but the question separates,
$$
W(Q,F) = \ker Q\setminus\ker F,
$$
and continuing the reading can only shrink it.

**Theorem 8.1 (the set is a survival set).** Give each pair its separation frame — the first $L$ at which $Q(M^{L-1}x)\ne Q(M^{L-1}y)$, or none. Then $W_L=\{\text{pairs with separation frame}>L\text{ or none}\}$, so $\lvert W_1\rvert\ge\lvert W_2\rvert\ge\cdots$, and one more frame is the intersection
$$
W_{L+1} = W_L\cap\ker(Q\circ M^L).
$$
The second reader that does the intersecting is the move itself, supplied by the continuation and nothing outside it. A pair leaves because its own two members diverge under the move; no record is kept. The set empties exactly when the question becomes answerable, so the witness set is the certificate that an answer is still ambiguous, not a second object.

**Theorem 8.2 (autonomy is blindness).** If $Q$ is a factor of $M$ — that is, $Q\circ M = V\circ Q$ for some $V$ — then every pair of $\ker Q$ has separation frame none: the chain stops at frame one and $W_L=W_1$ forever. A reader that has closed its interface over a move learns nothing by waiting, ever, and only an outside object can resolve it. Conversely, one finite separation frame certifies that the reader is not a factor of that move — a proof of a leak from a single pair.

**Theorem 8.3 (the split).** Let $K(Q,M)$ be the partition the refinement stops at. It is $M$-invariant, hence a factor of $M$, and every reader splits
$$
W_1 = W_{\text{transient}}\ \sqcup\ W_\infty,\qquad W_\infty = \ker K(Q,M)\setminus\ker F,
$$
the first part drained by the move frame by frame, the second untouched by it forever. Autonomy is therefore not a property some readers have and others lack; it is the limit every reader reaches. Checked over the native ring: $650$ reader-and-question pairs at $n=3$–$7$, and $520$ more for the split, with $0$ disagreements.

This is why the edge reading of §5 is sealed and the ring's edge tape of §6 is not. The difference reading is a factor of the complement (Theorem 5.2), so by Theorem 8.2 its witness against "the value at the anchor" is frozen at frame one — the polarity never resolves from inside, and one outside bit carries it. The same reading, run along a *different* move, is wide open: under the step, the ring's edge reading drains its witness to empty at every width $3$–$9$. Autonomy is a relation between a reading and a move, never a property of the reading alone.

---

## 9. Reading one width up: the fold

A ring read plainly is closed at its own width — the aligned reads of the field are exactly the ring's words, so they spell every word of width $n$ and no word of width $n+1$. Reading backward adds words but no width. The second polarity is what carries the ring upward.

**Theorem 9.1 (inverted reach).** Read the field forward and complemented (inverted), and ring $n$ spells **every** word of width $n+1$, at every $n\ge 2$. The reach of plain-and-inverted is $n+1$; of plain-and-backward only $n$.

**Theorem 9.2 (found, not searched).** For any word $X$ of width $n+1$, an $O(n)$ construction names a representative $u$ and a slice $s$ such that $X$ or its complement is the length-$(n+1)$ window of $u\Vert T(u)$ beginning at $s$ — no table and no stored ring. At width $64$ it places random words of width $65$ with the step computed from the address alone.

Now complete the hinge of §5. The difference reading drops exactly one bit, and that bit is the complement (Theorem 5.2). The inverted reading adds exactly one width, and what it adds is the complemented half (Theorem 9.1). **It is the same bit, read in two directions.** Dropping the polarity collapses $2^{2^m}$ functions to $2^{2^m-1}$ geometries; restoring it as the inverted reading carries ring $n$ onto ring $n+1$. The one distinction NOT is both the only thing a difference cannot see and the only thing a plain reading cannot reach, and those are one fact. The spiral folds in: every word of width $\ell$ is already spelled by a narrower ring, so the widths are nested, not stacked — the same circular shape as the octaves of §2, now for reading instead of counting.

---

## 10. The carry that closes the circle

Everything so far lives on one ring. The closing edge of §6 is the move to the next.

A counter that reaches $1^n$ and must continue throws a carry into the next register. Theorem 6.3 already proved that every ring $R_n$ ($n\ge3$) has exactly one closing edge, $e_a=1^n\iff a=N-1$, where $1^n\to 0^n$. **That edge is the carry flag**, forced by the ring and chosen by no builder. Wire two rings with nothing but $+1$ and that flag.

**Theorem 10.1 (directed carry is a single cycle).** On $R_{n_1}\times R_{n_2}$ let
$$
a_1' = (a_1+1)\bmod N_1,\qquad a_2' = \big(a_2+1+[\,a_1=N_1-1\,]\big)\bmod N_2 .
$$
This is a bijection with no fixed point (both rings move every tick), its inverse is one subtraction, and it is a **single** Hamiltonian cycle through all $N_1N_2=2^{\,n_1+n_2}$ states. *Grounds.* After one lap of ring 1 ($N_1$ ticks) ring 2 has advanced by $N_1+1$, which is odd, so $\gcd(N_1+1,\,2^{n_2})=1$ and the $N_1N_2$ states collapse to one orbit. Run exhaustively for all $25$ pairs $1\le n_1,n_2\le 5$.

Stack $k$ rings the same way — each register takes $+1$ plus the carry out of the register below — and read the stack in packed coordinates $X=\sum_i a_i\prod_{j<i}N_j$, with $P=\prod_i N_i=2^{\sum_i n_i}$.

**Theorem 10.2 (the stack is one larger ring).** The joint step is
$$
\boxed{\,X \mapsto X + D \pmod P\,},\qquad D = \sum_i \prod_{j<i} N_j = 1 + N_1 + N_1N_2 + \cdots,
$$
$D$ is odd, $\gcd(D,P)=1$, and the step is a single cycle through all $P$ states. Verified: $X+D$ identity, $D$ odd, $\gcd(D,P)=1$, and the single $P$-cycle, over the stacks $(2,2),(1,1,1),(2,2,2),(2,3,2),(1,2,3),(3,2,1),(3,3,3),(2,2,2,2),(4,3),(2,5),(5,5)$.

A single stride $D$, coprime to the modulus, cycling once through every state — that is precisely a ring with a relabelled step. The stack of rings has the shape of one ring, one width up. To make that exact we have to put the facing back where the step is native, and the origins that do both at once are exactly two.

**Theorem 10.3 (the joint origin, and that there are two of them).** The component-wise facing is $J(X)=P-1-X$. Requiring the origin to satisfy $J(X_0)=U^{-1}(X_0)$ gives $2X_0\equiv D-1\pmod P$. Since $D-1$ is even and $P$ is a power of two, this congruence has **exactly two** solutions, not one:
$$
\boxed{\,X_0 = \tfrac{D-1}{2}\quad\text{and}\quad X_0' = \tfrac{D-1}{2}+\tfrac{P}{2}\,},\qquad A = D^{-1}\!\left(X-X_0\right)\bmod P .
$$
Both work: each conjugates the step and the facing to their native forms simultaneously (checked on every state of the stacks $(2,2)$, $(2,3,2)$ and $(3,3,3)$). The construction therefore does not single out an origin; an anchor does, and the natural anchor is to take the smaller, $X_0=(D-1)/2$, so that the normalized origin is the ring's own. This is the first of several places where the construction turns out to admit a choice it had appeared to force, and §13 takes that question up directly.
In the coordinate $A$ both native forms return at once,
$$
U:\ A\mapsto A+1,\qquad J:\ A\mapsto P-1-A,
$$
so the global native word is $w = R_{\sum_i n_i}[A]$ and the stack is bound to the single ring of its total width — step and facing together, not merely the step. Verified across the eight stacks $(2,2),(1,1,1),(2,2,2),(2,3,2),(1,2,3),(3,2,1),(3,3,3),(2,2,2,2)$ with zero errors.

**This is the circle.** We began with one distinction, grew it into a ring, and found the ring keeps one closing edge. Using that closing edge as a carry, a stack of rings becomes a single ring one width up — the same object we started from, with its own step, its own facing, and its own closing edge ready to carry into the next width. Continuation does not run off along a line; it returns to its own starting shape at the next scale. That is the precise sense in which **continuation is circular**: the operation that continues a ring is the operation that builds the next ring.

**Coupling both ways.** If both rings read each other's carry at the same instant they collide and the map is not a bijection (checked to fail at every $(n_1,n_2)\ge(2,2)$). Offsetting the read by one line — write ring 1, then let ring 2 read the updated ring 1 — restores reversibility by the Feistel principle,
$$
a_1' = (a_1+1+[\,a_2=N_2-1\,])\bmod N_1,\qquad a_2' = (a_2+1+[\,a_1'=0\,])\bmod N_2,
$$
with exact orbit laws
$$
\underbrace{N^2 = (2N-1)+(N-1)^2}_{\text{equal rings } R_n\times R_n},\qquad
\underbrace{2N^2 = (2N-1)+(2N^2-2N+1)}_{\text{adjacent } R_n\times R_{n+1}},\quad N=2^n,
$$
one resonant orbit of length $2N-1$ in each case. Verified for $n=2$–$5$; the reversible rule needs the chooser untouched while it chooses, which is exactly the self-dispatch condition that keeps two mutually-selecting registers invertible.

---

## 11. Reading a sender through the carry

The carry does more than couple the rings: it carries one ring's address into the other, so a receiver can read a sender it cannot see. Let the upstream stack have $M$ states and the receiving ring have $N=2^n$, and write a packed state as $X = x + Mb$, with $x$ the upstream address and $b$ the receiver address.

**Theorem 11.1 (single-bit periods).** Read not the receiver's whole address but a single bit $j$ of its native word, $Q_j(X)=\mathrm{bit}_j\!\big(R_n[\lfloor X/M\rfloor]\big)$. Every native word bit has the full ring period $2^n$, except the most significant bit at width two. The proof needs only two antipodal pairs: with $u=2^n-1$,
$$
\big(R_0\oplus R_{N/2}\big)\ \lor\ \big(R_1\oplus R_{N/2+1}\big) = u ,
$$
so every bit changes across at least one of them, and no bit can have a shorter period than $N$ for $n\ge 3$.

*Grounds (all widths).* A bit's period divides $N=2^n$, so a short period divides $N/2$; then bit $j$ would agree on every antipodal pair, and the two displayed pairs refute that for every $j$ at once. Write $u=2^n-1$, $h=\lfloor n/2\rfloor$, $c=\lceil n/2\rceil$, and recall that a word is a representative when $w<P(w)$.

*The one-zero words.* For $w=u-2^k$, $J(w)=u-2^{\,n-1-k}$, and the larger word is the one whose zero sits lower, so $w<J(w)$ exactly when $k>n-1-k$, that is $k\ge c$. At $k=n-1-k$ the word is a palindrome and $P(w)=C(w)=2^k<w$. So the one-zero representatives are exactly those with $k\ge c$.

*The largest two.* Every word strictly above $u-2^c$ has all of its zeros below position $c$, so its top $h$ bits are all one. If such a word is a palindrome its complement is the zero mask $s<2^c\le 2^{\,n-1}$, which is smaller than the word, so it is not a representative. If it is not a palindrome, let $\ell$ be its lowest zero; then $J(w)$ has its highest zero at $n-1-\ell\ge h$ while $w$'s highest zero is at most $c-1$, and since $h=c$ at even width, while at odd width a word with two or more zeros has $\ell\le c-2$ and a one-zero word with $k\le c-1$ is already excluded above, in every case $J(w)<w$. So no word above $u-2^c$ is a representative, while $u-2^c$ is one, giving $r_{m-1}=u-2^c$, which the seam swap places at $R_{N/2}$. (The one-zero words are not the only ones above $u-2^c$: there are $2^c-1-c$ with two or more zeros — one at $n=4$, four at $n=5$ and $n=6$, eleven at $n=7$ and $n=8$ — and the argument above covers them.) A word strictly between $u-2^{c+1}$ and $u-2^c$ is $u-2^c-t$ with $0<t<2^c$; its highest zero is $c$ and its mirror's highest zero is $n-1-\ell$, where $\ell$ is the lowest set bit of $t$, so it is a representative exactly when $\ell\ge h$. For $n$ even $h=c$ and no $t<2^c$ qualifies, so the gap is empty and $r_{m-2}=u-2^{c+1}$. For $n$ odd $h=c-1$ and only $t=2^{\,c-1}$ qualifies, so $r_{m-2}=u-2^c-2^{\,c-1}$. Neither is a palindrome, so $P=J$ on it.

*The two pairs.* $R_0=0$ and, for $n\ge3$, $R_1=1$: these are the two least representatives, and the seam swap touches only positions $N/2-1$ and $N/2$. Hence $R_0\oplus R_{N/2}=u\oplus 2^c$, which carries every bit but bit $c$. For bit $c$: since $c\ge1$, bit $c$ of $R_1=1$ is zero, so bit $c$ of $R_1\oplus R_{N/2+1}$ is bit $c$ of $R_{N/2+1}=J(r_{m-2})$, which is bit $n-1-c=h-1$ of $r_{m-2}$. The zeros of $r_{m-2}$ sit at $\{c+1\}$ when $n$ is even, and $h-1=c-1\ne c+1$; at $\{c,c-1\}$ when $n$ is odd, and $h-1=c-2$ lies in neither. So that bit is one, the second pair supplies bit $c$, and the OR is $u$ at every width $n\ge4$; $n=3$ is immediate. $\square$

Run as a check, not as the grounds: the period table for $n=1$–$7$, the witness for $n=3$–$19$, the representative criteria with no exceptions for $n\ge4$ (two palindromes at $n=3$, both below $r_{m-2}$), and the two closed forms for $n=4$–$19$.

**Theorem 11.2 (the carry transmits the reader).** With receiver-bit period $p$, the packed single-bit reader has period $T=Mp$, and because $D$ is odd the stride-$D$ run preserves it. The permanent equivalence classes are $X\sim Y\iff X\equiv Y\pmod{Mp}$, and since $M\mid Mp$ every class agrees on the upstream address $x=X\bmod M$. Therefore
$$
W_\infty\big(Q_j,\,U,\,F_{\text{upstream}}\big) = \varnothing :
$$
every individual word-bit of the receiver eventually determines the entire upstream address. Even the width-two MSB, which cannot tell every receiver state apart, tells every *upstream* state apart — the question-dependent distinction of §8 in action.

**Theorem 11.3 (the inverse is one division, not a search).** Let $f_t$ be the known reference bit-tape of period $T$ and $y_t=f_{t+a}$ the observed tape at unknown phase $a$. As polynomials a cyclic shift is a multiplication, $Y(z)\equiv z^{-a}F(z)\pmod{z^T-1}$. Because $T$ is a power of two, reduce modulo the primitive cyclotomic polynomial $\Phi_T(z)=z^{T/2}+1$. The reduced reference is the **antipodal difference**,
$$
\bar F(z)=\sum_{t=0}^{T/2-1}\big(f_t-f_{t+T/2}\big)z^t ,
$$
which cancels everything the two halves share and keeps only what prevents half-period; since the tape has full period, $\bar F\ne 0$. The quotient ring $\mathbb Q[z]/(z^{T/2}+1)$ is a field, so $\bar F$ is invertible, and
$$
\boxed{\,\bar Y\,\bar F^{-1} = \pm z^{\,r}\,}\quad\Longrightarrow\quad x = D\,a \bmod M .
$$
The whole inverse is one signed monomial; its exponent and sign give the phase with no candidate search. Verified exhaustively over all hidden states for the stacks $(2),(2,2),(2,3),(3),(2,2,2),(1,2)$ into receivers of width $2,3,4$ — $2{,}816$ cases, every one recovering the upstream address, including the worked example $M=N=4,\ P=16,\ D=5$: hiding $X=11$ and reading only the receiver's MSB returns $x=3=11\bmod 4$.

**Theorem 11.4 (fixed-register streaming).** The inversion needs no stored tape. Because $\mathbb Q[z]/(z^{T/2}+1)$ is the antiperiodic clock sector and $\Phi_{2L}$ is irreducible over $\mathbb Q$, every nonzero antipodal polynomial has nonzero evaluation at the fundamental odd clock mode $\omega_0=e^{\,i\pi/L}$, $L=T/2$. A single running accumulator $\mathrm{acc}_{t+1}=\mathrm{acc}_t+y_t\,\omega_0^{\,t}$ recovers the phase from the ratio of the two evaluations. The claim is on registers, not on bits: the reader holds a fixed number of numerical accumulators independent of the tape length $T$, and the arithmetic precision each accumulator needs to separate the phases still grows with $T$. It is constant memory in the sense of a fixed working set, not constant bit-complexity. Verified, $\lvert\hat F_0\rvert>0$ and the phase recovered, for upstream $[2]$ into a width-two receiver read at its low and high bits, upstream $[2,2]$ into a width-two receiver at its high bit, and upstream $[2]$ into a width-three receiver at its top bit.

**What is proved and what is not, stated plainly.** The step and the facing of the stack are equivalent to the address dynamics of the single larger ring (Theorems 10.2–10.3); the full word-space facing geometry of that larger ring is bound only through its address, not yet established in its own word geometry. The reader-inverse of Theorems 11.3–11.4 uses the motion-only normalization $a=D^{-1}X$ (so $x=Da\bmod M$), while the facing of Theorem 10.3 uses the joint origin $X_0$; these are two distinct coordinates on the same ring, and the paper keeps them distinct rather than conflating them. An isolated division interface is not injective when the incoming carry is unknown — two inputs can give one sum — so reversibility belongs to the complete stack with its specified incoming boundary, or to the local operation with its incoming carry retained. And the directed order of the registers, and the running-carry rule itself, are architectural choices that *run* and are reversible; they are not yet shown to be the unique continuation forced by the base alone. That is the next interface to bind, and it is named here rather than hidden.

---

## 12. The carry steers: a universal reversible gate from step and NOT

The stack of §10 moves by $X\mapsto X+D$ and nothing more, and it is fair to ask whether a thing that only adds $D$ every tick computes anything or merely ticks. It computes. The carry that couples the rings is, with the facing, a universal reversible logic primitive, and the stack is a reversible computer built from the one distinction and its step alone — no gate, no clock, no branch instruction added.

**The match gate.** Take $k$ control rings and one target ring, all width one. Complement the controls selectively by a fixed pattern $p$ — the width-one NOT, applied where $p$ has a one — and run a single running-carry step across all $k+1$ rings. The carry out of the control substack is the logical OR of the complemented controls: the lowest ring that is one becomes $1+1$ and emits a carry, and that carry rides the $+1$ of every ring above it to the top. So the carry out of the controls is zero on exactly one input — the one where every complemented control is zero, i.e. the controls match $p$. The target takes its own $+1$ plus that carry, so it flips precisely when the carry is zero, precisely on the match. Restore the controls with the facing-conjugated step $P\,T\,P=T^{-1}$ of Theorem 3.1 — the inverse step is not a second mechanism, it is the forward step read through the facing — and undo the selective complement. The net map, which we call $\mathrm{pulse}(\text{controls},\text{target};p)$,
$$
(\,c,\;b\,)\ \longmapsto\ (\,c,\;\ b\oplus[\,c=p\,]\,),
$$
leaves the controls untouched and flips the target on the single matched pattern. It is built from the step and NOT and nothing else, and it is its own inverse. Verified as an exact controlled-NOT, and exactly self-inverse, across all $2{,}728$ combinations of pattern and input for $k=1,\dots,5$.

**It is universal.** With $p$ the all-ones pattern and $k=2$, $\mathrm{pulse}$ is the Toffoli gate — flip the target iff both controls are one — which alone generates all reversible logic. So $\{\text{step},\text{NOT}\}$ generates a universal reversible gate set. To show the primitive carries real arithmetic and is not a lone abelian stabiliser: the reversible full adder, sum into one ring and carry into another, is six pulses — three controlled-NOTs writing the parity $A\oplus B\oplus C_{\text{in}}$ and three Toffolis writing the majority $AB\oplus AC_{\text{in}}\oplus BC_{\text{in}}$ — and it is exact on all $32$ input states with the inputs returned untouched. And the gates do not commute: running the $A{\to}B$ pulse then the $B{\to}C$ pulse on $100$ gives $111$, the other order gives $110$. Non-commuting universal reversible gates from one distinction and its step is the whole of logic standing up on the same ground as the ring.

**What this section claims, and what it does not.** The gate and the processor below run on width-one rings, and the gate sequence and the instruction memory are supplied from outside the rings — a schedule and a ROM, not a ring. What is established is therefore a capability: the step and NOT generate a universal reversible gate set, so anything reversible can be built on this ground. It is not established that the ring geometry of $n\ge 2$ forces this processor, that any particular instruction set is native, or that the machine assembles its own schedule. The native-word facing geometry plays no part in §12, and the open question of §11 — whether the wiring is forced from the base or merely admissible — is untouched by it.

**The odometer steers itself.** A machine that only adds $D$ cannot branch — unless the data can bend the stride. Lay out a fixed bank of width-one rings: a program counter $\mathrm{pc}$, a two-ring branch register $\mathrm{br}$, and data registers. Advance the counter not by a fixed step but by an odd stride set by the branch register,
$$
\mathrm{pc}' = \big(\mathrm{pc} + 1 + 2\,\mathrm{br}\big)\bmod 8 .
$$
The stride $1+2\,\mathrm{br}$ is always odd, so the counter never rests — strict continuation on the control flow itself, the §3 law applied to the program — and $\mathrm{br}$, which any pulse can set from the data, chooses which odd stride, so the data bends the flow with no branch instruction and no loss of reversibility. A fixed decoder runs every opcode as pulses on every tick; the carry cancellation above silences the opcodes that do not match the instruction ring, so the matched one alone acts. One tick is reversible with no history kept: fetch the opcode into an instruction ring by pulse, run the decoder, un-fetch the instruction ring back to zero, advance the counter; the inverse tick runs the same pulses backward. On one fixed machine of seventeen rings, verified exactly and with exact history-free reverse-unwind:

- a data-driven multiply-accumulate — the loop runs $A$ into an accumulator $B$ times, its length set entirely by the incoming $B$ — on all $56$ inputs;
- a parity branch routing even and odd inputs onto disjoint instruction tracks that merge back reversibly, on all $64$ inputs;
- the data register fed directly as the opcode, dispatching the whole instruction set with no program memory at all, on all $64$ inputs.

**No ring need ever hold still.** At width one a ring that takes a carry can appear not to move — $b+2\equiv b\pmod 2$ — the one place a running ring looks frozen. Lift the controlled step to width-two rings and that disappears: on $R_2\times R_2$ the controlled increment is two half-steps, and on both half-steps both rings move, with zero stalls on all $16$ states, the gate exact and reversible and three of them non-commuting. The steering has a realization in which the base requirement — nothing holds still — is met at every ring on every micro-tick.

So the carry does three things with one mechanism. It couples the rings into a larger ring (§10). It carries one ring's address into another to be read (§11). And it computes — universally, reversibly, and steered by its own data (§12). The odometer was a computer the whole time; the carry was the processor. What stays open is what §11 already named, and the scope note above: whether the wiring is forced from the base, and whether a machine of this kind can carry its own schedule rather than receive one. Those are questions about necessity. The capability is what is settled here: on this ground, reversible computation is available, and the machine runs.

---

## 13. What the constraints force, and what they do not

The paper has been building a particular ring and a particular order on it, and a reader is entitled to ask how much of that was forced and how much was chosen. The method of §0 says to put in only *cannot hold still* and *cannot escape* and let shape stand up. That is testable: enumerate every candidate satisfying the constraints and count the survivors. Where the count falls to one, the constraint forced the object. Where it does not, we have been using a convention, and the honest thing is to say which.

**The facing is forced.** Start with every fixed-point-free involution of $\{0,1\}^n$ — $(2^n-1)!!$ of them, two million at width four — and impose only structural requirements: that it commute with the complement, so that it acts on complement pairs; that it anchor the closing edge, $\pi(0^n)=1^n$; that it preserve the clock's wall count $c(w)=\lvert w\oplus\tau(w)\rvert$; and that it preserve Hamming weight away from the complement branch.

| width | all involutions | commute with $C$ | anchor $0^n\mapsto 1^n$ | preserve walls | preserve weight | bit-permutation | inverts $\tau$ |
|---|---|---|---|---|---|---|---|
| $2$ | $3$ | $3$ | $1$ | $1$ | $1$ | $2$ | $1$ |
| $3$ | $105$ | $25$ | $7$ | $3$ | $2$ | $2$ | $1$ |
| $4$ | $2{,}027{,}025$ | $5{,}937$ | $1{,}303$ | $175$ | $12$ | $2$ | $1$ |

At width three the wall and weight conditions alone cut $105$ involutions to two — the complement and the facing. Requiring in addition that the map act as a single involutive bit-permutation away from the complement branch leaves exactly two candidates at every width, the identity and the full reversal; requiring that it invert the clock, $\sigma\tau\sigma=\tau^{-1}$, leaves exactly one. That one is the full reversal, hence $P_n$. **The facing is not a choice.**

**The width-three order is forced.** Enumerate all $7!=5{,}040$ single eight-cycles anchored at $R[0]=000$ and sieve them:

| gate | survivors |
|---|---|
| all single eight-cycles | $5{,}040$ |
| the closing edge lands at $R[7]=1^3$ | $720$ |
| that closing edge is the only mask edge | $240$ |
| the facing symmetry $R[7-a]=P_3(R[a])$ | $24$ |
| the step commutes with the complement nowhere | $8$ |
| every word bit has full algebraic degree | $4$ |
| the first step flips one bit | $2$ |

The two survivors are exactly $R_3$ and its bit-reversal $J(R_3)$. Ascending representatives and the seam swap were never assumed — they came out. **At width three the ring is forced, up to which end you read it from.**

**Above width three the order is a choice.** The same sieve at width four, over all $7!\cdot 2^7=645{,}120$ facing-symmetric sixteen-cycles:

| gate | survivors |
|---|---|
| all facing-symmetric sixteen-cycles | $645{,}120$ |
| the closing edge is the only mask edge | $282{,}624$ |
| the step commutes with the complement nowhere | $165{,}888$ |
| single-block edges away from the seam | $5{,}440$ |
| four sheet crossings, bounded wall change, full degree | $502$ |
| the first step flips one bit | $123$ |

$R_4$ is among the $123$; so are $122$ others, and every local invariant this paper uses of $R_4$ is shared by all of them. **Ascending representative order is a convention from width four upward, not a consequence.** One side count sharpens it: $2{,}040$ of these rings have *every* edge a single block, and $R_4$ is not among them — it has two that are not.

**The seam swap is forced at width three and inherited above it.** Compare $R_n$ against the same construction without the swap:

| width | version | commutes with $C$ | full bit periods | full degree | $\langle C,T\rangle$ primitive | $L_E$ | non-single-block edges |
|---|---|---|---|---|---|---|---|
| $3$ | with swap | $0$ words | yes | yes | yes | $3$ | $1$ |
| $3$ | without | $4$ words | **no**, $(2,8,8)$ | **no**, $(1,2,1)$ | **no** | $3$ | $1$ |
| $4$–$9$ | with swap | $0$ | yes | yes | yes | $3,4,7,8,15,16$ | $2,1,2,1,2,1$ |
| $4$–$9$ | without | $0$ | yes | yes | yes | $3,4,7,8,15,16$ | $0,1,0,1,0,1$ |

At width three the swap is indispensable: without it the ring commutes with the complement on four words, its low bit collapses to period two — which would break Theorem 11.1 outright — its degrees fall to $(1,2,1)$, and the group generated by the complement and the step turns imprimitive. From width four through nine the unswapped ring passes every one of those tests, matches the locate count exactly, and on even widths is *cleaner*: no non-single-block edges, where the swap introduces two. **The swap is forced once, at the center, and above that it is habit.**

This is not a demolition of the construction; it is a map of its joints. Three things are forced — that nothing rests, the facing, and the width-three order. What then follows for *any* admissible ring is less than this paper first claimed, and the difference is worth stating exactly rather than hedging. Taking all $123$ admissible width-four rings as the test set: the support count of Theorem 6.2, the unique closing edge of Theorem 6.3, the full bit periods of Theorem 11.1 and the inverted reach of Theorem 9.1 hold on every one of them without exception. The locate count of Theorem 6.4 does **not**. Over those same $123$ rings it takes the values $2$, $3$, $4$, $5$ and $7$, with only $78$ of them sharing $R_4$'s value of $3$. So ascending representative order is not a convenience in that proof — the theorem is a statement about *this* ring, and the ordered representative rows its proof runs through are load-bearing. The proof of Theorem 11.1 is in the same position, since it goes through the closed forms of the two largest representatives, though in its case the conclusion does survive on every admissible ring. So: what is conventional is which admissible order we write down, which end we read from, and which of the two origins of Theorem 10.3 we anchor to. What is specific to the ordered ring, and is stated here as such, is the locate count. The rest of §5–§11, as far as the width-four census reaches, is about any ring that faces itself; that census is the evidence for the claim and the claim is not made beyond it.

---

## 14. Every one-way carry is a change of coordinates

Sections 10 to 12 ran a carry in one direction: a sender advances and its closing edge reaches a receiver. What can that arrangement do in general, for an arbitrary carry rule rather than the closing edge in particular? The answer is sharp, and it is a limitation.

**Theorem 14.1 (the one-way reduction).** Let a sender of $M$ states drive a receiver of $N$ states by any carry function $c:\mathbb Z/M\to\{0,1\}$,
$$
U(a,b)=\big(a+1 \bmod M,\ \ b+1+c(a) \bmod N\big),
$$
and let $h(a)=\sum_{i<a}c(i)$ be the accumulated carry. In the coordinate
$$
\boxed{\,B=b-a-h(a)\ \bmod N\,}
$$
the receiver stops moving except at closure:
$$
B'=\begin{cases} B, & a\neq M-1,\\[2pt] B+K, & a=M-1,\end{cases}\qquad K=M+\sum_{i=0}^{M-1}c(i).
$$
Every intermediate carry has been absorbed into the coordinate; only the total accumulated at closure survives. When $K$ is odd it is invertible modulo $N$, and with
$$
A=a+M\big(K^{-1}B \bmod N\big)
$$
the whole machine becomes
$$
A'=A+1 \bmod MN .
$$
Run over every carry function for each $M\in\{2,4,8\}$ driving each $N\in\{2,4,8\}$: $828$ carry rules, $29{,}680$ state transitions, zero disagreements with the $B$-law, and $414$ exact single-cycle conjugations — every case with $K$ odd.

So the entire class of one-way carry machines sits one change of coordinates away from a plain $+1$ odometer. Making the carry rule more intricate buys no new dynamics; it changes only the map between the local address and the global one. That is what a one-way carry owns, and it is not nothing — §10 and §11 are about exactly that map, and Theorem 10.2 is the special case where the carry is the ring's own closing edge. But it says plainly why §12 needed a schedule from outside. A machine whose every carry can be absorbed into its own address cannot be the thing that decides; the decision has to arrive from elsewhere, and in §12 it arrived from a ROM.

**What one-way cannot supply.** The reduction names its own missing ingredient. The subtraction $B=b-a-h(a)$ works because $h$ is a function of the sender alone. Let the receiver act back on the sender,
$$
a'=a+1+f(b),\qquad b'=b+1+g(a'),
$$
and the accumulated carry is no longer a function of one coordinate: there is nothing to subtract. The provider has become dependent on the receiver. That is reciprocity, and the rest of the paper is what happens when $f$ and $g$ are not imported but read off the ring's own facing.

---

## 15. Reciprocity: the contact that reconnects, and the boundary it consumes

Take the reciprocal coupling and tie the two selectors together through the facing, $g=f\circ P$, so that nothing is imported — the receiver's rule is the sender's rule read in the mirror. The joint step then factors the way the single ring's step did in §3, as a product of two reflections,
$$
U=K\,J,\qquad J(a,b)=(N-1-b,\ N-1-a),
$$
with $K=UJ$ an involution. This is the §3 structure one level up: the pair has its own facing, and its own step is again two reflections read in an order.

**Objects are closed routes.** The field of joint addresses is complete — nothing is missing from it — yet the step partitions it into closed orbits of different lengths. Nothing was created or removed; the distinction between one orbit and another lives entirely in the routing. An object, here, is a part of the field whose continuation returns into itself. It has not stopped moving, and it has not stopped touching what surrounds it.

**The contact.** The fixed points of $K$ satisfy $a+b\equiv g(a)$. Where the selector rises — $g(a)=0$ and $g(a+1)=1$ — two of them are immediate neighbours,
$$
x=(a,-a),\qquad y=(a+1,-a),
$$
both fixed by $K$, neither fixed by $U$. Let those two face each other instead:
$$
\boxed{K'=(x\ y)\,K},\qquad U'=K'J .
$$
That single exchange is the whole operation. It preserves the number of states, it preserves reversibility through the same facing, and both coordinates still advance by one or two every tick, so the base requirement is untouched.

**Theorem 15.1 (what a contact does).** A contact either joins two closed orbits into one of the summed length or pinches one orbit into two. Over every binary selector at widths two and three — $528$ contacts — there are exactly $496$ joins and $32$ splits, and every split is symmetric, bisecting an orbit of length $L$ into two of length $L/2$. The classification is an exact conservation law: writing $\mathrm{J}i\mathrm{K}j$ for an orbit meeting $\mathrm{Fix}(J)$ in $i$ points and $\mathrm{Fix}(K)$ in $j$, a contact deletes exactly two $K$-fixed points and leaves the $J$-fixed points alone.

| before | after | count |
|---|---|---|
| one $\mathrm{J}0\mathrm{K}2$ orbit | two $\mathrm{J}0\mathrm{K}0$ orbits of half the length | $32$ (split) |
| $\mathrm{J}0\mathrm{K}2+\mathrm{J}0\mathrm{K}2$ | $\mathrm{J}0\mathrm{K}2$ | $64$ |
| $\mathrm{J}0\mathrm{K}2+\mathrm{J}1\mathrm{K}1$ | $\mathrm{J}1\mathrm{K}1$ | $264$ |
| $\mathrm{J}1\mathrm{K}1+\mathrm{J}1\mathrm{K}1$ | $\mathrm{J}2\mathrm{K}0$ | $168$ |

A split happens exactly when $x$ and $y$ are the two $K$-fixed points of a single orbit, standing half a lap apart.

**The contact boundary is the palindrome boundary.** Let the selector be the ring's own palindrome flag, which imports nothing. The number of rising contacts is then exactly
$$
2^{\lceil n/2\rceil}-1,
$$
precisely **half** the boundary $\lvert\mathrm{supp}(dp)\rvert=2(2^{\lceil n/2\rceil}-1)$ of §6 — the places where the facing departs from plain reversal. The $\sqrt N$ boundary that the edge reading found is the same set the contact operates on. Every one of those contacts joins, at every width from two to nine, with no splits, and the joined lengths are exact:

| width | object $A$ | object $B$ | joined |
|---|---|---|---|
| $2$ | $3$ | $5$ | $8$ |
| $3$ | $5$ | $5$ | $10$ |
| $4$ | $12$ | $13$ | $25$ |
| $5$ | $50$ | $26$ | $76$ |
| $6$ | $56$ | $57$ | $113$ |
| $7$ | $114$ | $112$ | $226$ |
| $8$ | $240$ | $241$ | $481$ |
| $9$ | $481$ | $482$ | $963$ |

**The machine does it itself.** Above, the exchange was applied from outside — the §12 problem again. Put a third ring into the state and let it hold the switch. With $(a,b,r)\in R_n\times R_n\times R_m$, a selector $h$ on the third ring invariant under its own facing, and $S$ the involution exchanging all rising contact pairs $C$ at once:
$$
\boxed{\,u=S^{\,h(r)}\big(U(a,b)\big),\qquad r'=\big(r+1+\mathbf 1[u\in C]\big)\bmod M\,.}
$$
The third ring decides whether the boundary is open or spliced; the pair kicks the third ring with a carry whenever it crosses the contact set. No external switch and no schedule.

**Theorem 15.2 (the three-ring machine is still two reflections).** With
$$
J_3(a,b,r)=\big(N-1-b,\ N-1-a,\ (1-r)\bmod M\big),
$$
$J_3$ is an involution and $J_3U_3J_3=U_3^{-1}$ identically — for every $n,m\ge2$, every binary $f$ with $g=f\circ P$, every facing-invariant $h$, and every subset of contact pairs. *Proof.* Since $C\subseteq\mathrm{Fix}(K)$ and $U=KJ$, membership in $C$ is the same for $u$, for $U(s)$ and for $J(s)$. Away from $C$, $S$ is the identity and $r'=r+1$, and the claim is the two-ring reversal. On $C$, $K(u)=u$ gives $U(J(u))=u$, while the contact carry makes $r'=r+2$, so $1-r'\equiv M-1-r$, where the facing-invariance of $h$ forces $h(1-r')=h(r)$; applying $S^{h(r)}$ a second time restores $J(s)$, and $(1-r')+1+1=1-r$. $\square$

Every coordinate still advances by one or two on every tick, the inverse is two lines, and trajectories now cross between objects on their own: one closed trajectory fuses up to three distinct base objects once contacts share one.

**Theorem 15.3 (the boundary a contact consumes).** On the third ring a fixed point of $J_3$ would require $2r\equiv1\pmod M$, impossible for even $M$, so $\lvert\mathrm{Fix}(J_3)\rvert=0$. For the other reflection the third coordinate becomes $2-r$ away from the contact and $3-r$ on it, so the fixed-point condition is $2r\equiv2$ off the contact, with two solutions, and $2r\equiv3$ on it, with none: the contact destroys the condition by changing its parity. With $c$ disjoint contact pairs,
$$
\boxed{\lvert\mathrm{Fix}(K_3)\rvert=2(N-2c)},\qquad \boxed{B_3=N-2c}
$$
self-reversed closed trajectories, independent of the third ring's width. For the native palindrome boundary $c=2^{\lceil n/2\rceil}-1$, and therefore
$$
B_3=2^n-\lvert\mathrm{supp}(dp)\rvert=2^n-2^{\lceil n/2\rceil+1}+2,
$$
exactly the count of ordinary, non-boundary edges of $R_n$. Verified across seven configurations and $16{,}192$ joint states: every count exact, every surviving self-reversed orbit of even length, none odd.

Nothing was added and nothing stopped, yet the reflection boundary itself changed, and some continuations became paired trajectories with no reflection endpoint at all. The pattern that keeps recurring is now visible as a cycle — reflection, continuation, contact, new reflection — and the construction has begun to operate on its own boundaries.

---

## 16. The triangle, and a field that separates itself by scale

The third ring of §15 was still a dedicated switch, which is one more choice. Remove it. Put three identical rings under one cyclically symmetric rule in which no ring is special,
$$
H(a,b,c)=\big(b,\ c,\ a+1+f(b,c)\big),\qquad U_\triangle=H^3,
$$
so that over one full tick every coordinate advances by one or two under the identical rule applied to the other two.

**Theorem 16.1 (when the triangle is two reflections).** With $J_\triangle(a,b,c)=(N-1-c,\,N-1-b,\,N-1-a)$,
$$
J_\triangle H J_\triangle=H^{-1}\iff f(N-1-c,\ N-1-b)=f(b,c),
$$
and then $J_\triangle U_\triangle J_\triangle=U_\triangle^{-1}$ as well. Moreover $\lvert\mathrm{Fix}(J_\triangle)\rvert=0$ — the middle coordinate would need $2b\equiv N-1$ — the two reflections of the full tick and of the single shift are conjugate, $K_U=HK_HH^{-1}$, and
$$
\boxed{\,B_\triangle=N-\#\{a:\ f(a,N-1-a)=1\}\,},\qquad \lvert\mathrm{Fix}(K_U)\rvert=\lvert\mathrm{Fix}(K_H)\rvert=2B_\triangle .
$$

Four selectors built from the ring itself, nothing imported, then sort themselves by how much boundary they consume:

| selector $f(b,c)$ | boundary consumed | $B_\triangle$ at $n=2$–$5$ |
|---|---|---|
| the other two face each other, $\mathbf 1[b+c=N-1]$ | all of it | $0,0,0,0$ |
| $\mathrm{pal}(b)\wedge\mathrm{pal}(c)$ | the palindrome boundary | $2,4,12,24$ |
| $\mathrm{pal}(b)\vee\mathrm{pal}(c)$ | the palindrome boundary | $2,4,12,24$ |
| $\mathrm{pal}(b)\oplus\mathrm{pal}(c)$ | none | $4,8,16,32$ |

The first has no choice left in it at all: each ring takes a carry exactly when the other two face each other. Every reflection endpoint is consumed, $B_\triangle=0$, and what the field does then is the result this section exists for.

**The three-dimensional field exposes a two-dimensional geometry.** Stop following every step and read only the moments of contact, $b+c=N-1$, writing a contact as $(a,b,-1-b)$ and setting $L=N/2$. Contacts alternate in the parity of $a-b$. From an odd contact the next is exactly $3L$ steps away. From an even contact two routes compete, and their waiting times are fixed by two coordinates already present in the contact,
$$
x\equiv-\tfrac{a-b}{2},\qquad y\equiv-\tfrac{a+b}{2}-1 \pmod L,
$$
taken in $\{1,\dots,L\}$, with the next contact after $t=3x-2$ when $x\le y$ and $t=3y-1$ otherwise. Carrying through the intervening odd contact and back to the even surface, the entire triangle reduces to one map on two coordinates:
$$
\boxed{\;\mathcal R(x,y)=\begin{cases}(y-x,\ -x), & x\le y,\\[2pt](-y,\ x-y-1), & x>y,\end{cases}}
$$
again modulo $L$ in $\{1,\dots,L\}$. Checked against the running triangle at $n=3$–$6$: $2{,}720$ even contacts, every waiting time, every odd leg and every return exact, with no exceptions.

**The contact surface is exactly partitioned.** Its $L^2$ positions split with nothing left over,
$$
\boxed{L^2=(L-2)^2+(4L-5)+1},
$$
into an interior, a connected boundary and a single corner — and each region continues by a different law.

*The interior closes in three returns.* On $\mathcal B_1=\{1\le x<y<L\}$ the return sequence is $(x,y)\to(y-x,\,L-x)\to(L-y,\,L-y+x)\to(x,y)$; on $\mathcal B_2=\{1\le y<x-1,\ x<L\}$ it is $(x,y)\to(L-y,\,x-y-1)\to(L-x+y+1,\,L-x)\to(x,y)$. Both close after three contact returns, totalling $12L-6$ steps, so with the full tick being $H^3$ the orbit length is $4L-2=2N-2$, and the two address lifts of each position give multiplicity $2(L-2)^2$.

*The corner is a resting reader.* At $(x,y)=(L,L)$ the return map fixes its coordinates — while the rings are still moving. That fixed point belongs to the reader, not to the continuation, which is as clean an instance of apparent rest emerging from motion as this paper contains. Its return time is $6L-2$, so the orbit length is $3N-2$, with multiplicity $2$.

*The boundary is one route.* From $(1,1)$ the map forces $(1,1)\to(L,L-1)\to(1,L)\to(L-1,L-1)$, after which every diagonal position $(k,k)$ for $k=L-1,\dots,2$ follows the same four-stage route, $(k,k)\to(L,L-k)\to(k,k-1)\to(L-k+1,L)\to(k-1,k-1)$. The route visits all $4L-5$ boundary positions before returning. The first three contribute $12L-2$ steps and each later four-stage group contributes $18L-6$, so
$$
\lambda_{\mathrm{halo}}=12L-2+(L-2)(18L-6)=18L^2-30L+10=\frac{9N^2-30N+20}{2},
$$
with multiplicity $2$. Nothing was fitted; it is the sum of the forced returns.

*Nothing escapes.* Suppose a trajectory never made contact. It would run freely, and its three successive facing sums $b+c$, $c+a+1$, $a+b+2$ total $2(a+b+c)+3$, which is odd — so at least one of them is odd. Under free motion each advances by two every three steps, and an odd residue must reach $N-1$ within $L$ repetitions. A permanently contact-free trajectory does not exist, so the contact return map accounts for the whole field.

**The closure is in the addresses, not only in the reader's coordinates.** The three routes above close in $(x,y)$, and that is one step short of the theorem. The contact coordinates are a quotient: each position carries two address lifts, and a return that exchanged them would double every orbit length and halve every multiplicity. It does not, and the reason is available in closed form rather than by inspection. Writing the return on the addresses themselves, with $N=2L$ and the contact at $c=N-1-b$,
$$
\boxed{\ (a',b')=\begin{cases}(\,b+x+L,\ \ -b+x+L-2\,), & x\le y,\\[2pt] (\,-b+y+L-1,\ \ a+y+L+1\,), & x>y,\end{cases}\pmod N\ }
$$
which branches on the contact coordinates alone and not on the lift. Iterating it: the three interior returns restore **both** original addresses; the corner restores both in a single return; and the boundary route restores both after its $4L-5$ returns, the initial three and the $(L-2)$ four-return groups each preserving the lift, so the halo is exactly two address orbits and not one of twice the length. The corner's fixed point contributes no sector of its own. Checked against the running triangle on all $10{,}920$ even-contact states at widths two through seven: no disagreement anywhere, interior return period $3$ wherever the interior is non-empty, corner $1$, boundary $4L-5$, and halo state counts $6,22,54,118,246,502$ matching $2(4L-5)$ at every width. The multiplicities below are therefore counts of address orbits, which is what the theorem asserts.

**Theorem 16.2 (the three-sector law).** For the facing triangle at every width $n\ge2$ the orbit spectrum is exactly

| sector | orbit length | multiplicity |
|---|---|---|
| interior (bulk) | $2N-2$ | $2(N/2-2)^2$ |
| corner (seam) | $3N-2$ | $2$ |
| boundary (halo) | $(9N^2-30N+20)/2$ | $2$ |

with exact accounting $m_{\mathrm{bulk}}\lambda_{\mathrm{bulk}}+2\lambda_{\mathrm{seam}}+2\lambda_{\mathrm{halo}}=N^3$. Observed, with no fitting: $n=2$, $[(10,2),(22,2)]$; $n=3$, $[(14,8),(22,2),(178,2)]$; $n=4$, $[(30,72),(46,2),(922,2)]$; $n=5$, $[(62,392),(94,2),(4138,2)]$; $n=6$, $[(126,1800),(190,2),(17482,2)]$ — each matching the closed form and summing to $N^3$.

**Theorem 16.3 (the minimal contact is unique).** Full consumption does not single out the facing rule; full consumption *with the smallest support* does, and no enumeration is needed to see it. Time-reversal constrains $f$ through the involution $\rho(b,c)=(N-1-c,\,N-1-b)$ on the selector's input space, whose fixed points are exactly the $N$ facing positions $\{(b,c):b+c=N-1\}$, the remaining $N^2-N$ positions falling into $(N^2-N)/2$ reflected pairs. Theorem 16.1 says that consuming the whole boundary requires $f=1$ on every one of those $N$ fixed points, and says nothing at all about the pairs. So the admissible selectors that consume the entire boundary number exactly
$$
\boxed{\,2^{(N^2-N)/2}\,}
$$
— $64$ at width two, $2^{28}$ at width three, $2^{120}$ at width four, $2^{496}$ at width five — and every one of them beyond the minimum must add its extra interaction in reflected pairs, so supports run $N,\,N+2,\,N+4,\dots,N^2$. Subtract every contact that is not required and exactly one selector remains:
$$
f(b,c)=[\,b+c=N-1\,].
$$
The census at width two confirms it directly: of $2^{10}=1{,}024$ time-reversal-compatible selectors, $64$ consume the whole boundary, their support sizes distribute as $\binom{6}{k}$ over $4,6,8,\dots,16$, and the minimum support $4=N$ is achieved by exactly one. **The minimal interaction was already sitting inside the facing geometry; it did not have to be chosen.**

**Consumption is not enough — localization is what builds the sectors.** Take the opposite extreme, $f\equiv1$, which also consumes the entire boundary. Its full tick is merely
$$
U_\triangle(a,b,c)=(a+2,\ b+2,\ c+2),
$$
giving $2N^2$ identical orbits of length $N/2$ and no bulk, seam or halo at all — checked at widths two, three and four. So boundary consumption on its own produces nothing; it is the **localization of the interaction to exactly the necessary contact boundary** that produces the three-sector geometry. That is a stronger account of §16 than the sector count alone: the sectors exist because the interaction is as small as it can be while still closing the boundary.

**The triangle is the smallest member of a family, and the family alternates.** There is no reason to stop at three rings. Take $d$ identical rings under the same cyclic continuation,
$$
H_d(x_1,\dots,x_d)=\big(x_2,\dots,x_d,\ x_1+1+f(x_2,\dots,x_d)\big),\qquad U_d=H_d^{\,d},
$$
with the facing extended outward, $J_d(x_1,\dots,x_d)=(N-1-x_d,\dots,N-1-x_1)$, and the selector respecting reverse-complement so that $J_dH_dJ_d=H_d^{-1}$. Then the two reflections behave in opposite ways according to the parity of $d$, and the reason is the parity obstruction of §1 and §3 reappearing at the level of the whole coupled structure.

**Theorem 16.4 (the odd–even boundary law).** Let $N=2^n\ge4$.

*Odd $d=2q+1$.* A point fixed by $J_d$ would need its central coordinate to satisfy $2x\equiv N-1\pmod N$, which has no solution for even $N$. So $\lvert\mathrm{Fix}(J_d)\rvert=0$. The remaining coordinates occur in $q$ facing pairs, $N^q$ configurations in all, and writing $s$ for the number on which the selector fires,
$$
\boxed{B_d=N^q-s}.
$$
Complete consumption is available, and the unique minimum-support selector requires all $q$ nested pairs to face simultaneously, with support exactly $N^q$.

*Even $d=2q$.* Now every coordinate has a facing partner and there is no unpaired centre, so $\lvert\mathrm{Fix}(J_d)\rvert=N^q$. Because the full tick has an even number of microsteps, the second reflection is conjugate to the first — from $J_dH_dJ_d=H_d^{-1}$ we get $U_dJ_d=H_d^{\,2q}J_d=H_d^{\,q}J_dH_d^{-q}$ — so both reflections have the same number of fixed points and
$$
\boxed{B_d=N^q}
$$
for **every** admissible time-reversible rule. No selector in this family can consume that boundary. Verified across $d=2$ to $7$ at $N=4$ for $f\equiv0$, the minimal facing rule and $f\equiv1$: at odd $d$, $\lvert\mathrm{Fix}(J_d)\rvert=0$ with $B_d=4,16,64$ uncorrected and $0$ under either consuming rule; at even $d$, $\lvert\mathrm{Fix}(J_d)\rvert=\lvert\mathrm{Fix}(K_U)\rvert=N^q=4,16,64$ and $\lvert\mathrm{Fix}(K_H)\rvert=0$, with $B_d=N^q$ under all three. One scope condition is explicit: the even law needs $N\ge4$, because at $N=2$ the rule $f\equiv1$ makes $U_d$ the identity and every state a fixed point.

**Odd-ring structures can close their reflection boundary; even-ring structures cannot.** That is an exact structural difference between successive orders of continuation, and it is the same obstruction that made NOT the only admissible map of one bit, read at the level of $d$ coupled rings.

**Theorem 16.5 ($d=3$ is the only dimension that both closes and captures).** Being able to consume the boundary is not sufficient either. For odd $d=2q+1$ the minimal rule fires only when all $q$ nested sums reach $N-1$ at once. Under free motion every cyclic shift advances all $q$ sums together by $+2$, so their pairwise differences modulo $N$ are invariant: reaching a contact requires $q-1$ independent equalities among the sums *and* the common value to be odd. Taking the union bound over the $d$ shifts, the fraction of the field permanently trapped in uncoupled free $N$-cycles satisfies
$$
\boxed{\ \frac{\#\{\text{contact-free states}\}}{N^d}\ \ge\ 1-\frac{d}{2N^{\,q-1}}\ \longrightarrow\ 1\quad (q\ge2,\ N\to\infty).\ }
$$
At $q=1$ there is nothing to equalize — a single sum need only be odd — and the no-escape lemma of this section applies, so nothing escapes at all. Exact counts:

| $d$ | $q$ | $N$ | states | contact-free | share | bound |
|---|---|---|---|---|---|---|
| $3$ | $1$ | $4,8,16$ | $64$, $512$, $4096$ | $0$, $0$, $0$ | $0\%$ | no escape |
| $5$ | $2$ | $4$ | $1024$ | $480$ | $46.88\%$ | $\ge37.50\%$ |
| $5$ | $2$ | $8$ | $32768$ | $23520$ | $71.78\%$ | $\ge68.75\%$ |
| $5$ | $2$ | $16$ | $1048576$ | $893760$ | $85.24\%$ | $\ge84.38\%$ |
| $7$ | $3$ | $4$ | $16384$ | $12992$ | $79.30\%$ | $\ge78.12\%$ |

and the triangle itself has no contact-free orbit at any width from two to five. Putting the two theorems together: even $d$ cannot close its boundary at all; odd $d\ge5$ closes it but lets $1-O(N^{-(q-1)})$ of the field escape into uncoupled free cycles that the interaction never touches; and $d=3$ is the unique dimension in the family that **both** eliminates the reflection boundary entirely and captures the whole field, with zero escape. The three-sector split is not one phenomenon among many available at other orders. It is what the only dimension that closes and captures does.

**What this says.** Count the states each sector holds rather than its orbits:
$$
V_{\mathrm{bulk}}=N^3-9N^2+24N-16,\qquad V_{\mathrm{halo}}=9N^2-30N+20,\qquad V_{\mathrm{seam}}=6N-4 .
$$
A volume order, a surface order and a line order. We supplied three circulating addresses and one rule — each ring carries exactly when the other two face — and the continuation separated itself into sectors scaling as $N^3$, $N^2$ and $N$. Those exponents were not assigned. The bulk holds nearly all of the field and is cut into many short continuations; the halo holds only $O(N^2)$ of the states but carries two very long coherent ones. **The concentration is in the continuation, not in the material.**

That is the sharpest form this paper reaches of the claim in §0: a saturated field, with nothing added and nothing removed, separating into structures of different effective dimension purely by where its continuation closes. And the parity that did it is the one we started from. At width one, NOT was the only admissible map because every other map of one bit has a resting state; here, an odd number of rings leaves one coordinate facing itself, which an even modulus cannot fix, and that same impossibility is what lets the boundary close. The obstruction that made the first distinction unavoidable reappears, unchanged, as the thing that decides whether an entire coupled structure can close its own boundary. We did not put it there twice.

What remains open is narrower than before, and worth stating precisely. Within this family the facing contact is no longer a choice: it is the unique minimum-support rule that consumes the boundary (Theorem 16.3), and $d=3$ is the unique order that closes and captures (Theorem 16.5). What is *not* established is that the family itself is forced — the cyclic update architecture $H_d$, and the criterion of minimum support that selects within it, remain conditional on this reversible coupling family rather than derived from the base. Nor does anything here establish that these scaling orders correspond to physical matter; they are counts of states in a finite reversible system, and we say so. One null result belongs here too, because it was a reading we had to give up. The mutual native-word coupling $F(a,b)=(a+1+f(b),\,b+1+f(a'))$ appeared to pair its orbits through the facing, with every multiplicity even from width two through eight. But $F=H^2$ for $H(a,b)=(b,\,a+1+f(b))$, so the pairing was an artifact of being a square, and it breaks at width nine, where the orbit lengths $977$ and $25{,}173$ each occur exactly once. A reading that survives only because of how a map was factored is not a result.

---

## 17. How to use it: the reference implementation

The whole construction is executable, and every claim above was run from the following definitions before it was written. Think of it as the compiler: the ring is the data type, the moves are its methods, the carry is composition.

```python
def J(w, n):                      # reversal
    r = 0
    for _ in range(n): r = (r << 1) | (w & 1); w >>= 1
    return r
def C(w, n): return w ^ ((1 << n) - 1)          # complement = NOT on words
def P(w, n):                                     # facing
    j = J(w, n); return C(w, n) if j == w else j
def ring(n):                                     # R_n, built from NOT alone
    if n == 1: return (1, 0)
    N = 1 << n; reps = [w for w in range(N) if w < P(w, n)]
    r = reps + [P(w, n) for w in reversed(reps)]
    r[N//2 - 1], r[N//2] = r[N//2], r[N//2 - 1]
    return tuple(r)

def edges(n):                                    # the difference reading of the ring
    R = ring(n); N = 1 << n
    return [R[a] ^ R[(a+1) % N] for a in range(N)]

# --- the carry stack: a stack of rings, run as one larger ring ---
def PD(widths):                                  # modulus P and stride D
    P = 1; D = 0; Pw = 1
    for n in widths: D += Pw; Pw <<= n; P <<= n
    return P, D
def step_stack(a, widths):                       # running carry = +1 into every register
    c = 0; out = []
    for ai, n in zip(a, widths):
        s = ai + 1 + c; c = s >> n; out.append(s & ((1 << n) - 1))
    return tuple(out)                            # packs to (X + D) mod P
def normalize(X, widths):                        # joint origin: step -> +1, facing -> P-1-A
    P, D = PD(widths); X0 = (D - 1) // 2
    return (pow(D, -1, P) * (X - X0)) % P

# --- read a sender through the carry, invert by one polynomial division ---
def upstream_from_bit(widths_up, n_recv, j, X_hidden):
    M = 1
    for n in widths_up: M <<= n
    P, D = PD(tuple(widths_up) + (n_recv,)); R = ring(n_recv)
    Q = lambda A: (R[((D*A) % P)//M] >> j) & 1     # one word-bit of the receiver
    N = 1 << n_recv
    sb = [(R[b] >> j) & 1 for b in range(N)]
    p = next(q for q in range(1, N+1) if N % q == 0 and all(sb[b]==sb[(b+q)%N] for b in range(N)))
    T = M*p; L = T//2
    f = [Q(t) for t in range(T)]
    a = (pow(D, -1, P) * X_hidden) % P
    y = [f[(a+t) % T] for t in range(T)]
    Fbar = [f[t]-f[t+L] for t in range(L)]; Ybar = [y[t]-y[t+L] for t in range(L)]
    #  solve  Ybar * Fbar^{-1} = +- z^r  in  Q[z]/(z^L+1)  (a field); then x = D a mod M
    ...

# --- the carry is a universal reversible gate (step + NOT only) ---
def unstep(a, widths):                           # inverse step = facing-conjugated step (PTP = T^-1)
    ja = tuple(((1 << n) - 1) - x for x, n in zip(a, widths))
    m  = step_stack(ja, widths)
    return tuple(((1 << n) - 1) - x for x, n in zip(m, widths))
def pulse(controls, target, pattern):            # target ^= [controls == pattern]; self-inverse
    k = len(controls)
    if k == 0: return (), step_stack((target,), (1,))[0]
    x = tuple(a ^ p for a, p in zip(controls, pattern))     # NOT the controls by the pattern
    moved = step_stack(x + (target,), (1,)*(k+1))           # carry reaches target iff all match
    kept  = unstep(moved[:-1], (1,)*k)                      # facing-conjugated step restores them
    return tuple(a ^ p for a, p in zip(kept, pattern)), moved[-1]
#   Toffoli = pulse(controls, target, (1,)*k);  full adder = 3 CNOT pulses + 3 Toffoli pulses;
#   wire pulse into an odd-stride program counter pc' = (pc + 1 + 2*br) % 8 and the stack
#   branches and loops on its own data, reversibly, with no `if` — the odometer is a computer.
```

The pattern is uniform: one distinction (`C`), one ring (`ring`), one difference reading (`edges`), one carry (`step_stack`) that composes rings into a larger ring (`normalize`), reads a sender through one division (`upstream_from_bit`), and — wired through the facing as `pulse` — is a universal reversible gate. A full runnable version, with the cyclotomic inverse, the gate, the reversible processor, and every check in this paper, is the companion notebook.

**The ledger, as code.** Each result is addressed by two hashes: the SHA-256 of its code and dependencies (its *route*, the idea before it runs) and the SHA-256 of its values (its *shape*, what the idea compiled to). Two equal shapes are a candidate identity, to be settled by proof; a result is never stored when it can be regenerated from its route. This is how the construction keeps itself honest: a claimed "new" result whose shape already sits in the ledger is a rediscovery, and the route tells which.

---

## 18. What this means for science

The proved content of this paper is finite mathematics: definitions over $\{0,1\}^n$, permutations of $2^n$ words, and counts verified over stated ranges. None of it needs interpretation to stand. What it offers science is a stance, and the stance is worth separating from the theorems.

**Continuation, not substance, is primitive.** We added one requirement — nothing may hold still — and a complete arithmetic grew from it: a ring, reversible moves, a carry, a reader, and a way home. No space, metric, time, or geometry was assumed; direction turned out to be the order of two reflections, not a given. A model physics can take from this is that the quantities it treats as substances (position, value, charge) may be read-offs of a continuation structure, the way the carry here is a read-off of the field's one rigid rotation seen one word at a time.

**The incompleteness is in the reader.** The sharpest tool here is that when a reading cannot resolve something, the obstruction is the reading's relation to its move, not a missing piece of the world (Theorem 8.3). A "hidden variable" that no amount of waiting reveals is the signature of a reader that is a factor of its move — autonomy, not absence. The resolution is a change of reader, a different address to the same object, which is how almost every advance in a measured science actually arrives: not a new object, but a new way to address one already there.

**Hardware mimics this; it is not the other way round.** A Johnson counter, a ripple carry, a Feistel round, a shift register — these appear here as forced consequences of one distinction continued, not as engineering choices imported to explain it. That the same shapes recur in a counter, in carry propagation, and in the cyclotomic inverse is the point: they are what continuation looks like at each width, and a physical device is one more reading of the same structure. §12 carries this to its end: the universal reversible gate, the full adder, and a small self-steering processor are not built on top of the ring with added logic — they are the ring's own carry read through its own facing. A computer is not a thing we assemble and then run continuation on; it is what a continuation structure already is when its carry is allowed to gate. This is the concrete form of the claim that reality is not like computation but is computation: the least structure that cannot hold still is already a reversible machine.

**Knowing which operations are only changes of coordinates.** The most useful thing §13 to §16 add is a way of subtracting. Theorem 14.1 shows that an entire class of machines — every one-way carry, however intricate its rule — differs from a plain counter by a change of coordinates, so none of its apparent richness is dynamical. That is a negative result with teeth: it tells you not to look there. The sieve of §13 does the same for the construction itself, separating the three things the constraints force from the several we had been carrying as habit. A science built this way proceeds by subtracting what turns out to be bookkeeping until what remains cannot be removed. The null result at the end of §16 is the same discipline applied to ourselves: an orbit pairing that looked like the facing acting on the field was an artifact of a map being a square, and it died at width nine.

**Formation without creation.** The reciprocal sections offer physics a model worth naming, with its limits attached. In a saturated reversible field nothing is added and nothing is removed, yet the field is divided into closed routes, and a single exchange of two neighbouring reflection fixed points joins two routes or pinches one into two. Persistence is a closed continuation; interaction is a change in where it closes. Because the operation is an involution composed into the step, it is exactly undone, so formation and separation are the same mechanism read in two directions. The three-sector law then shows this is not merely combinatorial bookkeeping: with one rule and no free parameters, the field separates into sectors holding volume-order, surface-order and line-order numbers of states, with the long coherent continuations concentrated in the thin sector. Nothing here licenses calling the bulk matter or the halo a field; the exponents are counts of states in a finite reversible system, and we say so. What is on offer is a mechanism by which structure of different effective dimension appears in a system that was given none, and that is worth having even before anyone knows whether it is the right mechanism for anything physical.

**One obstruction, at two scales.** The result in §16 that would be worth a physicist's attention is not the sector count but the parity law behind it. The reason NOT is the only admissible map of one bit — that every other map has a resting state — is the reason an even number of coupled rings cannot close its reflection boundary: a coordinate facing itself would need $2x\equiv N-1$, and an even modulus has no such point. The same impossibility that forces the first distinction decides, at the level of $d$ coupled structures, whether a boundary can close at all, and therefore whether anything with a closed boundary can exist at that order. We did not install that twice; it is one fact read at two scales. Whether it has anything to say about why structures of some orders are available and others are not is exactly the kind of question this paper is not entitled to answer, and exactly the kind it was built to pose.

**Where it has and has not met reality.** The finite mathematics stands on its own checks. The readings — that the carry is curvature seen word-by-word, that the two reflections are the rest/motion split of §0, that a stack of rings models continuation across scales — are readings, offered as such, and the paper marks every one of them as a reading rather than a theorem. The honest frontier of §11 (address dynamics bound, word-space facing not yet; directed order a choice that runs, not yet forced) is the live edge, and it is stated so that the next reader starts from it.

---

## 19. Status ledger

| result | status |
|---|---|
| §1 NOT the only fixed-point-free map of one bit; $R_1=(1,0)$ | STANDS |
| §2 the ring $R_n$; growth by octaves; a ring cannot hold its own count | STANDS; $\lvert R_n\rvert=2^n$ run $n=1$–$12$ |
| Theorem 3.1 nothing rests; $PTP=T^{-1}$, $J\tau J=\tau^{-1}$, $P^2=\mathrm{id}$ | STANDS; run $n=1$–$14$ |
| §3 the step as two reflections $T=j\circ g$; the way back is a reading | STANDS |
| §4 a step pays the bits it flips; the carry is the field's rotation read word-by-word | STANDS; run $n=1$–$14$ (price), $n=3$–$10$ (support/degree) |
| Theorem 5.1 the way home (cocycle) | STANDS |
| Theorem 5.2 kernel of the difference reading is exactly NOT; $2^{2^m}\!\to 2^{2^m-1}$ | STANDS; run over $65{,}536$ functions, $m\le4$ |
| Theorem 6.1 the reflected edge; Theorem 6.2 support $=2(2^{\lceil n/2\rceil}-1)$ | STANDS; run $n=2$–$16$ |
| Theorem 6.3 the closing edge $e_a=1^n\iff a=N-1$ | STANDS; run $n=2$–$16$ |
| Theorem 6.4 the locate count $L_E(n)=2^{\lfloor n/2\rfloor}-1+(n\bmod2)$, both bounds, all four sheets | STANDS; arc $n=4$–$18$, census by sheet $n=4$–$20$ |
| §6 hinge $S=2L$ (even), $4L-2$ (odd), locate count $=$ closed form | STANDS; exact $4\le n\le 16$ ($n=2$ has no locate, $n=3$ locate $=3$) |
| Theorems 8.1–8.3 survival set, autonomy is blindness, the split | STANDS; $650{+}520$ ring pairs, $0$ disagreements |
| Theorem 9.1 inverted reach $n\to n+1$; 9.2 found not searched | STANDS; construction $n=4$–$16$, random words $n=64$ |
| §9 hinge: the bit dropped by difference and the bit added by inversion are one | STANDS (both are the complement, Theorems 5.2 and 9.1) |
| Theorem 10.1 directed carry a single cycle | STANDS; all $25$ pairs $1\le n_1,n_2\le5$ |
| Theorem 10.2 the stack is one ring, $X\mapsto X+D\bmod P$, $D$ odd, $\gcd(D,P)=1$, single cycle | STANDS; $D=1+\sum_{i\ge1}\prod_{j\le i}N_j$ is odd and $P$ a power of two, so the stride is coprime and the orbit single; checked on $11$ stacks |
| Theorem 10.3 joint origin $X_0=(D-1)/2$ ties step and facing to the native ring | STANDS; $D-1$ even and $P$ a power of two make $2X_0\equiv D-1$ solvable, the two conjugations then algebraic; checked on $8$ stacks |
| §10 Feistel coupling: simultaneous fails, offset reversible, orbit laws | RUNS; equal and adjacent $n=2$–$5$ |
| Theorem 11.1 single-bit periods; antipodal witness | STANDS; proved all widths, checked $n=3$–$19$ |
| Theorem 11.2 the carry transmits the reader; $W_\infty=\varnothing$ | STANDS (from Theorems 8.1 and 11.1) |
| Theorem 11.3 inverse by cyclotomic division; $x=Da\bmod M$ | STANDS given Theorem 11.1 ($\bar F\ne0$ at every width, so the quotient is a unit); checked $2{,}816$ cases exhaustively |
| Theorem 11.4 fixed-register streaming at $\omega_0=e^{i\pi/L}$ | STANDS given Theorem 11.1 ($\Phi_{2L}$ irreducible and $\bar F\ne0$ force $\lvert\hat F_0\rvert>0$); checked on four configurations; fixed working set, not constant bit-complexity |
| §12 $\mathrm{pulse}$ is a controlled-NOT from step and NOT, self-inverse; Toffoli $=$ all-ones pattern (universal) | RUNS; $2{,}728$ checks, $k=1$–$5$ |
| §12 reversible full adder, six pulses (parity $+$ majority); gates non-commuting | RUNS; $32/32$ states |
| §12 self-dispatching reversible computer, odd-stride counter, history-free unwind | RUNS; multiply $56/56$, branch $64/64$, data-as-opcode $64/64$ |
| §12 width-2 controlled step, every ring moves every micro-tick (no stall) | RUNS; $16/16$ states |
| §13 facing $P_n$ forced: walls and weight leave $\{C_n,P_n\}$, clock inversion leaves $P_n$ | RUNS; exhaustive $n=2,3,4$ |
| §13 width-three order forced: the sieve leaves exactly $\{R_3,J(R_3)\}$ | RUNS; all $5{,}040$ cycles |
| §13 representative order NOT forced at width four: $123$ rings pass every local invariant | RUNS; all $645{,}120$ cycles |
| §13 seam swap forced at $n=3$, inherited for $n\ge4$ (unswapped passes all tests, cleaner on even widths) | RUNS; $n=3$–$9$ |
| Theorem 14.1 one-way reduction $B=b-a-h(a)$; $K$ odd $\Rightarrow A'=A+1 \bmod MN$ | RUNS; $828$ rules, $29{,}680$ transitions, $0$ disagreements |
| Theorem 15.1 contact joins or pinches; exact $(J,K)$ conservation; splits symmetric | RUNS; all $528$ contacts at $n=2,3$ |
| §15 contact count $2^{\lceil n/2\rceil}-1$ is half the palindrome boundary; all joins | RUNS; $n=2$–$9$ |
| Theorem 15.2 autonomous three-ring reconnection is still two reflections, $J_3U_3J_3=U_3^{-1}$ | STANDS; proved for all $n,m\ge2$, any $f$, any facing-invariant $h$, any contact set |
| Theorem 15.3 $\lvert\mathrm{Fix}(K_3)\rvert=2(N-2c)$, $B_3=2^n-\lvert\mathrm{supp}(dp)\rvert$ | STANDS; parity argument, checked on $16{,}192$ states |
| Theorem 16.1 triangle time-reversal criterion, conjugacy, $B_\triangle=N-\#\{f(a,N-1-a)=1\}$ | STANDS; checked, four native selectors, $n=2$–$5$ |
| Theorem 16.2 three-sector law $2N-2$, $3N-2$, $(9N^2-30N+20)/2$ with exact accounting | STANDS; derived from the contact return map, lifted to the addresses in closed form, checked $n=2$–$6$ and the lift on $10{,}920$ contacts at $n=2$–$7$ |
| §16 contact return map reproduces the running triangle | RUNS; $2{,}720$ even contacts, $n=3$–$6$, $0$ errors |
| Theorem 16.3 full consumption admits $2^{(N^2-N)/2}$ selectors; the facing rule is the unique minimum-support one | STANDS; counted from $\rho$'s fixed points, census confirmed at $n=2$ |
| §16 consumption alone is insufficient: $f\equiv1$ gives $U=(a{+}2,b{+}2,c{+}2)$, $2N^2$ orbits of length $N/2$, no sectors | RUNS; $n=2,3,4$ |
| Theorem 16.4 odd–even boundary law: $B_d=N^q-s$ (odd), $B_d=N^q$ for every rule (even), $N\ge4$ | STANDS; parity obstruction plus the conjugacy $U_dJ_d=H_d^qJ_dH_d^{-q}$; checked $d=2$–$7$ |
| Theorem 16.5 $d=3$ uniquely closes and captures; odd $d\ge5$ leaks $\ge1-d/2N^{q-1}$ | STANDS; union bound, exact counts at $d=3,5,7$ |
| §13 scope: Theorem 6.4's locate count is specific to the ordered ring ($2,3,4,5,7$ over the $123$) | RUNS; all $123$ admissible width-four rings |
| §16 mutual native-word coupling pairs orbits by the facing | DEAD END; $F=H^2$, so the pairing is an artifact and breaks at $n=9$ |
| word-space facing geometry of the larger ring; the cyclic update family $H_d$ and the minimum-support criterion forced from the base rather than assumed | OPEN |

Route words: STANDS — proved for every width or supplied by a theorem; RUNS — computed over the stated range; OPEN — the link not yet written. Nothing is marked beyond what its checks support.

---

## 20. How we arrived here

The route was the reverse of the exposition, and worth one paragraph because the method is part of the result. The ring, its moves, and the locate count came first, from asking what the smallest non-resting distinction forces; the witness machinery came from asking why one bit of a difference reading never resolves; the carry came last, from a plainer question — what a counter does when it overflows — and it turned out to close the circle the other parts had left open. The exposition inverts this because the finished object reads best from its center outward, but the work walked up from behind each named object by asking what constraints made it unavoidable, and kept only what ran. Where a step was a reading rather than a theorem, it is marked as one; where a count was claimed and the check later disagreed, the check won and the claim was rewritten to what the check showed — including the §6 hinge, which a check pinned to width four and up before it went in, and the carry gate, which was characterized wrongly once (as computing an AND) and corrected to what it is, a match detector, before the section was written. The carry arrived late and plainest: the overflow already sitting at the closing edge is, read through the facing, a universal gate, so the odometer the earlier sections had been circling was a computer the whole time. Then came the correction to that enthusiasm, which is the better half of the story. Asking what a one-way carry can do in general showed that the whole class is a change of coordinates away from a plain counter, which is why the processor of §12 had to be handed a schedule: nothing that can be absorbed into its own address decides anything. That pushed the work to reciprocity, where the receiver acts back on the provider and there is nothing left to subtract — and there the two reflections of §3 reappeared one level up, with a contact on the same $\sqrt N$ boundary the edge reading had found at the start. Several claims died on the way and are recorded rather than removed: an enumeration that omitted multi-zero words, an origin asserted to be unique that has two, a hinge claimed at every width that holds from the fourth, an orbit pairing that was an artifact of a square, and a sentence of ours claiming that §5–§11 held for any admissible ring — which a count over all $123$ of them refuted, since the locate count is not shared. That last one is the useful kind of error: the correction is sharper than the claim was, because it says exactly which results are about the ring and which are about any ring that faces itself. The circle is not a metaphor imposed on the material. It is where the work kept arriving: at a ring one width up, holding the same closing edge, and then at that edge again as a boundary the field reconnects for itself.
