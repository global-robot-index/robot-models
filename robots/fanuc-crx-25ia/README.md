# FANUC CRX-25iA — conversion candidate

Official shared CRX-30iA description, expressly designated by FANUC for CRX-25iA.
Source commit: `fb40c9803a826ba68c7c8e28ba904a25efa7fcd2`.
Entry: `fanuc_crx_description/robot/crx30ia.urdf.xacro`.
Licence: Apache-2.0, with FANUC attribution and conversion changes in `NOTICE`.

Seven visual bodies, 91,578 faces and six revolute joints. Viewer modes:
orbit, parts, documented-link separation and source-joint articulation.
Same geometry, body hierarchy, joint pivots/limits and modes as the existing
CRX-30iA package from the same pin. No optional tooling is included.

Zero-pose exterior envelope (X × depth × height):
**1,117.507 × 557.809 × 1,419.503 mm**. This is not maximum reach.
At source joint positions J2=J3=90°, other joints zero, the flange's horizontal
radius from the base is **1,889.080 mm**, consistent with the existing listing's
quoted upper reach of 1,889 mm. No claim is made that this verifies a
payload-specific working envelope, dynamics, IP rating or every production
revision's cosmetic details.

The source attaches the base 0.75 m above world without pedestal geometry.
Ordinary importer grounding shifts both geometry and joint pivots together.
No guessed transform correction or source geometry replacement is applied.

Current listing name is CRX-25iA, not CRX-25iA/L. Existing database payload
and reach range endpoints are reversed relative to their archived source quotes;
this candidate neither changes those records nor imports a new 30 kg claim.

Evidence and hash checks: `review/fanuc-crx-25ia/sources/`.
Built without rendering. Automatic checks passed; independent review and
publication approval have not been performed.
