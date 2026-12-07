# TM25S force-sensing evidence — official FT configuration selected

## Retail-standard identity recheck

**Retail equipment is not ambiguous:** the captured TM25S product page gives
25 kg payload and 1,902 mm reach and explicitly describes a built-in force/
torque sensor at the robot end. The linked catalogue's TM25S column gives the
same payload/reach, an eye-in-hand camera, and “Force Sensing Standard.”
Thus the advertised retail product includes end-of-arm force/torque sensing;
the evidence does not support replacing that statement with joint-only sensing.

**The source-to-retail revision mapping is still unestablished.** The pinned
README labels its table “Xacro Model Name,” with the following TM25S series row;
the usage guide repeats it in lowercase:

| Repository configuration heading | README name | Entry file |
|---|---|---|
| Standard | TM25S | `tm25s.urdf.xacro` |
| Standard-X | TM25SX | `tm25sx.urdf.xacro` |
| FT | TM25SFT | `tm25sft.urdf.xacro` |
| FT-X | TM25SXFT | `tm25sxft.urdf.xacro` |

“XFT” refers to the file-name suffix `sxft`; the documentation calls this
configuration “FT-X.” The guide defines FT as camera plus integrated FT sensor
and FT-X as FT sensor without camera. Therefore **tm25sft is the strongest
equipment-level candidate for the advertised camera-equipped retail TM25S**;
tm25sxft would omit its camera. That is an inference from features, not an
explicit maker crosswalk between the catalogue's retail SKU/revision and
these nominal model files. The README also explicitly names the non-FT
source “Standard / TM25S,” so its “Standard” heading must not be silently
equated with the catalogue's “Force Sensing Standard.”

Both entry files expose only `ns`, `prefix`, `color` and `dae_parse_gzskin`.
There is **no FT toggle argument** on `tm25s.urdf.xacro`. The FT entry directly
includes `macro.tm25sft-nominal.urdf.xacro` and calls `xacro:tm25sft`; a switch
would select a different description and geometry, including the 39 mm
distal change below.

**Decision:** replace the earlier plain-source candidate `fea5ef0e29a6` with
the complete official `tm25sft.urdf.xacro` configuration at the same pin.
Camera plus integrated FT sensor is the equipment-level match to the maker's
retail description. This selection follows the user's explicit decision.
The absent retail SKU-to-file-name crosswalk remains a visitor disclosure;
it is not presented as an explicit maker certification of the mapping.
No X variant is used. No reviews or publication are performed.

Additional retained file: `review/techman-tm25s/sources/tm25sft.urdf.xacro`,
retrieved from the same pinned repository path; SHA256
`d98c07d48a33930c15cf452da294ab08e98e14695fa1b8d2d6077b9780140da2`.

## Pinned source meaning

Repository `TechmanRobotInc/TM_Cobots_ROS2_Description`, commit
`377e2aacd95318903bc293bf694a044801e78128`,
`tm_description/TM_Cobots_ROS2_Description.md`, lines 11–14:

> Standard Configuration: Base robot model equipped with the integrated
> Eye-in-Hand Camera module.

> FT Configuration: Advanced variant featuring both the Eye-in-Hand Camera
> and an integrated Force-Torque (FT) Sensor.

The guide calls FT **integrated**. It does not say that standard retail
force sensing is joint/internal sensing, nor that FT is an externally
purchased flange accessory.

The two pinned macros under `tm_description/cobot_s/tm25s_description/xacro/`
give these `joint_6` origins:

- `macro.tm25s-nominal.urdf.xacro`: `0.000000 -0.152950 0.000000`
- `macro.tm25sft-nominal.urdf.xacro`: `0.000000 -0.191950 0.000000`

The FT source uses a distinct `meshes/tm25sft/` directory and has a **39 mm
longer distal offset**. This is a geometrically distinct tool-end
configuration, not merely a software flag. Both descriptions contain the
fixed `ft_frame`; that frame alone proves neither sensing nor sensor geometry.
The whole FT entry and its original FT mesh directory replace the plain entry;
no individual component is spliced into a plain model.

## Retail claim

[Archived maker product page](https://web.archive.org/web/20260215175519id_/https://www.tm-robot.com/en/tm25s/):

> Equipped with a built-in Force Torque Sensor at the end of the robot

[Linked maker catalogue, printed p10 / PDF page 1](https://web.archive.org/web/20260119124650id_/https://www.tm-robot.com/TMdownload/5056/en/131861/tm-robot-catalog_251017en_p10-p11.pdf):

> Force Sensing Standard

This label spans the TM25S/TM30S columns. The same table includes force and
torque ranges of ±300 N and ±30 Nm. It does not describe joint-only/internal
sensing without tool-end geometry. “Built-in” and “integrated” do not establish
that the retail robot uses the shorter non-FT source exterior.

**Conclusion:** FT denotes an integrated force/torque-sensor configuration
with a changed distal offset, matching the described retail equipment.
There is no basis for an internal-joint-sensing versus external-accessory
distinction. The official FT model is selected, with the missing explicit
SKU/file crosswalk disclosed. This is candidate preparation, not review approval.

## Other discrepancies (disclosure only)

- Repeatability: listing 0.03 mm; maker catalogue ±0.05 mm.
- Mass: FT nominal inertial sum **79.772 kg** (about 79.8 kg), versus the
  earlier plain source's 79.201 kg (about 79.2 kg); listing and maker 82.1 kg.
  The FT `mass_6` is 1.291 kg instead of 0.720 kg. Simulation inertia is not
  measured retail weight.
- No listing/spec, inertial or scale edits.

## Retained evidence hashes (SHA256)

Files are in `review/techman-tm25s/sources/`:

| File | SHA256 |
|---|---|
| `source-usage.md` | `89d2ada0cdc980a0590f3c52c91bf66264a8fd26a3889322c6562a71c023b345` |
| `maker-product-page-20260215.html` | `4ef5590ffb2fa63326902559b83344ae885c59ce2857f2aaacbb61184238f115` |
| `maker-catalog-251017-p10-p11.pdf` | `34c231d47e8838c70ea807cc00f1e0d58f616f9fcf1c2930f977c89fe9e1586b` |
| `macro.tm25sft-nominal.urdf.xacro` | `9dbe16bd65ceb39b268f034b0cdcce54b28c64bc7ce6c4230cb5582a72962228` |

FT mesh, entry, macro and shared-dependency hashes are recorded in
`source-audit.json`; local download receipts are in
`review/techman-tm25s/sources/ft-payload-receipts.json`.
