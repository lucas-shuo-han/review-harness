# CS170 Fall 2026 — Graphs Final Review Sheet Outline

## G1. Exam Rules, Graph Representations & Traversal Foundations
*Budget: 250 words.* Foundation section establishing official exam logistics, graph data structures, and basic DFS/BFS traversal mechanics used throughout G2–G7.

### G1.1 Exam Rules & Scope
State official policies: quizzes Thu 9/24, Thu 10/29, Tue 12/1 (10%); Midterm 1 Thu 10/1 8–10pm (25%), Midterm 2 Thu 11/5 7–9pm (25%), Final Tue 12/15 3–6pm (35%), curved; participation 5%; HW optional/ungraded; discussions optional but exam-relevant; no cheat-sheet or calculator rule stated. Scope: Lec 5–7, Disc 3, HW 3–4, Lec 10 MST, HW 5 Q4 only.

### G1.2 ★ Graph Representations & Complexity
State $n=|V|$, $m=|E|\le n^2$, directed $\deg=\text{in-deg}+\text{out-deg}$; adjacency matrix ($O(n^2)$ space, $O(1)$ edge query, $O(n)$ neighbors) vs. adjacency list ($O(n+m)$ space, $O(\deg u)$ query/neighbors). Include Lec 5 Facebook scale example ($n=2.91\text{B}$, avg 338 friends, $m\approx 500\text{B}$, matrix $\approx 1\text{M TB}$).

### G1.3 ★ DFS, Pre/Post Intervals & BFS
State `explore`/`dfs` reachability proof, `ccnum`, $O(n+m)$ runtime, ancestor test $\text{pre}[u]<\text{pre}[v]<\text{post}[v]<\text{post}[u]$, and BFS queue for unweighted shortest distances in $O(n+m)$. Pitfall: undirected DFS non-tree edges are strictly back edges (no forward/cross).

## G2. Directed DFS, DAGs, SCCs & 2-SAT
*Budget: 400 words.* Extends G1's traversal intervals to directed graphs for edge classification, cycle detection, topological ordering, SCC decomposition, and 2-SAT.

### G2.1 ★ Directed Edge Classification & Topological Sort
State the 4 edge types via pre/post intervals (back $\iff \text{post}(u)<\text{post}(v)$), DAG $\iff$ no back edge, topological sort by decreasing $\text{post}$, and unique topo order $\iff$ semiconnected DAG $\iff$ Hamiltonian path (Disc 3 Q3). Pitfall: topo sort uses decreasing (not increasing) $\text{post}$.

