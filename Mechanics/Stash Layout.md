> [!info]
> **Type:** How-to · **Updated:** 2026-12-11 · **Game version:** 1.3.5 (stash structure only, no item stats)
> **Tags:** #Type/HowTo #Topic/Stash #Topic/Optimization
> **Depends On:** none
> **Sources:** the operations-research papers under Further reading
> **Code:** none yet

# Summary

You pull some items out of your stash every raid and others once a month. Cases let you fit far more into the stash, but every case you open on the way to an item costs an action. This page asks where each item should go so that, on average, getting what you need takes as few actions as possible.

It sets the problem up exactly, simplifies it until it becomes a classic one (the knapsack problem), solves that, and lists what the simplifications leave out.

> [!abstract] In one line
> Rank items by how often you use them **per cell they take up**. Keep the top of that list loose in the stash and put the rest in cases. Under this page's simplifications, that rule is never worse than the best possible layout by more than one item's share of your retrievals.

# The setting

> [!note] Game facts used (general game knowledge, not sourced here)
> - The stash is a grid of cells. You see the top rows, and scrolling reaches the rest.
> - Every item is a rectangle of cells and can be rotated by 90°.
> - A container (an item case, an ammo case, a med case) takes cells in the grid it sits in, and has its own grid inside. Many hold more cells inside than they take outside, which is why they save space.
> - Some containers accept only certain items: an ammo case takes ammo.

# The problem

> [!definition] Data, known before deciding
> - Items $I = \{1, \dots, n\}$. Item $i$ is $w_i$ cells wide and $h_i$ tall.
> - $p_i$: the probability that the next item you need is item $i$, so $\sum_i p_i = 1$.
> - Grids: $0$ is the stash, and $k$ is the inside of container $k$. Grid $g$ is $W_g$ cells wide and $H_g$ tall, with columns and rows numbered from 1.
> - $A_k \subseteq I$: the items container $k$ accepts. The stash accepts everything: $A_0 = I$.
> - $c$: the time for one action, either opening a container or handling the item itself.

> [!definition] Decision: the layout
> A layout $L$ gives every item a place:
> $$L : I \to G \times \mathbb N^2 \times \{0,1\}, \qquad L(i) = (g_i,\ x_i,\ y_i,\ o_i),$$
> meaning the grid the item sits in, the column and row of its top-left cell, and whether it is rotated. After rotation the item is $\tilde w_i$ wide and $\tilde h_i$ tall, where $(\tilde w_i, \tilde h_i) = (w_i, h_i)$ if $o_i = 0$ and $(h_i, w_i)$ if $o_i = 1$. It covers the cells
> $$C_i = \{x_i, \dots, x_i + \tilde w_i - 1\} \times \{y_i, \dots, y_i + \tilde h_i - 1\}.$$

> [!definition] Depth
> $d(g)$ is the number of containers you open to reach grid $g$:
> $$d(0) = 0, \qquad d(k) = d(g_k) + 1.$$
> This is well defined only if following "sits in" from any container ends at the stash. If container $A$ sat in $B$ and $B$ sat in $A$, the rule would give $d(A) = d(B) + 1 = d(A) + 2$.

Pulling out item $i$ means opening $d(g_i)$ containers and then handling the item, so it takes $T_i = c\,\bigl(1 + d(g_i)\bigr)$. Averaged over which item you need:

$$E[T] = \sum_i p_i\, c\,\bigl(1 + d(g_i)\bigr) = c + c \sum_i p_i\, d(g_i), \qquad \text{using } \sum_i p_i = 1.$$

Neither the added constant $c$ nor the positive factor $c$ changes which layout is best, which gives the problem:

> [!definition] The stash layout problem
> $$\min_L \ \sum_{i \in I} p_i\, d(g_i)$$
> subject to, for every item $i$:
> 1. **Depth:** the containers form a tree under the stash (no cycles), so $d$ is defined.
> 2. **Boundary:** $1 \le x_i,\ x_i + \tilde w_i - 1 \le W_{g_i}$ and $1 \le y_i,\ y_i + \tilde h_i - 1 \le H_{g_i}$.
> 3. **No overlap:** $g_i = g_j,\ i \ne j \implies C_i \cap C_j = \varnothing$.
> 4. **Filters:** $i \in A_{g_i}$.

# Simplifications

