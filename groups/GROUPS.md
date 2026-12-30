# Independent subset audit for m = 2n + 2

Run in this directory with GCC or Clang on a Unix-like system.

```sh
g++ -std=c++17 -O3 -Wall -Wextra -pedantic groups.cpp -o groups
./groups --extended > observed.txt && diff -u groups.txt observed.txt
```

The default run without `--extended` ends at h = 10. The reference run includes h = 11. Require a zero exit status and the final COMPLETE line for the intended range. An interrupted or unfinished run has unknown status. On a failed check the witness identifies the profile by a base-three integer with row 0 as least significant digit. Digits 0, 1, 2 select S, L(0), L(1). Subset bit i selects row i. A failed implementation check needs diagnosis before drawing a mathematical conclusion.

## What is counted

The column tests inspect every off-diagonal entry, omission and column pair for 6 ≤ h ≤ 128. For 6 ≤ h ≤ 11 the subset audit reconstructs the chosen item sets and intersects their complements for every nonempty group of every ternary profile. This gives 3^h (2^h − 1) pairs per h, 435,081,780 in total. The nine choices for the two triples do not enter these counts. Their interaction with the six selected items is a separate check.

Let F be the uncovered typed items in the full profile. W below omits all four c items. Groups containing only short rows are checked by their exact union. For a group of long rows only, when the profile includes a short row and |F| ≥ 2, the audit even charges two unreserved c items. For the other relevant groups the check locates every excess of |W ∖ F| over 2j, where j counts omitted rows. It verifies the structure of each excess and intersects the permissible block choices for y over the entire profile, for either tie choice of the majority. Both types must remain possible. No matching implementation is used.

- `short_only` counts nonempty groups with no long row. `excess_unrestricted` counts those for which |W| > 3+j. The short-only formula is 2j+2, so the bound 3+j needs at least one long row. For example, omitting two rows from an all-short profile gives six missed items against five.
- `A_f0`, `A_f1` count j = 1 excesses by |F|. `B` counts j = 2 excesses, with `B_q3` and `B_q4` restricted to three and four long rows in the full profile.
- `y_q3`, `y_q4` count residual excesses after reserving the opposite anchor to the majority bit, counting both choices on ties. For each such group the audit checks that a single additional block item of either required type suffices.

## A sharper statement for A

If three typed items become newly uncovered when row t is removed, an anchor must be among them. All remaining long rows have one bit and t has the other. The two other fresh items cannot lie in the same block, since t covered both. They occur in two remaining long blocks i and k and have opposite types by the two-deficit argument. Thus e(t,i) and e(t,k) differ. By antisymmetry e(i,t) and e(k,t) differ too. Rows i and k cover both items of block t. The only possible source of a previously missed typed item has disappeared, so F is empty. The zero column A_f1 is therefore predicted for every h.