### G2.2 ★ Strongly Connected Components & Kosaraju
State SCC equivalence, meta-graph DAG property, $\text{finish}(C)>\text{finish}(C')$ for meta-edge $C\to C'$, and Kosaraju $O(n+m)$ (DFS on $G^R$, then `explore` on $G$ by decreasing $\text{post}^R$, producing SCCs sink-first). Include Disc 3 10-vertex example (`A[1,6] B[2,3] E[4,5] C[7,20] J[8,19] F[9,18] D[10,11] H[12,17] I[13,16] G[14,15]`; tree `A->B,A->E,C->J,J->F,F->D,F->H,H->I,I->G`; back `D->C,G->H`; cross `C->A,H->A,I->E,G->B`; SCCs `{A},{B},{E},{C,J,F,D},{G,H,I}`; meta-edges `CJFD->GHI, CJFD->A, GHI->A, GHI->E, GHI->B, A->E, A->B`); pitfall: $G^R$ first, $G$ second.

### G2.3 ★ 2-SAT via Implication Graph
State $G_I$ ($2n$ nodes $x,\neg x$; clause $(\alpha\vee\beta)\mapsto \neg\alpha\to\beta, \neg\beta\to\alpha$, $2m$ edges), satisfiable $\iff$ no $x,\neg x$ share an SCC, sink-SCC assignment in reverse topo order, $O(n+m)$ (HW 4 Q2). Pitfall: one-way path $x\to\neg x$ alone is not UNSAT.

### G2.4 Structural SCC Counting (HW 4 Q1)
State SCC counts for weakly connected graphs: $n-1$ edges (tree) $\Rightarrow n$ SCCs; every vertex degree 2 ($n\ge 3$, single cycle) $\Rightarrow 1$ or $n$ SCCs ($n=5$ with 2 SCCs impossible); $n$ edges (unicyclic, cycle length $c$) $\Rightarrow n-c+1$ if directed cycle else $n$.

## G3. DFS & BFS Structural Applications
*Budget: 350 words.* Applies G1–G2 traversal hooks (pre/post, low-link, BFS layers) to solve structural tree and connectivity problems from Disc 3, HW 3, and HW 4.

### G3.1 ★ Tree DFS Template & Distant Descendants
State `PreVisit` (top-down) vs. `PostVisit` (bottom-up) DFS template (Disc 3 Q4: longest downward path, max path/subtree edge) and HW 3 Q1 distant descendants in $O(|V|)$ via path stack for $K$-th ancestor $a[v]$ and $d[a[v]]\mathrel{+}=s[v]$. Pitfall: avoid $O(K|V|)$ upward ancestor walks.

### G3.2 ★ Bridges, Cut Vertices & Bipartiteness
State $\text{low}[v]=\min(\text{pre}[v],\text{low}[\text{children}],\text{pre}[\text{back}])$, bridge $(p,v)\iff \text{low}[v]>\text{pre}[p]$, non-root cut vertex $\iff \exists c:\text{low}[c]\ge\text{pre}[v]$, root $\iff \ge 2$ DFS children (HW 3 Q2); bipartite $\iff$ no odd cycle via DFS depth parity, single odd cycle $\Rightarrow \le 3$ colors (HW 3 Q4).

### G3.3 Tree Centroids & BFS Vertex Separators
State centroid definition (components $\le n/2$, greedy walk into child $>n/2$, non-unique; $O(n\log n)$ distance-$K$ pairs via centroid decomposition, HW 3 Q3) and BFS layer separator $S_i=\{x:\text{dist}(u,x)=i\}$ of size $\le (n-2)/(d-1)$ in $O(|V|+|E|)$ (HW 4 Q3).

## G4. Single-Source Shortest Paths: Dijkstra & Bellman-Ford
*Budget: 350 words.* Generalizes G1's unweighted BFS shortest paths to weighted graphs with non-negative weights (Dijkstra) and arbitrary weights (Bellman-Ford).

### G4.1 ★ Dijkstra's Algorithm & Priority Queue Tradeoffs
State cut invariant ($K$ finalized, $U=V\setminus K$), relaxation + `DecreaseKey`, and PQ runtimes ($n$ Insert, $n$ DeleteMin, $m$ DecreaseKey): array $O(n^2)$, binary heap $O((n+m)\log n)$, Fibonacci $O(n\log n+m)$. Include Lec 7 example (undirected weighted graph $\{s,A\}5,\{s,B\}1,\{A,B\}3,\{A,C\}1,\{B,C\}6$ so $B$ relaxes $A$; finalize $s(0),B(1),A(4\text{ via }B),C(5\text{ via }A)$); pitfall: non-negative weights only (fails on negative edges), direct edges may not be shortest.

### G4.2 ★ Bellman-Ford & Negative Weights
State safe `update(u,v)` ($\text{dist}[v]\ge d(s,v)$), $n-1$ rounds over all edges in $O(nm)$ (induction on $\le k$ edges; simple shortest path has $\le n-1$ edges). Pitfall: a negative cycle makes shortest paths ill-defined; shortest paths are well-defined when all cycles have positive length.

## G5. Graph Modeling & State-Space Reductions
*Budget: 250 words.* Uses G4's Dijkstra on an augmented state graph when running shortest paths independently fails under coupling constraints.

### G5.1 ★ Road Trip Counterexample (HW 4 Q4a)
State the $r=1000$ counterexample ($v_B\to v_1(100), v_1\to v_3(100), v_B\to v_2(1), v_2\to v_3(1), v_3\to v_C(1), v_2\to v_4(100), v_4\to v_C(100)$): Car 1's shortest path $v_B\to v_2\to v_3\to v_C$ ($3+3r$) blocks car 2, whose best response is waiting 1 day at $v_B$ and taking the same path ($3+4r$), total $6+7r=7006$, whereas disjoint routes $(v_1,v_3)$ and $(v_2,v_4)$ cost $402+6r=6402$. Pitfall: cannot run Dijkstra twice sequentially.

### G5.2 ★ Product-Graph Reduction & Runtime (HW 4 Q4b)
State product graph $G'$ with city-pair states $(v_1,v_2)$ excluding intermediate $(v,v)$ for $v\notin\{v_B,v_C\}$, start $(v_B,v_B)$ to $(v_C,v_C)$, edge costs (both drive $c_1+c_2+2r$, one waits $c_i+2r$, one at $v_C$ $c_i+r$). Run Dijkstra: $O(n^2)$ vertices, $|E'|=O(m^2+nm)\subseteq O(n^2m)$ edges (official states the coarser $O(n^2m)$), $O((m^2+nm+n^2)\log n)$ binary heap / $O(m^2+nm+n^2\log n)$ Fibonacci heap (coarser official forms $O(n^2 m\log n)$ / $O(n^2 m+n^2\log n)$).

## G6. Minimum Spanning Trees: Cut Property, Kruskal & Prim
*Budget: 450 words.* Shifts from single-source paths (G4–G5) to globally connecting all vertices at minimum total weight via greedy cut selection.

### G6.1 ★ Cut Property & Meta-Algorithm
State spanning tree ($n-1$ edges), Cut Property proof via cycle exchange $T'=T\cup\{e\}\setminus\{e'\}$, meta-algorithm induction, and the remark that distinct edge weights give a unique MST (HW 5 Q4). Pitfall: cut $(S,V\setminus S)$ must have no $X$-edge crossing.