> [!axiom] What the results below assume
> - **S0, average time.** We minimize the expected time. A rare deep dig counts only as often as it happens.
> - **S1, free scrolling.** Scrolling costs nothing, so an item's position inside a grid only matters for whether things fit. Only opening containers costs time.
> - **S2, one level.** The cases are already placed loose in the stash and have room for everything. Each item is either loose (depth 0) or in a case (depth 1).
> - **S3, cells instead of shapes.** Item $i$ takes $a_i = w_i h_i$ cells, the stash has $F$ free cells after the cases, and a set of items fits if its cells add up to at most $F$.
> - **S4, known usage.** The $p_i$ are known and don't change.

# Results

> [!proposition] 1. If everything fits loose, there is nothing to optimize
> If the stash has room for every item loose, the best layout keeps every item loose, and its objective is 0.

*Proof.* Every depth is then 0, so the sum is 0. No layout does better, because $p_i \ge 0$ and $d \ge 0$ make the objective nonnegative. <span class="qed"></span>

So with free scrolling, the problem only has teeth when the stash is too small, which is exactly when cases are needed.

> [!proposition] 2. The simplified problem is a 0/1 knapsack
> Under S1–S3, let $z_i = 1$ if item $i$ stays loose and $z_i = 0$ if it goes into a case. The problem becomes
> $$\max_{z \in \{0,1\}^n} \ \sum_i p_i z_i \quad \text{subject to} \quad \sum_i a_i z_i \le F,$$
> a 0/1 knapsack with values $p_i$, weights $a_i$ and capacity $F$.

*Proof.* The objective is $\sum_i p_i (1 - z_i) = 1 - \sum_i p_i z_i$, so minimizing it is the same as maximizing $\sum_i p_i z_i$. The loose items must fit in the $F$ free cells. <span class="qed"></span>

> [!definition] The greedy rule
> Sort the items by $p_i / a_i$, how often each is used per cell it takes up. Go down the list and keep each item loose if it still fits. Let $G$ be the total $p_i$ of the items kept loose, and call the first item that didn't fit the **critical item** $k$.

Ranking by use per unit of space is an old warehouse rule, the cube-per-order index (Heskett 1963), used to decide which goods sit closest to where orders are picked.

> [!theorem] 3. Greedy is within one item of the best
> Under S1–S4, let OPT be the best value of the knapsack in Proposition 2. Then
> $$G \ \le \ \text{OPT} \ \le \ G + p_k.$$

*Proof.* The left inequality holds because greedy's plan is a valid plan.

For the right one, allow items to be cut, so that a fraction of an item can stay loose. Every real plan is also a valid cut plan, so the best cut plan scores at least OPT. Loosening a constraint to get a bound like this is called a relaxation.

The cut problem is solved by filling in $p_i / a_i$ order and cutting the first item that doesn't fit (Dantzig 1957, taken as given here). That plan is the items ranked above $k$ plus a fraction $\theta \in [0, 1)$ of $k$. Greedy keeps at least the items ranked above $k$, so
$$\text{OPT} \ \le \ \text{cut optimum} \ \le \ G + \theta\, p_k \ \le \ G + p_k.$$ <span class="qed"></span>

Greedy can still lose: the second example below is the extreme case. The loss is at most $p_k$, so with many small items, each used rarely, it is small.

# Worked examples

Both examples were checked by trying every possible plan.

> [!example] Illustrative: the rifle loses its spot
> The stash has $F = 4$ free cells.
>
> | Item | $p_i$ | cells $a_i$ | $p_i / a_i$ |
> |---|---|---|---|
> | A (rifle) | 0.40 | 4 | 0.100 |
> | B (meds) | 0.35 | 2 | 0.175 |
> | C (ammo) | 0.25 | 2 | 0.125 |
>
> - Keeping A loose fills the stash and puts B and C in cases: objective $0.35 + 0.25 = 0.60$.
> - Keeping B and C loose puts A in a case: objective $0.40$, the optimum.
>
> The rifle is the most used item, but it takes the most room per use. Greedy takes B, then C, then finds A doesn't fit, which is the optimum here.

