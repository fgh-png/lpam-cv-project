# Visibility and topology follow-through

The user requested continuing through small experimental milestones. This cycle includes a full factorial development study and fresh input validation, rather than ending after a single case or weight probe. No course report/PDF is generated.

Diagnosis from the existing pair9 logs: the legacy penalty chooses original-size updates in the first two regions and skips the third. Although these create fewer total negative-map pixels than the seam-only choices, the final common-visible region has more negative determinants. Penalizing all hidden map deformation is therefore not interchangeable with protecting visible output. Newly exposing already damaged source-A pixels also incurs no incremental-map penalty in v1.

Keep lambda0.1, all candidate margins, SIFT Flow, taper and graph cut fixed. Test two factors: (1) visible-before-or-after weighting, retaining 0.1 weight for hidden pixels and charging existing risk when newly exposed; (2) topology coefficient10 rather than2. This yields legacy, visibility-only, topology-only and combined. A fixed ROI denominator prevents candidate-size dilution. No blanket protection or new hard veto is introduced.

Check pair9/20 first for legacy image/mask/metric parity, then continue ALL20 with all four groups without retuning based on intermediate outcomes. Save complete candidate traces, visible/hidden cost, newly exposed negative pixels, geometry maps and outputs. Before outputs, the config records the selection conditions; failed modes are retained. All20 remain development data.

Acquire fresh public inputs in a fixed order, deduplicate against development images and the earlier inspected Parallax scenes, review inputs only and freeze their hashes before method outputs. Run the frozen comparison on every selected input, retaining failures. Existing five validation pairs are not fresh validation for this cycle. A failure to satisfy development conditions will be reported, not hidden by selecting the best-looking external examples.
