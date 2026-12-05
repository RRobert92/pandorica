# EXP-003 — Join decision against a curated Amira stitch

- **Date:** 2026-12-04 to 2026-12-05
- **Status:** done
- **Data kind:** real
- **Code:** pandorica 1.6.0 (`matching/mt_endpoints.py`, `decide_joins` in `matching/matcher.py`,
  `_find_joins` in `pipeline/core.py`); baseline: pandorica 1.5.0.

## Question

How many of the microtubule joins that an expert accepts does the stitcher make, and how many does
it make that the expert would not? Then: which parts of the pipeline lose or invent joins, and does a
fitted join model fix them without breaking the alignment on stacks that have no ground truth?

## Ground truth

A five-section metaphase stack (sections 06–10, four interfaces), stitched with the Amira Serial
Section Aligner and then curated by hand. The data stay local; they are not in the repository.

- The stack file stores every Amira match as temporary; the curation lives only in the edited
  spatial graph (deleted pieces, trimmed tips, hand-added segments). A join counts as ground truth
  when both of its pieces survive in the edited graph: 1,242 joins.
- 43 doubtful cases were reviewed by an expert on 2026-12-05, using a depth slider through the
  volume. 16 curated joins were judged wrong (all large sideways jumps of 340–670 nm), one join
  was added, and 3 unsure cases were set aside: 1,226 joins.
- One reviewed case is still disputed (section 07 end 447 ↔ section 08 end 321). It is scored as wrong.

Scores: recall = curated joins made / 1,226; precision = joins made that are curated / joins
made. A made join outside the curation is split into *wrong partner* (the curated join for that
end is a different one), *deleted piece* (one of its pieces was deleted by the curator, so the
curation cannot judge it), and *no evidence* (neither).

## What was wrong in 1.5.0 (323 curated joins missed, before the review)

| cause | joins lost |
|---|---|
| the assignment forces as many pairs as possible: in 128 of 153 cases the curated pair was cheaper than both pairs chosen instead | 160 |
| the boundary zone (outer 15% of Z, about 30 nm) is too thin: curated joins use ends up to 70–86 nm from the face | 100 |
| the 30° direction gate on the in-plane direction blocks steep microtubules | 36 |
| split at export, other steps | 20 |

The end extraction also sorted each microtubule's points by Z, so for flat or wavy microtubules
(9% have non-monotone Z along the path) the "end" could be an interior point: 60 of 4,783 ends move
by more than 100 nm when taken along the path.

## Result (image-coarse path, reviewed ground truth)

| version | joins | recall | precision | F1 | wrong partner | deleted piece | no evidence |
|---|---|---|---|---|---|---|---|
| 1.5.0 | 1,108 | 0.749 | 0.829 | 0.787 | 82 | 103 | 5 |
| 1.6.0 | 1,304 | 0.958 | 0.900 | 0.928 | 6 | 115 | 9 |

Precision leaving out the deleted-piece joins: 0.913 → 0.987. Of the reviewed cases, 1.6.0 makes 16
of the 22 joins the expert confirmed and 7 of the 30 the expert rejected (1.5.0: 3 of 22, 6 of 30).

Graph-only path (no volumes; poses solved from the microtubules): F1 0.574 with the search matcher's
pairs as joins, 0.936 with the join decision (2 wrong partner).

Learned along/across slack ratio per interface: 2.55, 2.08, 1.22, 2.66.

## Steps on the way (frozen alignment, mixture model, scored on reviewed ground truth)

| change | F1 | wrong partner |
|---|---|---|
| 100 nm zone, ends sorted by Z | 0.902 | 14 |
| tip taken along the path | 0.916 | 9 |
| + direction over 100 nm, skipping the last 15 nm | 0.918 | 7 |
| + learned along/across slack | 0.926–0.928 | 6 |
| + neighbours' shared shift | 0.929 | 4 |
| straightening bent tips (on top) | 0.929 | 3 |
| a simple fix instead (price for an unmatched end + 3D angle gate) | 0.886 | 39 |

Bent-tip straightening was left out: no gain beyond one conflict.

## Checks while porting to the project code

- The production code reproduces the experiment's joins exactly (1,331 of 1,331) before the fix below.
- The experiment's along/across ratio was too high by √2: its formula had a factor 2 under the
  square root, as if the sideways offset had two axes; in the plane it has one. With the fix:
  F1 0.927 instead of 0.929.
- The search matcher's clean-up filters (crossing repair, smoothness, rigid outliers) add nothing
  after the join decision (F1 0.927 with or without them) and were left out of it.
- An independent code review then found and fixed: directions stretched away from unit length
  by an anisotropic pose; a spread fit that collapsed when only one depth bin was populated; the
  missing normalisation of the along-fibre stretch in the offset density; directions rotated
  twice before the warp's tangent term. Final numbers above are after these fixes (F1 0.928).

## Stacks without ground truth (1.6.0)

Every interface stays accepted and chainable on C. elegans FemalePN (143 joins), C. elegans
MaleMeiosis (1,040 joins) and Monopoles (10,116 joins over 10 interfaces; 1.5.0 made 9,769). On
Monopoles the rotation rescue fires on interfaces 7 and 9.

## Limits

- One curated stack, four interfaces. The numbers show the method works on this kind of data; they
  are not a general accuracy.
- The curation itself is good but not perfect: 16 of 43 doubtful curated joins were wrong.
- Joins to pieces the curator deleted cannot be judged and count against precision.
- The evaluation scripts live in the local scratch workspace, not in the repository.