### G6.2 ★ Kruskal's Algorithm & Union-Find
State ascending edge sort, add $e$ if acyclic (component cut fits meta-algorithm), and Union-Find with union-by-rank + path compression (`makeSet` $O(1)$, `find`/`union` $O(\log n)$). Runtime: $O((m+n)\log n)$, or $O(m\log n)$ when connected.

### G6.3 ★ Prim's Algorithm, Fast Prim & Dijkstra Comparison
State tree growth from $A$, fast Prim PQ update $\text{dist}[z]>w(v,z)$ for $z\in Q$ vs. Dijkstra's $\text{dist}[v]+w(v,z)$, and runtimes: binary $O((m+n)\log n)$, Fibonacci $O(m+n\log n)$ (beats Kruskal when dense $m\gg n\log n$; sparse $m=O(n)$ tie). Pitfall: Prim keys on single edge $w(v,z)$, not path distance $\text{dist}[v]+w(v,z)$.

### G6.4 ★ Lec 10 9-Vertex Worked Example
State graph (`AB4,AH8,BC8,BH11,CD7,CI2,CF4,DE9,DF14,EF10,FG2,GH1,GI6,HI7`): Kruskal selects `GH1,CI2,FG2,AB4,CF4,CD7,AH8,DE9` (cost 37 vs. slide spanning tree `AB4,BC8,CD7,DF14,EF10,BH11,HI7,IG6` cost 67); fast Prim from $A$ gives `dist` `A0 B4 C8 D7 E9 F4 G2 H1 I2` and `prev` `A- B:A C:B D:C E:D F:C G:F H:G I:C`. Because weights tie (AH = BC = 8), Prim's MST uses `BC8` instead of `AH8`, still cost 37: equal weights can yield multiple MSTs.

## G7. Borůvka's Algorithm & Master Pitfalls
*Budget: 250 words.* Completes MST algorithms with parallel multi-cut growth (Borůvka) and consolidates cross-topic pitfalls from G1–G7.

### G7.1 ★ Borůvka's Algorithm (HW 5 Q4)
State algorithm (distinct weights): each round add lightest outgoing edge $e_i$ per component $S_i$ to $T$; Cut Property $\Rightarrow$ unique MST; $\ge k/2$ edges added per round halves components $\Rightarrow \le\log|V|$ rounds, $O(|E|\log|V|)$ total (1926, parallelizable). Pitfall: each edge touches $\le 2$ components, giving $\ge k/2$ (not $k$) new edges.

### G7.2 ★ High-Yield Algorithm & Pitfall Matrix
State compact comparison table: BFS vs. DFS, Dijkstra vs. Bellman-Ford vs. Prim (weights, update rule, runtime), Kruskal vs. Prim vs. Borůvka, plus top exam traps (undirected back-only, decreasing post, Kosaraju $G^R\to G$, 2-SAT mutual reachability, Cut Property no-crossing condition).

## Diagram plan
- `D1` (`G2.2`): Disc 3 10-vertex directed graph (A top; B,E,C second row; I,D third; G,H,F,J bottom), each vertex labelled `[pre,post]`; tree edges solid, back edges dashed and labelled B, cross edges dotted and labelled C.
- `D2` (`G4.1`): Lec 7 4-vertex undirected weighted graph (`s,A,B,C`, edges sA 5, sB 1, AB 3, AC 1, BC 6) with final distances s 0, B 1, A 4, C 5.
- `D3` (`G5.1`): HW 4 Road Trip 6-vertex graph (`vB,v1..v4,vC`): edges vB->v1 100, v1->v3 100, vB->v2 1, v2->v3 1, v3->vC 1, v2->v4 100, v4->vC 100; highlight shortest path vB->v2->v3->vC vs routes through v1 and v4.
- `D4` (`G6.4`): Lec 10 9-vertex graph (A-I, layout A left; B,C,D top/mid; H,I,G,F bottom; E right) with MST edges GH1, CI2, FG2, AB4, CF4, CD7, AH8, DE9 solid and remaining edges light.
