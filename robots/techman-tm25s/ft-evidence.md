# TM25S force-sensing evidence — unresolved exterior equivalence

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
No FT geometry was substituted into the standard model.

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
with a changed distal offset. The evidence does not establish “retail internal
joint sensing versus optional external FT accessory.” Consequently standard
source-to-retail exterior equivalence remains unresolved, disclosed to
visitors and retained as an evidence hold. No guessed interpretation.

## Other discrepancies (disclosure only)

- Repeatability: listing 0.03 mm; maker catalogue ±0.05 mm.
- Mass: source nominal inertial sum 79.201 kg (about 79.2 kg);
  listing and maker 82.1 kg. Simulation inertia is not measured retail weight.
- No listing/spec, inertial or scale edits.

## Retained evidence hashes (SHA256)

Files are in `review/techman-tm25s/sources/`:

| File | SHA256 |
|---|---|
| `source-usage.md` | `89d2ada0cdc980a0590f3c52c91bf66264a8fd26a3889322c6562a71c023b345` |
| `maker-product-page-20260215.html` | `4ef5590ffb2fa63326902559b83344ae885c59ce2857f2aaacbb61184238f115` |
| `maker-catalog-251017-p10-p11.pdf` | `34c231d47e8838c70ea807cc00f1e0d58f616f9fcf1c2930f977c89fe9e1586b` |
| `macro.tm25sft-nominal.urdf.xacro` | `9dbe16bd65ceb39b268f034b0cdcce54b28c64bc7ce6c4230cb5582a72962228` |

The standard macro hash is already recorded in `source-audit.json`.
