# Proposed local improvement

## Evidence and problem

LPAM uses a fixed 21-pixel quality detector, merges detected components, and
estimates SIFT Flow inside their rectangular bounding boxes. Its original
correction boxes are already variable in size. Renaming this operation
"adaptive patches" is not a contribution. The paper also already ablates
quality-window sizes and sigmoid beta.

Two local limitations motivate our proposal:

1. A thin correction box can omit useful neighboring correspondences. Its
   flow search and clamped sampling cannot use surrounding content.
2. The directional sigmoid is not an exact boundary condition: at beta=8,
   its endpoints are about 0.018 and 0.982. It does not force zero displacement
   around the whole write-back perimeter. Large residual motion can create
   new discontinuities. The paper's Figure 6 discusses related failures.

Repeated objects, occlusions and moving people are additional limitations.
The proposed local adjustment cannot promise to solve all of them. SSIM
improvement is not proof of object integrity or correct geometry.

## Proposal: context alignment with source-ownership boundary constraints

Keep the quality detector, SIFT Flow backend, initial registration and local
graph cut. Separate the region used to **estimate flow** from the region
actually **written back**:

1. Extract the original correction box R. Expand the estimation context by
   m=max(12,ceil(0.25 min(height(R),width(R)))), clipped to the canvas.
2. Estimate SIFT Flow on the expanded pair, then crop its displacement field
   to R. Keep the original beta=8 directional weighting.
3. Let E be perimeter pixels belonging to source A in the existing seam mask.
   The local graph cut should retain the original boundary labels. Source B
   is not warped; A displacement therefore only needs an identity constraint
   at perimeter pixels that will actually be composited from A.
4. Compute d(x)=distance(x,E), q=clip(d/b,0,1), and g=3q²−2q³, where
   b=max(1,min(10,floor((min(height(R),width(R))−1)/4))). If E is empty, g=1.
   Multiply the weighted displacement by g. Write only R and recompute its
   local seam with the original boundary terminals.

At E, displacement is exactly zero and the smoothstep derivative is zero.
This constrains the displacement field; it is not a guarantee against
interior foldovers or all visible seams. Check actual post-cut ownership,
valid image support, Jacobian determinants and full-panorama boundary jumps.
Intersecting or overlapping correction boxes also require sequential testing.

This is a course-project design hypothesis, not a claim of literature-wide
novelty. Distance tapering itself is a standard construction; the proposed
contribution is its source-ownership constraint combined with separate
estimation context in the LPAM local correction stage.

## Implementation and evidence limits

`matlab/realign_context_boundary.m` implements the regional prototype.
`run_patch_pilot.m` compares original, context, all-edge taper and both.
`run_ownership_pilot.m` adds context plus source-ownership taper.

The original branch is checked against upstream flow output to 1e-10.
The all-edge version checks zero perimeter displacement and unchanged edge
RGB samples. The ownership version checks zero displacement at A-owned
perimeter pixels. These checks establish implementation properties only.

Pilot scenes 1, 10 and 18 were already inspected, and the largest detected
box is selected deterministically in each scene. They are exploratory,
not held-out examples. Regional seam scores cannot be averaged into a paper
dataset score. See `PILOT_RESULTS.md` for results including negative cases.

## Required ablations before a performance claim

- Full-panorama original LPAM, context only, ownership only, and both.
- All-edge taper as a negative-control variant; old acceptance gate retained
  as a documented unsuccessful attempt.
- Same cached VLFeat alignment, fixed 21×21 final scoring and native inputs.
- Report all four consistency metrics, fixed-support scoring, seam continuity,
  invalid support, foldovers, straight-line deformation and runtime.
- Freeze parameters before testing independent image pairs. Context and taper
  widths may be examined on development data, not selected on the test mean.
- If context only remains best, report that result. Do not promote a more
  complicated combined method solely because it sounds more innovative.
