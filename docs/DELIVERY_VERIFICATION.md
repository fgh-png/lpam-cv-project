# Delivery verification

Main method: `visibility`, lambda0.1. A new public two-image entry point and
independent release validation preserve the frozen algorithm. A local smoke
check passed one input/six methods: metrics, decoded pixels, masks and H match
recorded references. Full clean-checkout validation and repeated timing are
in progress on the delivery branch and are not yet claimed complete.

The clean check uses a new source checkout, no copied experiment caches or
dependencies, a fresh MATLAB process and `restoredefaultpath`. Pinned upstream,
VLFeat and inputs are downloaded anew. Installed MATLAB R2024b/toolboxes and
the Windows machine are shared; this is not a separately provisioned OS.

All25 inputs and six methods are compared with metric, decoded-pixel and mask
references. H is only compared: inference recomputes registration and never
reads a saved H or intermediate panorama. All141 upstream hashes are checked.

Repeated timing covers all20 native development pairs, three repetitions of
LPAM, seam-only and visibility after full method warmups. Invocation order
cycles. The timed section is local correction, including candidate scoring
and required geometry. Registration, initial seam, final evaluation and IO
are excluded and distinguished. Every timed output must match image/mask
references. Normal desktop scheduling/default MATLAB threading apply.

Final results will replace this provisional status after checks finish.