> [!example] Illustrative: where greedy loses
> $F = 4$. Item X has $p = 0.30$ and takes 1 cell ($p/a = 0.30$). Item Y has $p = 0.70$ and takes 4 cells ($p/a = 0.175$).
> - Greedy keeps X loose, and Y no longer fits in the 3 cells left: $G = 0.30$, with Y the critical item.
> - The optimum keeps Y loose: $\text{OPT} = 0.70$.
> - With cuts allowed, X plus $\tfrac34$ of Y scores $0.30 + 0.525 = 0.825$.
>
> Bound check: $0.30 \le 0.70 \le 0.30 + 0.70$. Greedy loses because Y alone is as big as all the free space.

# Caveats and further directions

> [!warning] Shapes (S3)
> Counting cells is optimistic. Two separate $2 \times 2$ holes hold 8 free cells, but not a $1 \times 4$ rifle. With real rectangles, checking whether a set of items fits is a two-dimensional packing problem, which is NP-hard, and choosing the set is the two-dimensional knapsack (Caprara and Monaci 2004). The cell count becomes a relaxation, and Theorem 3's bound no longer holds, because space is also lost to awkward shapes.
>
> The practical fix keeps the $p_i / a_i$ ranking but replaces "fits by cell count" with "can actually be placed": try both rotations and put the item in the lowest, leftmost spot where it fits. That is the bottom-left rule (Baker, Coffman and Rivest 1980). MaxRects is a stronger practical heuristic (Jylänki). Inference: in a narrow stash, most shape waste comes from a few big items, so placing those first and filling the gaps with small ones should stay close to the cell count.

> [!warning] More levels (S2)
> Real stashes nest cases inside cases, and you choose which cases to own and where to put them. A case gives more cells inside than it takes outside, so each one trades an extra action on everything inside it for space. Not solved here.

> [!warning] Scrolling (S1)
> With a scroll cost, position inside the stash matters too, and the same use-per-cell idea says the densest items go on the first screen. That is the cube-per-order index's original warehouse setting, where Kallina and Lynn (1976) showed the rule is optimal for a class of layouts.

> [!warning] Finding is not reaching
> The model counts actions, not the time spent spotting an item. People find things by remembering where they are, so a fixed home for each item may beat a layout that is optimal on paper but keeps shifting. Not modeled.

> [!warning] Usage changes (S4)
> Loot comes in, items get sold and loadouts change, which makes this an online problem. For ordered lists, move-to-front (put whatever you just used back on top) is provably within about a factor of 2 of the best strategy (Sleator and Tarjan 1985). How that carries over to a 2D stash is open.

> [!note] Where the $p_i$ come from
> Usage is personal: a population average would lay out someone else's stash. Log what you pull out over a week of raids, or start from your loadout, where each kit item is pulled out about once per raid.

> [!note] Open: Dantzig's fact
> Theorem 3 takes the solution of the cut problem as given. Its proof is a standard exchange argument.

# Further reading

- Dantzig, G. B. (1957). "Discrete-Variable Extremum Problems." *Operations Research* 5(2). doi:10.1287/opre.5.2.266. The greedy-by-ratio solution when items can be cut.
- Heskett, J. L. (1963). "Cube-per-order index — a key to warehouse stock location." *Transportation and Distribution Management* 3(4), 27–31. The use-per-space rule for warehouses, argued from numerical examples.
- Kallina, C., and Lynn, J. (1976). "Application of the Cube-Per-Order Index Rule for Stock Location in a Distribution Warehouse." *Interfaces* 7(1), 37–46. doi:10.1287/inte.7.1.37. Shows the rule is optimal for a class of layouts.
- Baker, B. S., Coffman, E. G., and Rivest, R. L. (1980). "Orthogonal Packings in Two Dimensions." *SIAM Journal on Computing* 9(4), 846–855. doi:10.1137/0209064. The bottom-left placement rule and its worst-case guarantee.
- Caprara, A., and Monaci, M. (2004). "On the two-dimensional Knapsack Problem." *Operations Research Letters* 32(1), 5–14. doi:10.1016/S0167-6377(03)00057-9. The rectangle version of this page's problem, including how far the cell-count bound can be off.
- Sleator, D. D., and Tarjan, R. E. (1985). "Amortized efficiency of list update and paging rules." *Communications of the ACM* 28(2), 202–208. Move-to-front and its guarantee.
- Jylänki, J. "A Thousand Ways to Pack the Bin." A survey of practical rectangle-packing heuristics (Shelf, Skyline, Guillotine, MaxRects), with public-domain code: https://github.com/juj/RectangleBinPack
