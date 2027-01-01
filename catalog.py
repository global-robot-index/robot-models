"""Curated catalog: GRI robot -> the best available source model.

An entry is added only after the identity check: same maker, same model and same hardware
generation as the GRI robot (inventory.py only proposes candidates). Preference order:
maker CAD > maker URDF/MJCF > established lab description (Menagerie, ROS-Industrial) > reconstruction.

Fields
  gri       GRI robot slug
  cat       GRI category (selects the part scheme)
  src       see gri_models/sources/resolve.py
  variant   which configuration the file describes (shown under the viewer)
  author    who made the model file (provenance)
  origin    maker | lab | community | gri
  license   SPDX id when the repo's LICENSE file is not machine-readable (else detected)
  fidelity  1-4 (see policy.FIDELITY); description files are 3
  opts      upright / yaw_deg / keyframe / parts {regex: part} / explode (scale)
"""

MJ = 'Google DeepMind (MJCF, from maker CAD)'
ROBOTIQ_PKG = {'robotiq_description': 'git:https://github.com/robotiq/robotiq-ros@2aa9724d6f74a24595ae1eadd9eae0176d447966:grippers/robotiq_description'}
# Kinova's MoveIt "Home" states for the Gen3 (kortex_moveit_config .../gen3.srdf)
GEN3_HOME = {7: {'joint_1': 0.0, 'joint_2': 0.26, 'joint_3': 3.14, 'joint_4': -2.27, 'joint_5': 0.0, 'joint_6': 0.96, 'joint_7': 1.57},
             6: {'joint_1': 0.0, 'joint_2': 0.261, 'joint_3': -2.27, 'joint_4': 0.0, 'joint_5': 0.96, 'joint_6': 1.5708}}
# The end-effector interface module is drawn (independent configurator review, 1 Dec 2026, read Menagerie's note that it
# deleted end_effector_link as the interface being missing).
GEN3_INTERFACE = ("The end-effector interface module is drawn. Kinova's Gen3 user guide r12.0, page 26: 'The interface module has a "
                  "connection interface at the end of the arm, and is surrounded on the sides by a bracelet shell. The vision module "
                  "(when present) is mounted on the top of the bracelet.' The model's last link, bracelet_link, uses Kinova's bracelet "
                  "mesh (bracelet_with_vision_link or bracelet_no_vision_link). The end_effector_link that Menagerie's README says it "
                  "deleted is an empty frame in Kinova's own file (kortex_description/arms/gen3/7dof/urdf/gen3_macro.xacro, line 440 at "
                  "commit ca433b079d672100cb1d42ee27049da548c08e2c: <link name=\"${prefix}end_effector_link\" />), placed 61.5 mm from "
                  "bracelet_link, the 'Last actuator to interface module 61.5' mm of the guide's page 83: "
                  "https://raw.githubusercontent.com/Kinovarobotics/ros2_kortex/ca433b079d672100cb1d42ee27049da548c08e2c/"
                  "kortex_description/arms/gen3/7dof/urdf/gen3_macro.xacro")

# known differences from the real product, shown next to the viewer (en, zh)
G1_VISOR = (dict(en='The dark face visor is not part of the published model, so the face area appears open.',
                 zh='公开的模型不包含深色面罩，因此面部区域显示为镂空。'),)

UR_HOME = dict(shoulder_pan_joint=-1.5708, shoulder_lift_joint=-1.5708, elbow_joint=1.5708, wrist_1_joint=-1.5708, wrist_2_joint=-1.5708, wrist_3_joint=0.0)  # Menagerie UR5e 'home' keyframe
FLEXIV = 'git:https://github.com/flexivrobotics/flexiv_description@2fc4f62329fa95e0280b7a1e45c4392397b401fb:'
FT_RAW = 'https://raw.githubusercontent.com/flexivrobotics/flexiv_description/2fc4f62329fa95e0280b7a1e45c4392397b401fb/config/'
FT_CLAIM = ('The flange offset link7_to_flange z is 0.081 m in ' + FT_RAW + 'Rizon{n}/default_kinematics.yaml and {z} m in '
            + FT_RAW + 'Rizon{n}s/default_kinematics.yaml (43 mm longer); Flexiv lists reach {r} for RIZON {n} '
            'and {rs} for "Rizon {n} + F/T Sensor" (43 mm more).')
FT_PAGE = ('https://www.flexiv.com/product/rizon compares "RIZON 4", "Rizon 4 + F/T Sensor", "RIZON 10" and '
           '"Rizon 10 + F/T Sensor" (reach, weight, force sensing accuracy).')
FRANKA = 'git:https://github.com/frankarobotics/franka_description@7aeeddc449edf8d62b594f9e36a81da53e7796f9:'
# Franka publishes three FR3 arm revisions (fr3 = Arm3R, fr3v2, fr3v2_1) whose differences its README calls subtle;
# Menagerie's FR3 and the configurator assemblies all use the first one, and visitors are told so.
FR3_REV = dict(en='Franka publishes model files for three FR3 arm revisions with subtle differences (fr3, fr3v2 and fr3v2_1); '
               'this model uses the first, fr3, which may differ in details from the arm you receive.',
               zh='Franka为FR3机械臂的三个版本（fr3、fr3v2和fr3v2_1）发布了模型文件，差异细微；此模型采用最早的fr3版本，'
               '细节可能与实际交付的机械臂有所不同。')
FR3_HOME = {'fr3_joint4': -1.57079, 'fr3_joint6': 1.57079, 'fr3_joint7': -0.7853}  # Menagerie's 'home' keyframe
# UFACTORY's files draw the arm (and a gripper when chosen), not the control box that runs it
# (independent configurator review, 30 Nov 2026: the caption must say so; the wording must
# also hold for the gripper models, evidence review 30 Nov 2026).
XARM_BOX = dict(en="UFACTORY's model does not include the control box that runs the arm (AC, or DC as an option).",
                zh='UFACTORY的模型不包含驱动机械臂的控制箱（交流版，或选配直流版）。')

CATALOG = [
    dict(
        gri='hebi-robotics-r-series-actuator', cat='actuator',
        src='git:https://github.com/global-robot-index/robot-models@'
            '2a433147fc51381a84e9de72e9f90715daa38f34:'
            'review/hebi-robotics-r-series-actuator/sources/prepared/r8.urdf',
        variant='HEBI R-Series — R8 straight-connector exterior; gear ratio unspecified',
        author='HEBI Robotics (complete R8 mesh); Global Robot Index (static URDF preparation)',
        origin='gri', license='Apache-2.0', fidelity=3,
        license_file=['LICENSE', 'NOTICE', 'review/hebi-robotics-r-series-actuator/sources/prepared/LICENSE'],
        opts=dict(motion=r'(?!)', explode=0, internals=False, parts={r'.*': 'actuator'}),
        ref_pages=['https://docs.hebi.us/hardware.html#r-series-actuators'],
        ref_images=[
            dict(url='https://docs.hebi.us/_images/resources/r-series/images/R8-R25.jpg',
                 page='https://docs.hebi.us/hardware.html#r-series-actuators',
                 note='Maker product photograph: R8-9 at lower left, larger R25-40 at upper right. '
                      'Only R8 geometry is selected, ratio unspecified. SHA256 '
                      '172637c50591f46df04bbc0b6c42b17716b450a98cba42343082c08b1add069e. '
                      'Local comparison reference only, not a public Apache-licensed asset.'),
            dict(url='https://docs.hebi.us/_images/resources/r-series/images/R8_ref-frames.PNG',
                 page='https://docs.hebi.us/hardware.html#r-series-ref-frame',
                 note='Maker R8 straight-connector coordinate schematic, not a photograph. SHA256 '
                      '455979f879c15b8cc48d161fc9f9cc9cbe2c2f792570a604132cb483fd5bd3e7. '
                      'Local comparison only.'),
            dict(url='https://docs.hebi.us/_images/resources/quickstart_r-series/two-r-actuators.jpg',
                 page='https://docs.hebi.us/hardware.html#r-series-actuators',
                 note='Maker wiring photograph, R8-9 and R8-16 with connector covers removed and cables. '
                      'Candidate shows the closed exterior, no internal electronics or cables. SHA256 '
                      'e1d5091ff9dc2b19951c5990a01f5b5f6bab3850e274d3d3102cb43889a07498. '
                      'Local comparison only.'),
        ],
        claims=[
            'Read-only existing listing5eb854fc-6e85-4db9-bd7d-e2570b236b43 is R-Series Actuator, HEBI Robotics; '
            'specs IP67 and100Mbps Ethernet, no size or ratio restriction. Explicit R8 straight-connector '
            'label selects one documented member of this family, not all R-Series or R25.',
            'Git-pinned build entry is GRI static r8.urdf, not a maker URDF. Adjacent preparation.json and '
            'review/hebi-robotics-r-series-actuator/prepare.py at2a433147fc51381a84e9de72e9f90715daa38f34 '
            'record/reproduce the complete supplier chain. Local SOURCE.md and sources/prepared/ are inspectable.',
            'Supplier HebiRobotics/hebi_description@1e2d56fd2531be7c68c17e41a0a3ffae6d95a145, meshes/R8.stl, '
            'SHA25664afb7a1f6c51b80a62dfd8614dd9df1279ed8fb9e6530bc8737a0204c47b8ea. '
            'Entire1795684-byte mesh retained:35912 triangles,29 connected shells, no degenerate faces. '
            'No arbitrary cuts, shell removal, shaft split or geometry synthesis.',
            'Packet-local delivery-preservation.json and verify_delivery.py provide a production-side '
            'bijective correspondence check for all35912 source/delivered triangles after documented '
            'units and display placement: zero missing/extra triangles; max corner error4.122e-9m. '
            'This is inspectable conversion evidence, not independent physical-completeness approval. '
            'Also inspect source-audit.json, SOURCE.md and sources/prepared/preparation.json.',
            'Source actuator.xacro maps R8_3/R8_9/R8_16 to the same R8.stl. Static exterior does not identify '
            'gear ratio. Scale0.001 is explicit in maker actuator.xacro lines185-205; black RGBA0.1,0.1,0.1,1 '
            'from hebi.xacro lines25-28. Native bounds[-117,-39,0] to[39,39,51]mm retained in source wrapper.',
            'Full maker Apache-2.0 terms and package.xml declaration cover the description/geometry repository, '
            'not merely driver code. No mesh override or NOTICE in its untruncated tree. GRI wrapper uses '
            'repository Apache-2.0 and NOTICE; both source and preparation notices bundled.',
            'Comparison-only maker R8-Dimensions B.03 sheet1 states156x78x51mm for straight connectors; source '
            'mesh extents match. Sheet2 is the139mm right-angle version, not shown. PDF SHA256 '
            '8fb0086d8b7b5bb06c1f2f64ea7c0039824fef76db2b099a1f7c390398531b27. '
            'Restricted PDF is local sources/R8-dimensions.pdf, not publicly committed or redistributed. '
            'Source URL and measurements are in SOURCE.md; do not transfer Apache grant to CAD/PDF/photos.',
            'Uniform source black replaces differing physical finishes and translucent cover appearance. '
            'Inspection views show simplified/omitted output and rear mounting-hole details and fasteners '
            'relative to maker references; labels and connector details are simplified. No manufacturing-fit or full '
            'surface-equivalence claim; visual inspection must compare both faces and connector end. '
            'Static whole exterior only: no output-shaft motion, internals, cables or exploded view.',
        ],
        limits=[
            dict(en='R8 straight-connector member of the R-Series family only; gear ratio unspecified. '
                    'Other sizes such as R25 and right-angle connector configurations are not shown.',
                 zh='仅展示R系列中的R8直出连接器型号外观，减速比未指定；不代表R25等其他尺寸或直角连接器配置。'),
            dict(en='Simplified static supplier exterior: output/rear mounting-hole details and fasteners are '
                    'simplified or omitted. Uniform source black does not reproduce the translucent cover, '
                    'finishes or labels; threads and connector details differ. No internal '
                    'electronics, cables, shaft motion or exploded view. Not manufacturing-fit geometry.',
                 zh='供应商简化静态外观模型：输出端和背面的安装孔细节及紧固件被简化或省略。统一黑色不还原'
                    '半透明罩、表面处理或标签；螺纹及连接器细节与实物不同。'
                    '不展示内部电子元件、线缆、轴运动或爆炸图，不保证制造配合精度。'),
        ],
    ),
    dict(
        gri='robstride-00', cat='actuator',
        src='git:https://github.com/global-robot-index/robot-models@'
            '4841d492771d551ad721ea1221779d37445d0dc1:'
            'review/robstride-00/sources/prepared/rs00.urdf',
        variant='RobStride 00 — supplier-simplified static exterior; hardware revision unmarked',
        author='RobStride (STEP geometry); Global Robot Index (intact RS00-L1 tessellation and URDF preparation)',
        origin='gri', license='MIT AND Apache-2.0', fidelity=3,
        license_file=['LICENSE', 'NOTICE', 'review/robstride-00/sources/prepared/LICENSE'],
        opts=dict(motion=r'(?!)', explode=0, internals=False, parts={r'.*': 'actuator'}),
        ref_pages=[
            'https://www.robstride.com/products/robStride00',
            'https://raw.githubusercontent.com/RobStride/Product_Information/'
            '9dcbce6df00bfe5a887fd6839ec1f64b2a230778/'
            'Product%20Literature/CAN2.0/RS00/RS00User%20Manual260713.pdf',
        ],
        ref_images=[
            dict(
                pdf='https://raw.githubusercontent.com/RobStride/Product_Information/'
                    '9dcbce6df00bfe5a887fd6839ec1f64b2a230778/'
                    'Product%20Literature/CAN2.0/RS00/RS00User%20Manual260713.pdf',
                pdf_page=0, pdf_full_page=True,
                page='https://www.robstride.com/products/robStride00',
                note='Full maker manual cover: ROBSTRIDE 00, 14N.M integrated motor module. '
                     'PDF SHA256 47d0ae5c909df2d989b0485c870d36900b9e17c72e608efeb3e13b6e98953832.',
            ),
            dict(
                pdf='https://raw.githubusercontent.com/RobStride/Product_Information/'
                    '9dcbce6df00bfe5a887fd6839ec1f64b2a230778/'
                    'Product%20Literature/CAN2.0/RS00/RS00User%20Manual260713.pdf',
                pdf_page=7, pdf_full_page=True,
                page='https://www.robstride.com/products/robStride00',
                note='Full unaltered maker drawing PDF page 8/printed 7: diameter57, body51+/-1mm plus '
                     '1mm output projection; front/rear mounting and output pattern. No crop/redraw.',
            ),
            dict(url='https://www.robstride.com/assets/RobStride00_parameters_img-7b0b5e04.png',
                 page='https://www.robstride.com/products/robStride00',
                 note='Maker standalone RS00 product photographs, not A3 arm; SHA256 '
                      '7b0b5e04fc140cf3ec8979242f0ef5dc152d9f818b236c9b031107afdd8b5e52.'),
            dict(url='https://www.robstride.com/assets/robStride00_menu-a5ea6ab2.png',
                 page='https://www.robstride.com/products/robStride00',
                 note='Maker standalone RS00 output-face photo; SHA256 '
                      'a5ea6ab2a729429b7ad67b2295f5ab5c9797d3e4d4d03626ece218ddfe5250ab.'),
        ],
        claims=[
            'Existing robstride-00 listing is generic RobStride00, 14Nm QDD, not a specific hardware/protocol revision. '
            'Maker pinned A3 README names RS00 at L1-L3. Unique intact source-defined RS00-L1 used, not arbitrary cuts.',
            'Local independently supplied source-inspection evidence is available inside this review packet: '
            'source-proof/REPORT.md, source-proof/verify_source.py, source-proof/verification.json, '
            'source-proof/assembly.json and source-proof/README.pinned.md. source-proof/INTEGRATION.md records '
            'artifact hashes, provenance, access and limitations. These are inspectable evidence, not approval.',
            'source-proof/source-views.png is an independently generated render of the pinned supplier STEP '
            'RS00-L1, NOT an official maker photograph or a render of the prepared STL/GLB. It is a local image '
            'readable with the reviewer read tool. The unmodified verifier report/script describe how it was made.',
            'source-proof/verification.json reports source SHA2561a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972, '
            'unique RS00-L1 with297 faces/six shells and exact179278 float32 triangle-multiset correspondence '
            'to the prepared STL, including32 zero-area triangles, zero missing/extra. Comparison ignores winding/order '
            'but retains duplicate multiplicity. Verifier did not read production Python; this does not assess '
            'normals/winding, delivered GLB, retail revision, maker drawing or manufacturing fit.',
            'Top-level Git-pinned source is GRI-prepared rs00.urdf, not a supplier URDF. Adjacent preparation.json '
            'records complete supplier STEP chain, selector, converter and output hashes. ops/prepare_rs00.py at '
            '4841d492771d551ad721ea1221779d37445d0dc1 reproduces the prepared closure.',
            'Supplier RobStride/EDULITE_A3@088b166cf08ec110c1d6c3af42f0a73468b847cb:hardware/step/Edulite_A3.step, '
            'SHA256 1a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972. '
            'RS00-L1 fingerprint 15f7b2d521ff8a7f513b7ac51484eb5dab6a35b2f4cf68bf3ff0180237360ba6; '
            'one valid solid, six shells, all297 faces preserved. Arm URDF missing meshes do not affect closure.',
            'RobStride geometry is root MIT Copyright(c)2026 RobStride; GRI code/URDF Apache-2.0 with complete notices. '
            'Product_Information CAD/manual and maker photos are comparison-only, not licensed geometry inputs.',
            'Isolated OCP8.0.1.1.0, serial deflection0.02mm/0.1rad; source metres -> OCP millimetres -> metre STL once. '
            'Original placement and face transforms preserved, URDF identity. 179278 triangles including32 zero-area '
            'triangles retained. STL SHA256 7b5d1fdbc2bbb8e2709d4017f5ed139df9ee912f67817c5a1e69c69fb14bdd38.',
            'Prepared envelope57x57x52mm; detailed maker CAD57x57x52.1mm. Rigid comparison aligns front/output planes; '
            'rear cover differs0.1mm. Both body lengths fit maker51+/-1mm plus1mm output drawing; cause of difference '
            'not proven. Matching output/locating/mounting patterns establish product correspondence, not exact revision.',
            'Source-to-reference sampled surfaces91.22% within0.25mm, reverse63.16%; not full surface equivalence. '
            'Source connector recesses omit sockets/contacts. Fasteners, threads, bore depths, seams and internals '
            'are simplified. No manufacturing-fit accuracy or electronic/protocol revision inferred.',
            'Standard GLB export can weld vertices, fix winding/normals and drop degenerate triangles during '
            'compression. Actual delivered counts and bounds are recorded separately in the candidate build report.',
        ],
        limits=[
            dict(en='Supplier-simplified static exterior; hardware/protocol revision unmarked. Shallow connector '
                    'recesses omit sockets/contacts; fasteners, threads, hole depths and internals are simplified. '
                    'Not manufacturing-fit geometry or exact surface equivalence.',
                 zh='供应商简化的静态外观，硬件及协议版本未标注。连接器仅保留浅凹槽，省略插座和触点；'
                    '紧固件、螺纹、孔深及内部结构均简化。不保证制造配合精度或曲面完全一致。'),
            dict(en='Uniform grey; no source colours, labels or textures. No shaft motion, exploded view or internals. '
                    'Preparation retains32 zero-area triangles; standard web compression may remove degenerates.',
                 zh='统一灰色，无原始颜色、标签或纹理。无输出轴运动、爆炸图或内部展示。'
                    '预处理保留32个零面积三角形；标准网页压缩可能移除退化三角形。'),
        ],
    ),
    dict(
        gri='robstride-edulite-05', cat='actuator',
        src='git:https://github.com/global-robot-index/robot-models@'
            'fe3abd67dae27850a0cef7e8a52e09bbea55ef3c:'
            'review/robstride-edulite-05/sources/prepared/el05.urdf',
        variant='EduLite 05 — supplier-simplified static exterior; hardware revision unmarked',
        author='RobStride (STEP geometry); Global Robot Index (intact EL05_L5 tessellation and URDF preparation)',
        origin='gri', license='MIT AND Apache-2.0', fidelity=3,
        license_file=['LICENSE', 'NOTICE', 'review/robstride-edulite-05/sources/prepared/LICENSE'],
        opts=dict(motion=r'(?!)', explode=0, internals=False, parts={r'.*': 'actuator'}),
        ref_pages=[
            'https://raw.githubusercontent.com/RobStride/Product_Information/'
            '9dcbce6df00bfe5a887fd6839ec1f64b2a230778/'
            'Product%20Literature/CAN2.0/EL05/EL05User%20Manual260713.pdf',
        ],
        ref_images=[
            dict(
                pdf='https://raw.githubusercontent.com/RobStride/Product_Information/'
                    '9dcbce6df00bfe5a887fd6839ec1f64b2a230778/'
                    'Product%20Literature/CAN2.0/EL05/EL05User%20Manual260713.pdf',
                pdf_page=0, pdf_full_page=True,
                page='https://raw.githubusercontent.com/RobStride/Product_Information/'
                     '9dcbce6df00bfe5a887fd6839ec1f64b2a230778/'
                     'Product%20Literature/CAN2.0/EL05/EL05User%20Manual260713.pdf#page=1',
                note='Complete maker manual cover, PDF page 1: EDULITE 05 label and standalone actuator '
                     'product illustration, including a smaller rear view. Not the A3 arm. No cropping. '
                     'Source PDF SHA256 0497aae0b068d9b13444e1c12464a7613ee3db103adfbc95ca1710e310cbae26.',
            ),
            dict(
                pdf='https://raw.githubusercontent.com/RobStride/Product_Information/'
                    '9dcbce6df00bfe5a887fd6839ec1f64b2a230778/'
                    'Product%20Literature/CAN2.0/EL05/EL05User%20Manual260713.pdf',
                pdf_page=8, pdf_full_page=True,
                page='https://raw.githubusercontent.com/RobStride/Product_Information/'
                     '9dcbce6df00bfe5a887fd6839ec1f64b2a230778/'
                     'Product%20Literature/CAN2.0/EL05/EL05User%20Manual260713.pdf#page=9',
                note='Complete maker EL05 manual PDF page 9 (printed page 8), section 1.1: standalone '
                     'actuator front/side/rear outline and mounting dimensions; diameter 46 mm, housing '
                     '44 mm plus 3 mm extension. Read with labelled cover. No crop or redraw. '
                     'Source PDF SHA256 0497aae0b068d9b13444e1c12464a7613ee3db103adfbc95ca1710e310cbae26.',
            ),
        ],
        claims=[
            'Existing queue listing robstride-edulite-05 is EduLite 05 by Robstride, an actuator. '
            'No complete A3 arm listing exists. The 106-mm el05_l6.stl arm segment is not used.',
            'Top-level source is GRI preparation, not a supplier-authored URDF. The actual nonempty Git-pinned '
            'el05.urdf references exactly one adjacent el05.stl; preparation.json at the same pin records the '
            'complete supplier STEP chain and converter file/hash. ops/prepare_el05.py at that pin reproduces it.',
            'Supplier geometry: https://github.com/RobStride/EDULITE_A3 at '
            '088b166cf08ec110c1d6c3af42f0a73468b847cb, hardware/step/Edulite_A3.step, SHA256 '
            '1a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972. '
            'Unique supplier XCAF free shape EL05_L5, fingerprint '
            '09e3d11f0c6f58170a7d4509fcb4b3f10c04ab84e554d43e49512fe05ade306c; '
            'one valid solid, six shells, all 647 faces retained, no arbitrary cutting or preparation repair.',
            'Source root MIT includes Copyright (c) 2026 RobStride; full notice retained. GRI preparation code '
            'and URDF are Apache-2.0. Product_Information CAD is comparison evidence only, not a geometry input.',
            'Preparation uses isolated cadquery-ocp 8.0.1.1.0, absolute deflection 0.02 mm, angle 0.1 rad, '
            'serial meshing. STEP metres -> OCCT millimetres -> metre STL once. Original assembly coordinates '
            'and face transforms remain intact; URDF origin/scale identity. Standard GLB build normalises display pose.',
            'Prepared STL SHA256 c2d2a37c013ef1a31e9230d15a4e521da75dba21dd31c12101988a0f9a1e3839, '
            '205508 triangles including four zero-area triangles; no silent preparation repair. Standard exporter '
            'welds/fixes winding and normals; gltfpack can drop degenerates at ratio 1. See production build report.',
            'Maker Product_Information at 9dcbce6df00bfe5a887fd6839ec1f64b2a230778, '
            'Product Literature/CAN2.0/EL05/EL05User Manual260713.pdf page 9: diameter 46 mm, housing 44 mm '
            'plus 3 mm extension. Full manual and original drawing page retained in local review sources. '
            'Prepared mesh envelope 46 x 45.994498 x 47.000006 mm, matching CAD envelope within 0.025 mm.',
            'Supplier shape is simplified: 647 faces / one solid versus reference 1036 faces / 18 solids. '
            '93.2056% source-vertex alignment (reverse 59.843%) supports correspondence but is not exact surface '
            'equivalence, complete internals or a marked hardware revision. Independent parent review remains required.',
        ],
        limits=[
            dict(en='Supplier-simplified static actuator exterior; hardware revision unmarked. '
                    'Detailed fasteners and internal parts may differ. No shaft motion, exploded view or internals.',
                 zh='供应商简化的静态执行器外观，硬件版本未标注。紧固件和内部细节可能不同；无输出轴运动、爆炸图或内部展示。'),
            dict(en='Uniform grey; no source colours, labels or textures. Vertex alignment is not exact surface equivalence. '
                    'Preparation retains four zero-area triangles; web export has four fewer triangles after standard processing.',
                 zh='统一灰色，无原始颜色、标签或纹理。顶点对齐不代表曲面完全一致。预处理保留四个零面积三角形，标准网页导出处理后减少四个三角形。'),
        ],
    ),
    # Unmerged community contributions, not maker publication approval. Original source bytes
    # remain unchanged. PR47's missing /pl80/ path segment is resolved with existing mesh_paths.
    *[dict(
        gri=f'yaskawa-motoman-{m}', cat='industrial-arm',
        src=f'git:https://github.com/Yaskawa-Global/motoman_ros2_support_packages@{pin}:'
            f'motoman_{m}_support/urdf/{m}.xacro',
        variant=f'{m.upper()} {code} — static exterior; articulation disabled',
        author='Jimmy McElwain (model-package contribution); Yaskawa-Global repository contributors',
        origin='community', fidelity=3,
        declared_license=dict(spdx='Apache-2.0', where=[
            f'https://github.com/Yaskawa-Global/motoman_ros2_support_packages/blob/{pin}/'
            f'motoman_{m}_support/package.xml declares <license>Apache 2.0</license>; its '
            'description explicitly includes configuration data, 3D models and launch files. '
            'Original author: Jimmy McElwain. Maintainers recorded in the original package.xml '
            'are Eric Marcil and G.A. vd. Hoorn; the latter requested removal in PR review, '
            'so this retained historical notice is not a claim of endorsement or contribution.',
            f'https://github.com/Yaskawa-Global/motoman_ros2_support_packages/blob/{pin}/README.md '
            'links the Apache-2.0 and BSD-3-Clause badges; this exact package selects Apache 2.0.',
            'Original COLLADA contributor metadata: author "Blender User"; authoring tool '
            '"Blender 4.5.4 LTS commit date:2025-10-27, commit time:12:46, hash:b3efe983cc58". '
            'This exporter label is retained as metadata, not identified CAD authorship.',
            'Changes by GRI: source geometry converted to GLB, grounded and grouped as one static '
            'exterior; articulation/explode/internals disabled. '
            + ('Only URI resolution changed: meshes/{visual,collision}/ maps to the existing '
               'meshes/pl80/{visual,collision}/ files, as confirmed in PR47 review.'
               if m == 'pl80' else 'No source mesh or transform replacement.'),
        ]),
        opts=dict(mesh_colours=True, motion=r'(?!)', explode=0, internals=False,
                  parts={r'.*': 'body'},
                  **({'mesh_paths': {
                      f'package://motoman_pl80_support/meshes/{kind}/{link}.{ext}':
                      f'motoman_pl80_support/meshes/pl80/{kind}/{link}.{ext}'
                      for kind, ext in (('visual', 'dae'), ('collision', 'stl'))
                      for link in ('base_link', 'link_1', 'link_2', 'link_3', 'link_4', 'link_5')
                  }} if m == 'pl80' else {})),
        ref_pages=[page, f'https://github.com/Yaskawa-Global/motoman_ros2_support_packages/pull/{pr}'],
        ref_images=[dict(pdf=pdf, pdf_page=1, page=page,
                         note=f'Maker {m.upper()} brochure; page 2 identifies exact {code}.')],
        claims=[
            f'Exact live published slug yaskawa-motoman-{m} checked read-only on 2026-12-04. '
            f'Maker brochure identifies {code}; matches listing {payload} kg payload, '
            f'{reach} mm reach and {axes} controlled axes. Original DB response, brochure, '
            'page images, source SHA-256s and PR history are retained in '
            f'review/yaskawa-motoman-{m}/sources/.',
            'The package author deliberately declares Apache 2.0 for a package explicitly '
            'containing 3D models; no conflicting asset licence or copyright header found. '
            'Canonical Apache-2.0 terms and original attribution are retained through '
            'declared_license; no copyright holder/year invented. Unmerged community origin.',
            ('PR47 documents U-axis limits from ALL.PRM/MotoSim differing from the guide, '
             'and automatic B-axis orientation coupling not represented faithfully by ordinary '
             'joint limits. No articulation claim: static source-zero exterior only. '
             'Live repeatability 0.07 mm conflicts with brochure 0.03 mm; listing IP67 is '
             'wrist-only in brochure (body IP54). Neither DB field changed.'
             if m == 'pl80' else
             'Draft PR46 omits collision meshes; all four visual meshes resolve. Shaft has '
              'two joints but one physical mesh intentionally. The PR reviewer explicitly inspected SG400 '
              'and questioned its base-frame offset; that comment does not establish an SG650 defect. '
              'Neither placement is independently validated here; no frame correction guessed. Static source-zero exterior '
             'avoids claiming verified motion; preserve the source prismatic/rotational chain.'),
        ],
        limits=(
            dict(en='Static exterior only: joint animation, exploded view and internals are disabled. '
                    f'The physical robot has {axes} controlled axes. Derived from an unmerged '
                    'community contribution; not manufacturer approval.',
                 zh=f'仅展示静态外观：禁用关节动画、爆炸视图和内部结构。真实机器人有{axes}个控制轴。'
                    '模型源自尚未合并的社区贡献，不代表制造商批准。'),
            dict(en=('Source motion limits and automatic flange-orientation coupling remain unresolved; '
                     'this is not a verified kinematic simulation.'
                     if m == 'pl80' else
                      'Draft source has visual geometry only, without collision meshes. '
                      'A reviewer questioned the SG400 base-frame offset; SG650 placement has not been independently '
                      'verified here. This is not a verified kinematic simulation.'),
                 zh='源文件的运动或坐标系仍有待核实；本模型不作为经过验证的运动学仿真。'),
        ),
    ) for m, pin, code, pr, payload, reach, axes, page, pdf in (
        ('pl80', 'd0c9667fec4f03ff2c8b64312366e051f2a4ebbf', 'YR-1-05VX80-A00', 47, 80, 2061, 5,
         'https://www.motoman.com/en-us/products/robots/industrial-robots/packaging-palletizing/pl-series/pl80',
         'https://yaskawa.co.il/wp-content/uploads/2020/08/Flyer_Robot_PL80_E_10.2021.pdf'),
        ('sg400', '3d8bb4d5f57bf966b516e4253ff9d68ff1e18019', 'YR-1-04SX400-A00', 46, 3, 400, 4,
         'https://www.motoman.com/en-us/products/robots/industrial/assembly/sg-series/sg400',
         'https://www.yaskawa.de/Global%20Assets/Downloads/Brochures_Catalogues/Robotics/MOTOMAN_Robots/SG400/Flyer_Robot_Scara_SG400_E_05.2022.pdf'),
        ('sg650', '3d8bb4d5f57bf966b516e4253ff9d68ff1e18019', 'YR-1-04SX650-A00', 46, 6, 650, 4,
         'https://www.motoman.com/en-us/products/robots/industrial/assembly/sg-series/sg650',
         'https://www.yaskawa.eu.com/Global%20Assets/Downloads/Brochures_Catalogues/Robotics/MOTOMAN_Robots/SG650/Flyer_Robot_Scara_SG650_E_05.2022.pdf'),
    )],
    dict(
        gri='petoi-bittle-x-v2-robot-dog', cat='quadruped',
        src='git:https://github.com/PetoiCamp/ros_opencat@'
            '85962928970ee47f38d53cad56f8e304863a87f5:'
            'petoi_ROS_model_docs/bittle_ros/bittle_description/urdf/bittle.xacro',
        variant='Bittle shared-body exterior — standard head, no arm; source folded pose',
        author='Aman Jiwani (ROS simulation contribution); PetoiCamp maintainers; '
               'cc (repository MIT notice); Toshinori Kitamura (exporter notice)',
        origin='community', fidelity=3, license='MIT',
        license_file=['LICENSE', 'petoi_ROS_model_docs/bittle_ros/bittle_description/LICENSE'],
        opts=dict(
            packages={'bittle_description': 'git:https://github.com/PetoiCamp/ros_opencat@'
                      '85962928970ee47f38d53cad56f8e304863a87f5:'
                      'petoi_ROS_model_docs/bittle_ros/bittle_description'},
            motion=r'(?!)', explode=0, internals=False, parts={r'.*': 'body'},
        ),
        ref_pages=[
            'https://www.petoi.com/products/petoi-robot-dog-bittle-x-voice-controlled',
            'https://www.petoi.com/pages/3d-printed-robot-dog-robot-cat',
            'https://www.petoi.com/products/quadruped-robot-dog-bittle-plastic-servo-set',
            'https://www.petoi.com/pages/bittle-x-robot-dog-with-arm-specifications',
            'https://guide.petoi.com/product/bittle-x-v2/quick-start-guide/assembling',
            'https://www.petoi.com/pages/quadruped-physical-ai',
            'https://github.com/PetoiCamp/ros_opencat/pull/8',
            'https://github.com/PetoiCamp/NonCodeFiles/blob/'
            '1e9c260e547c1973a64b0dfab10032c93ff1393c/stl/README.md',
        ],
        ref_images=[dict(
            url='https://www.petoi.com/cdn/shop/files/BittleBlackYellowcleanbg_1445x.jpg?v=1782525667',
            page='https://www.petoi.com/products/petoi-robot-dog-bittle-x-voice-controlled',
            note='Exact current V2 product-page standard-head photograph, without arm; evidence only.',
        )],
        claims=[
            'Conversion candidate only; independent evidence and visual review required. Live listing '
            '9dafb81c-14e2-448c-b0a8-796a459da833 is Petoi Bittle X V2 Robot Dog, quadruped. '
            'Read-only DB check on 2026-12-04: price USD 238.99, runtime 1 h, coding robot, '
            'Scratch-like blocks/C++/Python; no current dimensions, servo specs or listing image. '
            'Original DB response is in review/petoi-bittle-x-v2-robot-dog/sources/live-listing.json.',
            'Maker V2 FAQ says: "Bittle and Bittle X share the same body, so the Bittle files fit." '
            'Maker lite-servo FAQ explicitly includes Bittle X V2 among compatible robots. '
            'Current specs list nine powered joints, P1L lite or P1S alloy servos with plastic walls, '
            'BiBoard, and 190 x 153 x 107 mm standing dimensions. The source has nine moving joints; '
            'feedback electronics and gear material cannot be inferred from these exterior meshes.',
            'Pinned upstream assembly screenshot and current maker photograph agree in paired ears, '
            'eye openings, jaw/neck, covered back, curved tail, side frame, spring leg assemblies '
            'and exposed servo-box arrangement. No identified BiBoard mesh. The source is in a '
            'folded pose; source-zero transformed bounds are 204.351 x 110.061 x 88.242 mm, '
            'not standing dimensions. No scaling to force a match. Source URDF uses uniform silver; '
            'the colored Gazebo screenshot is not proof of URDF material colors.',
            '87 unique STL payloads retrieved and binary triangle-count lengths validated; all '
            'three Xacro includes retrieved. No STL texture dependencies. Physical meshes retained. '
            'Static display disables animation and explode without implying zero physical DoF.',
            'Aman Jiwani contributed simulation files in commits '
            'fc70e1b8a9884d6ee29f7cfddf7f0852b7112c9b and '
            '32d4b1f9cd2cb392ed9804f3a3e40c96237a37e0; PR8 merged by TomCC7. '
            'Petoi founder Rongzhong Li merged follow-up PR9 and retained/renamed the tree at '
            '3ad09b368ad7291c2b15319b8d95f4ceb28813eb. Do not claim independently reconstructed '
            'CAD or original CAD authorship from commit authorship alone.',
            'MIT assessment uses maker-hosted root MIT (cc 2022), package MIT (Toshinori Kitamura '
            '2018), deliberate model-package history and maker links to ROS models/meshes. Both '
            'full notices must survive. Package MIT matches the fusion2urdf exporter notice; '
            'package.xml TODO is an unfilled declaration, not an affirmative geometry grant. '
            'All STL headers identify STLB ATF 12.9.0.99 COLOR, with no authorship/restriction field.',
            'Contrary-looking evidence is retained: maker 3D-print page says "free to download for '
            'non-commercial use", linking NonCodeFiles. At NonCodeFiles pin '
            '1e9c260e547c1973a64b0dfab10032c93ff1393c, stl/README.md restricts Petoi models '
            '"in this folder" to noncommercial use, while explicitly directing complete simulation '
            'users to ros_opencat. None of the 87 ROS STL Git-blob hashes matches any blob in that '
            'complete NonCodeFiles tree. This excludes byte-identical copies at those pins only, '
            'not possible common CAD ancestry. No NC asset is imported or replaced. Distinct '
            'distributions and affirmative ROS MIT evidence support independent review, not an '
            'automatic conclusion that different bytes erase upstream restrictions. Full evidence '
            'and limitations are saved in the source packet.',
        ],
        limits=[dict(
            en='Shared Bittle body in the supplied folded pose, standard head and no arm. '
               'Uniform source-gray materials differ from retail colors. Exterior reference only: '
               'servo feedback, gear material, wiring and BiBoard internals are not verified. '
               'Joint animation and exploded view are disabled; the real robot has nine powered joints.',
            zh='采用Bittle共用机身的源文件折叠姿态，配标准头部、不含机械臂。'
               '源文件为统一灰色，与零售配色不同。仅供外观参考，'
               '未验证舵机反馈、齿轮材料、布线和BiBoard内部结构。'
               '禁用关节动画和爆炸图；实体机器人具有九个驱动关节。',
        )],
    ),
    dict(
        gri='agile-robots-diana-7', cat='cobot',
        src='git:https://github.com/AgileRobots-APAC/diana_description@'
            'b7c51d45ffa77602676b8536c0a0e7cbd0ffb3e6:robots/diana7/diana7.urdf.xacro',
        variant='Diana 7 — bare seven-axis arm, no tool or control box',
        author='Agile Robots SE; Franka Robotics GmbH (description framework)',
        origin='maker', fidelity=3, license='Apache-2.0',
        license_file=['LICENSE', 'NOTICE'],
        opts=dict(
            xacro_args=dict(hand='false', gazebo='false', with_sc='false'),
            parts={r'^diana7_link0$': 'base', r'^diana7_link[1-4]$': 'arm',
                   r'^diana7_link[56]$': 'wrist', r'^diana7_link7$': 'flange'},
        ),
        ref_pages=[
            'https://www.agile-robots.cn/product/3',
            'https://agile-robots.com/en/products/diana-7',
            'https://agile-robots.com/media/files/products/diana-7/'
            'Agile-Robots_Diana_7_Tech-Data-Sheet.pdf#page=2',
            'https://github.com/AgileRobots-APAC/diana_description/tree/'
            'b7c51d45ffa77602676b8536c0a0e7cbd0ffb3e6/robots/diana7',
        ],
        ref_images=[dict(
            url='https://resource.agile-robots.cn/slgw/images/'
                '%E9%A6%96%E9%A1%B5-%E4%BA%A7%E5%93%81%E6%A5%BC%E5%B1%82-Diana%207'
                '%EF%BC%88%E9%85%8D%E5%9B%BE%EF%BC%89%E4%B8%A4%E5%80%8D300.jpg',
            page='https://www.agile-robots.cn/product/3',
            note='Exact Diana 7 maker photograph retained as the live listing image source; not G2.',
        )],
        claims=[
            'Conversion candidate only, not independently reviewed or approved for publication. '
            'Live DB robot c89128c1-0cfb-4324-adbd-3fabdc196fc0 is published Diana 7 by Agile Robots; '
            'source 329 is https://www.agile-robots.cn/product/3. Current specs: 7 axes, '
            '7 kg payload, 923 mm reach, 28 kg body mass and 0.05 mm repeatability.',
            'Exact source selector is diana7, not diana7g2 or Diana 7 Med. '
            'Maker NOTICE explicitly names the three distinct supported Diana models.',
            'Unaltered maker drawing and extracted full-page evidence are retained under '
            'review/agile-robots-diana-7/sources. Technical data sheet SHA256 '
            '00910d99117ed4c03c16fc8b424caf6dce09bdc4fd80009f5999030347277ecd. '
            'The sheet states 26 kg, differing from the live listing 28 kg; '
            'source velocity limits also differ from the sheet. Do not overwrite source limits '
            'or treat the simulation as verified dynamics.',
            'At source zero pose the unscaled visual bounds are 267.711 x 208.008 x 1316.500 mm. '
            'Major vertical kinematic spans 285.6, 458.6 and 455.4 mm correspond closely to '
            'the maker drawing labels 285, 458 and 455 mm. All seven position limits match '
            'the drawing. The drawing 1208/1448 mm labels describe the workspace envelope, '
            'not this zero-pose exterior height. Its wrist is posed differently. '
            'Zero-pose shoulder-to-flange distance is about 1034.6 mm versus the nominal '
            '923 mm workspace radius; reach-definition/kinematic agreement remains unresolved. '
            'Do not scale the mesh to force agreement or infer exact reach validation.',
            'Eight source visual meshes and eight collision meshes close locally; DAE files '
            'have no external image dependencies. Preserve full Apache-2.0 LICENSE and original '
            'Agile/Franka NOTICE. Optional Franka-derived head and end effectors are not selected.',
        ],
        limitations=[dict(
            en='Maker description of the bare Diana 7 arm. No tool, control box or reconstructed '
               'internals. Source joint speeds differ from the product sheet; simulated motion '
               'is not validated hardware performance.',
            zh='制造商发布的Diana 7裸臂模型，不含工具、控制箱或重建的内部结构。'
               '源文件关节速度与产品资料不同；模拟运动不代表已验证的硬件性能。',
        )],
    ),
    dict(
        gri='ghost-robotics-vision-60', cat='quadruped',
        src='git:https://github.com/SafeRoboticsLab/GhostSDK@'
            'b67ae68ca1b2b1eab65b6e34e59a1631f6260a24:ghost_description/urdf/vision60.urdf.xacro',
        variant='Vision 60 V4 base-platform description (decimated maker meshes; source zero pose)',
        author='Ghost Robotics (ghost_description), preserved by SafeRoboticsLab',
        origin='community', license='Apache-2.0',
        license_file='ghost_description/LICENSE', fidelity=3,
        opts=dict(
            xacro_args=dict(v4='true', decimated='true', box_viz='false', use_gazebo='false'),
            parts={r'^body$': 'body', r'^(hip|upper|lower)[0-3]$': 'leg'},
            omit_visual_markers=[
                dict(link=f'toe{i}', shape='sphere', radius=.001, count=1,
                     why='Source toe link uses a 1-mm visual sphere at its contact frame; '
                         'the physical foot is already included in the lower-leg STL, '
                         'and the separate collision sphere has radius 32.5 mm. '
                         'Omit only the contact-frame visualization, retaining link and joints.')
                for i in range(4)
            ],
        ),
        ref_images=[
            dict(url='https://raw.githubusercontent.com/SafeRoboticsLab/GhostSDK/'
                     'b67ae68ca1b2b1eab65b6e34e59a1631f6260a24/ghost_description/img/Vision60_V4.png',
                 page='https://github.com/SafeRoboticsLab/GhostSDK/blob/'
                      'b67ae68ca1b2b1eab65b6e34e59a1631f6260a24/ghost_description/README.md',
                 note='Preserved maker-package V4 simulation reference, not an independent retail photograph.'),
        ],
        ref_pages=[
            'https://www.ghostrobotics.io/vision-60',
            'https://github.com/chvmp/robots/issues/3',
            'https://github.com/SafeRoboticsLab/GhostSDK/blob/'
            'b67ae68ca1b2b1eab65b6e34e59a1631f6260a24/ghost_description/package.xml',
        ],
        claims=[
            'Community preservation, not a current manufacturer-hosted repository. README says it includes '
            'official GhostSDK_0.18.7.zip assets and custom Spirit application files. ghost_description was '
            'imported by Nguyen Phuong Duy in a1ed5b11e62e5e1e5b829eceeffb42308490a680 on 2023-02-17 '
            'and is unchanged through the pin. Original archive checksum is not independently authenticated.',
            'ghost_description/package.xml explicitly describes URDF and STLs for Ghost quadruped platforms, '
            'declares Apache 2.0 and identifies adarsh@ghostrobotics.io as maintainer. Package LICENSE contains '
            'full Apache-2.0 terms and maker attribution. Historical maker announcement in chvmp/robots issue 3 '
            'independently identifies the official ghost_description GitLab source as Apache-2.0.',
            'Only vision60.urdf.xacro and its unrestricted V4/include chain are expanded. The separate generated '
            'vision60_v5.urdf and sibling SDK files carry proprietary restrictions and are NOT source inputs. '
            'No restricted V5 content is used to construct or modify this model.',
            'The maker-supported v4=true, decimated=true, box_viz=false path explicitly chooses all five included '
            'V4 decimated STLs, including V4_frame_transformed_decimated.stl. No missing-frame substitution. '
            'Selected mesh Git blobs and source byte hashes are recorded in the local evidence packet.',
            'The preserved maker V4 image and retail Vision 60 photo support rail-frame body, hip pods and '
            'four articulated legs/feet identity. Sensor-head details, antennas and top equipment differ; '
            'the unversioned live listing does not establish an exact V4 retail revision.',
            'Zero joint angles are retained from the source; this folded configuration is not an operational '
            'standing pose. Model inertia, effort, velocity and limits are source simulation parameters, '
            'not verification of retail payload, speed, endurance or IP rating.',
            'Source inertial masses sum to 39.6 kg, versus 51 kg tare on the current maker page. '
            'Current maker dimensions are 950 x 570 x 685 mm standing; the source zero-pose envelope is '
            '1205.650 x 546.800 x 265.248 mm and is not a standing-dimension comparison. '
            'These differences are disclosed, not resolved by rescaling or changing masses.',
        ],
        limits=(
            dict(en='Maker V4 base-platform geometry preserved in a community archive. Sensor-head details, '
                    'antennas and mounted equipment differ from retail photographs; exact delivered configuration '
                    'is not asserted. No claim that the unversioned listing is specifically a V4 revision.',
                 zh='采用社区归档保存的厂家V4基础平台几何。传感器头细节、天线及上装与零售照片有差异；'
                    '不代表确切交付配置，也不声称未标版本的产品页面特指V4。'),
            dict(en='Source zero-angle folded pose is retained, not a standing-height specification. Four 1-mm '
                    'contact-frame visual spheres are omitted; physical feet remain in the four lower-leg meshes. '
                    'Feet are not separate removable parts. Internal hardware and sensor performance are not modeled.',
                 zh='保留源文件零关节角折叠姿态，不代表站立高度。移除四个1毫米接触坐标可视化球体；'
                    '实物足部保留在四个小腿网格中，不是独立可拆卸零件。不模拟内部硬件或传感器性能。'),
            dict(en='Source inertial masses total 39.6 kg, versus the current maker specification of 51 kg tare. '
                    'Masses and joint parameters are simulation data, not guarantees of 10-kg payload, '
                    '2.5-m/s speed, endurance or IP67 protection. Colors are source visualization materials.',
                 zh='源惯性质量合计39.6公斤，当前厂家标称整机空重51公斤。质量与关节参数为仿真数据，'
                    '不保证10公斤负载、2.5米/秒速度、续航或IP67防护。颜色采用源可视化材质。'),
        ),
    ),
    dict(
        gri='kingkong-jumper', cat='quadruped',
        src='git:https://github.com/KingKongRobotics/jumper@'
            '198686eac0d188815d0943e9fee50de415edc80a:assets/jumper/urdf/jumper/urdf/jumper.urdf',
        variant='Jumper engineering-prototype/reference exterior shown in current maker pre-order imagery',
        author='KingKong Robotics', origin='maker',
        license='Apache-2.0', license_file=['LICENSE', 'NOTICE'], fidelity=3,
        opts=dict(
            cfg={
                'LF_J0_joint': -0.5507, 'LF_J1_joint': -1.0658,
                'LF_J2_joint': -0.4408, 'LF_J3_joint': -1.374, 'LF_J4_joint': 0.0,
                'RF_J0_joint': 0.5524, 'RF_J1_joint': -1.066,
                'RF_J2_joint': 0.4414, 'RF_J3_joint': 1.4173, 'RF_J4_joint': 0.0,
                'LM_J0_joint': 0.0012, 'LM_J1_joint': 0.5356, 'LM_J2_joint': -1.8271,
                'RM_J0_joint': -0.0012, 'RM_J1_joint': -0.5376, 'RM_J2_joint': 1.8313,
                'LR_J0_joint': 0.6313, 'LR_J1_joint': 0.5534, 'LR_J2_joint': -1.8648,
                'RR_J0_joint': -0.6326, 'RR_J1_joint': -0.5548, 'RR_J2_joint': 1.8678,
            },
            parts={
                r'^(LF|RF)_(shoulder|upper_arm|forearm)_link$': 'arm',
                r'^(LF|RF)_': 'gripper',
                r'^(LM|RM|LR|RR)_foot_tip_link$': 'foot',
                r'^(LM|RM|LR|RR)_': 'leg',
                r'^(base|upper_shell|display_module|tof_sensor|camera)_link$': 'body',
            },
        ),
        ref_pages=[
            'https://kingkong.tech/en/jumper',
            'https://shop.kingkong.tech/products/jumper/buy',
            'https://github.com/KingKongRobotics/jumper/blob/'
            '198686eac0d188815d0943e9fee50de415edc80a/docs/HARDWARE.md',
            'https://github.com/KingKongRobotics/jumper/blob/'
            '198686eac0d188815d0943e9fee50de415edc80a/README.md',
            'https://github.com/KingKongRobotics/jumper/blob/'
            '198686eac0d188815d0943e9fee50de415edc80a/NOTICE',
        ],
        ref_images=[
            dict(url='https://kingkong.tech/assets/products/robot/0929/specs.webp',
                 page='https://kingkong.tech/en/jumper',
                 note='Maker physical Jumper: red shell, dark display/lower body, four walking legs and two front claws.'),
            dict(url='https://cdn.shopify.com/s/files/1/0770/6935/3056/files/'
                     'kk-dtc__18d7ef3c44bb__jumper-buy-hero.png?v=1796131333',
                 page='https://shop.kingkong.tech/products/jumper/buy',
                 note='Current pre-order imagery explicitly labelled engineering prototype; final appearance may vary.'),
        ],
        claims=[
            'Live published Jumper ecd6795a-c63b-4a4f-bdf3-07e73cff17ec has no image, 22 DoF and 1.8 kg. '
            'Its unversioned name and crab-robot description match the directly linked maker repository. '
            'Four walking legs plus two articulated front claw limbs are represented, not six walking legs.',
            'Official product page links KingKongRobotics/jumper; pinned README links back to the product. '
            'Red shell, dark body/display, four walking legs, two front claws and grey pads match current '
            'maker imagery. This establishes advertised reference configuration, not final production appearance.',
            'All 41 original visual STL payloads are present and binary-length validated; 41 links, '
            '40 joints (22 revolute and 18 fixed), no texture dependencies, unit mesh scales. '
            'Original URDF transforms retained; MJCF geometry is not used. HOME joint values are from '
            'tasks/jumper/common/constants.py at the source pin, without resizing.',
            'README explicitly licenses maintainer-owned materials Apache-2.0. All NOTICE exceptions '
            'are under rl/ or deploy/fsm/vendor/rknpu2/, outside assets/jumper; no nested asset licence '
            'overrides. Original tracked STL headers identify Jumper robot meshes. LICENSE and NOTICE '
            'are both retained; generated skins are not used.',
            'Original URDF at maker HOME measures X/Y/Z 368.536/415.265/178.371 mm versus advertised '
            '400/400/200 mm, whose measurement pose is unspecified. Differences are -7.87/+3.82/-10.81 '
            'percent, not exact dimensional validation. Upper shell measures 205.53/181.45/47.90 mm; '
            'no independent calibrated component drawing was found.',
            'HARDWARE.md gives 1.8 kg (engineering prototype: 2.8 kg). URDF_CONVENTIONS.md calls '
            '2.5429618067892991 kg the model baseline, not a retail specification. Inertial mass alone '
            'does not establish a different exterior; its physical accuracy is unverified.',
            'Retail page labels photographs engineering prototype and lists full-payment pre-order with '
            'dispatch March 27, 2027; live GRI stage is commercial. This discrepancy is reported for '
            'parent curation, not resolved by changing the database or claiming current delivery.',
        ],
        limits=(
            dict(en='Engineering-prototype/reference exterior shown in current maker pre-order imagery. '
                    'Final production appearance is unverified; shipped color, finish and structural details may vary.',
                 zh='展示厂家当前预售图片中的工程样机/参考外观。最终量产外观未经验证；'
                    '交付产品的颜色、表面处理和结构细节可能不同。'),
            dict(en='Source model mass is 2.543 kg versus advertised 1.8 kg and documented 2.8 kg engineering '
                    'prototype. Source inertial values are retained, not validated product weight. '
                    'The screen remains static, without invented display graphics.',
                 zh='源模型质量为2.543千克，宣传质量为1.8千克，文档工程样机为2.8千克。'
                    '保留源惯性参数，不作为已验证的产品重量。屏幕保持静态，不添加虚构显示图案。'),
            dict(en='Maker HOME pose measures approximately 369 × 415 × 178 mm; advertised dimensions are '
                    '400 × 400 × 200 mm with no specified pose. Geometry is not resized to match nominal dimensions.',
                 zh='厂家HOME姿态约为369×415×178毫米；宣传尺寸为400×400×200毫米，未注明姿态。'
                    '未为匹配标称尺寸而缩放几何。'),
        ),
    ),
    dict(
        gri='l1', cat='quadruped',
        src='git:https://github.com/zsibot/genisom_model@'
            'e6aa98e22d38ae3fdf4d448f79820295e78e83a5:zsl-1/urdf/ZSL-1.urdf',
        variant='GENISOM base L1 (point feet; illustrative standing pose)',
        author='GENISOM AI / ZsiBot (genisom_model)', origin='maker',
        license='BSD-3-Clause', license_file='LICENSE', fidelity=3,
        opts=dict(
            cfg={f'{leg}_{joint}_JOINT': value for leg in ('FL', 'FR', 'RL', 'RR')
                 for joint, value in (('HIP', 0.8), ('KNEE', -1.6))},
            parts={r'^BASE_LINK$': 'body', r'_FOOT_LINK$': 'foot',
                   r'_(ABAD|HIP|KNEE)_LINK$': 'leg'},
        ),
        ref_images=[
            dict(url='https://raw.githubusercontent.com/zsibot/genisom_docs/'
                     'b74dc07f946a4cf3f43a67311d8cd7c3c3eaab92/l1/assets/images/products/l1.jpeg',
                 page='https://github.com/zsibot/genisom_docs/blob/'
                      'b74dc07f946a4cf3f43a67311d8cd7c3c3eaab92/l1/md/01-product-specifications.md',
                 note='Maker labels this image L1 point-foot robot, separately from L1 EDU and L1-W.'),
            dict(url='https://raw.githubusercontent.com/zsibot/genisom_docs/'
                     'b74dc07f946a4cf3f43a67311d8cd7c3c3eaab92/l1/assets/images/dimensions/zsl-1-dimensions.png',
                 page='https://github.com/zsibot/genisom_docs/blob/'
                      'b74dc07f946a4cf3f43a67311d8cd7c3c3eaab92/l1/md/03-system-architecture.md',
                 note='Maker L1 body dimensions and mounting drawing, in millimetres.'),
        ],
        ref_pages=[
            'https://www.genisomai.com/product-robot/L1',
            'https://www.genisomai.com/opensource',
            'https://github.com/zsibot/genisom_docs/blob/'
            'b74dc07f946a4cf3f43a67311d8cd7c3c3eaab92/l1/md/03-system-architecture.md',
        ],
        claims=[
            'Live GRI l1 row bbdd071f-10fc-47bf-8827-c2e4418f6003 names base steel-coin L1 '
            '(钢镚 L1), source https://www.genisomai.com/product-robot/L1; 12 DoF, '
            '8 kg payload and IP54. It has no listing photo or height specification.',
            'Manufacturer genisomai.com/opensource links zsibot/genisom_model as official '
            'URDF and mesh resources. Its root BSD-3-Clause LICENSE covers this package.',
            'Manufacturer docs b74dc07f946a4cf3f43a67311d8cd7c3c3eaab92 explicitly label '
            'l1/assets/downloads/zsl-1-urdf.rar as the base L1 URDF model. Archive SHA-256 '
            '2694e81610852b114cf623c71d8c2b4d4fd3a8db5a237aa9b5ee6be1f84aaa5a. '
            'All 17 mesh files byte-match this licensed source; normalized link definitions, '
            'joint transforms and angular limits match. This proof does not cover EDU, Maker or L1-W.',
            'All 17 referenced STL payloads validated. No missing meshes, LFS pointers, textures '
            'or external includes. The 17 visual links comprise one body and four three-link legs '
            'with four fixed feet; 12 revolute joints.',
            'The licensed URDF retains effort/velocity 28 on its 12 moving joints, whereas the '
            'documentation archive has zero placeholders. These source values are not retail '
            'performance guarantees. Original angular limits are retained unchanged.',
            'Maker nominal standing dimensions are approximately 630 x 360 x 415 mm; EDU is '
            '525 mm high and not represented. Display pose uses hips 0.8 rad and knees -1.6 rad '
            'within source limits, for illustration only, with no geometry scaling.',
        ],
        limits=(
            dict(en='Base point-foot L1 only; excludes L1 Maker, EDU sensor/computer equipment and L1-W wheels. '
                    'Standing pose is illustrative, not a manufacturer-certified operating posture.',
                 zh='仅展示基础点足L1，不代表L1 Maker、EDU传感器/计算设备或L1-W轮足版本。站姿仅为示意，非厂家认证工作姿态。'),
            dict(en='Source joint effort and velocity values (28) replace zero placeholders in the maker documentation '
                    'archive; they are preserved from the licensed URDF and are not performance guarantees.',
                 zh='所用许可URDF的关节力矩/速度值为28，而厂家文档压缩包中为零占位值；保留源值，不作为性能保证。'),
        ),
    ),
    dict(
        gri='dexrobot-dexhand021-mass-production',
        cat='dexterous-hand',
        src='git:https://github.com/DexRobot/dexrobot_urdf@'
            'eb5ecde3c71d5e88964d4bc37685bdaafea8e949:urdf/dexhand021_left.urdf',
        variant='DexHand021 Mass Production (left; static exterior, articulation disabled)',
        author='DexRobot Co., Ltd. (dexrobot_urdf)',
        origin='maker',
        license='Apache-2.0',
        license_file='LICENSE',
        fidelity=3,
        opts=dict(
            motion=r'(?!)',
            explode=0.0,
            internals=False,
            parts={r'.*': 'hand'},
            yaw_deg=-90,
            omit_visual_markers=[
                dict(
                    link=f'l_f_link{i}_{kind}',
                    why='Maker README identifies nonphysical visualization/policy-target markers.',
                    count=1,
                    **shape,
                )
                for kind, shape in [
                    ('tip', dict(shape='sphere', radius=.002)),
                    ('pad', dict(shape='box', size=[.012, .001, .006])),
                ]
                for i in range(1, 6)
            ],
        ),
        ref_images=[
            dict(
                url='https://activestatic.brandsh.cn/dexrobot/image/categorysList/'
                    'DexHand021%20MP.png',
                page='https://www.dex-robot.com/en/productionDexhand',
                note='Official MP-labelled five-finger product image. Silver perimeter and '
                     'black dorsal panel match the source model. Do not use the live listing '
                     'image, whose image_meta.source_image incorrectly points to DexHand021 S.png.',
            ),
            dict(
                url='https://activestatic.brandsh.cn/dexrobot/image/productionDexhand/'
                    'productionDexhand_banner.jpg',
                page='https://www.dex-robot.com/en/productionDexhand',
                note='Official Mass Production product-page banner; contextual product reference.',
            ),
        ],
        ref_pages=[
            'https://www.dex-robot.com/en/productionDexhand',
            'https://github.com/DexRobot/dexrobot_urdf/blob/'
            'eb5ecde3c71d5e88964d4bc37685bdaafea8e949/README.md',
            'https://github.com/DexRobot/dexhand_sdk_cpp/blob/'
            '9c59f7b7b52be9447289704d333cd0ec9a618f88/README.md',
        ],
        claims=[
            'Live published GRI row 2b51cec7-26a0-40b9-8eff-cd85058b7bfc is '
            'dexrobot-dexhand021-mass-production. Its image_meta.source_image incorrectly '
            'points to DexHand021 S.png. That image is excluded as identity evidence; '
            'no listing image or database field has been changed.',
            'The official SDK at 9c59f7b7b52be9447289704d333cd0ec9a618f88 identifies '
            'DX021 as the five-finger DexHand-021M. Its '
            'urdf-models/urdf-021/urdf/dexhand021_left.urdf has Git blob '
            'f7c268f8322eb56c9131b2c3cd05d2946c7a2e1a, identical to the licensed '
            'dexrobot_urdf entry. All 57 referenced mesh Git blobs also match.',
            'All 57 referenced mesh assets were downloaded: 31,112,588 bytes, no missing '
            'resources or LFS pointers. The maker model repository supplies Apache-2.0 '
            'LICENSE and no nested license/NOTICE override was found. The SDK itself '
            'has no license file, and supplies identity evidence only, not imported assets.',
            'Official MP product specifications give 292.6 mm length, 1 kg weight and '
            '19 DoF. Unmodified source visual height is 292.90 mm and inertial mass '
            '1.013 kg. Source palm/dorsal styling matches the official MP product image, '
            'not the silver-center/black-perimeter Concept image.',
            'Read-only physical-visual bounds excluding exactly the ten marker bodies are '
            '95.687 x 191.486 x 292.615 mm in source XYZ. Height matches the maker 292.6 mm; '
            'the spread thumb explains the large lateral envelope. Dimension-checked '
            'omit_visual_markers declarations remove only the five 2-mm-radius spheres '
            'and five 12 x 1 x 6 mm boxes, preserving physical mesh geometry.',
            'The SDK describes 12 active DoF. The URDF has 20 revolute entries, including '
            'near-fixed middle-finger spread (-0.001..0.001 rad). The maker README '
            'explicitly says physical proximal/distal coupling is not encoded. '
            'The product 19 DoF and SDK 12 active DoF must not be replaced by a '
            'claim of 20 independent motors or zero hardware DoF.',
            'Only l_f_link1_tip through l_f_link5_tip (five sphere visuals) and '
            'l_f_link1_pad through l_f_link5_pad (five box visuals) are nonphysical '
            'markers. The maker README labels them visualization/policy targets. '
            'No physical mesh, scale or joint rest pose is to be changed.',
            'Requested static viewer settings are motion=(?!), one whole-hand part, '
            'explode=0 and internals=False. These settings suppress joints/explode/parts/'
            'internals modes without falsifying the hardware DoF.',
        ],
        limits=(
            dict(
                en='Static exterior only: articulation, exploded view and internals are disabled. '
                   'The maker lists 19 total DoF; its SDK describes 12 active DoF. The URDF '
                   'contains 20 revolute entries and omits physical coupling, so it is not '
                   'used to demonstrate independent joint motion. This is not a zero-DoF hand.',
                zh='仅展示静态外观，禁用关节运动、爆炸视图及内部结构。制造商标称19个总自由度，'
                   'SDK说明12个主动自由度。URDF含20个旋转关节条目且未建模实际联动，因此不演示独立关节运动。'
                   '这不代表实物为零自由度。',
            ),
            dict(
                en='Five fingertip spheres and five fingerpad boxes are nonphysical training/'
                   'visualization markers and must be omitted. Physical meshes and source units '
                   'are retained; marker-free height is approximately 292.615 mm versus the maker’s '
                   '292.6 mm nominal length. Tactile sensing and force performance are not simulated.',
                zh='五个指尖球体和五个指腹方块是非实物训练/可视化标记，须予移除。保留实物网格及源单位；'
                   '移除标记后的高度约292.615毫米，制造商标称长度292.6毫米。不模拟触觉传感或力性能。',
            ),
        ),
    ),
    # Current maker HX5 descriptions, matched to the SKU-specific 2025-11-20 drawings.
    # "rev2" is the upstream geometry revision, not a claimed retail generation name.
    *[dict(gri=f'robotis-hx5-d20-{suffix}', cat='dexterous-hand',
           src='git:https://github.com/ROBOTIS-GIT/robotis_hand@'
               '7730b76bbac51786b122023a7ab2afc17afc7d12:'
               f'robotis_hand_description/mujoco/hx5_d20_rev2/hx5_d20_{side}.xml',
           variant=f'HX5-D20-{suffix.upper()} ({side}, XM335, tactile fingertips; maker geometry hx5_d20_rev2)',
           author='ROBOTIS CO., LTD. (robotis_hand)', origin='maker', fidelity=3,
           license='Apache-2.0', license_file='LICENSE',
           opts=dict(yaw_deg=-90, parts={r'^hx5_d20_.*_base$': 'palm',
                                       r'^finger_[lr]_link[1-4]$': 'thumb',
                                       r'^finger_[lr]_link([5-9]|1[0-9]|20)$': 'fingers'}),
           ref_pages=[
               f'https://robotis.us/products/hx5-d20-{suffix}-{side}-hand',
               f'https://en.robotis.com/service/download.php?no={drawing}',
               pdf_url,
               'https://github.com/ROBOTIS-GIT/docs/blob/'
               'd9eac762787b10f3bfe00309be1704bb24a814f5/'
               'docusaurus/docs/systems/hx5_d20/specifications/hardware.mdx',
               'https://github.com/ROBOTIS-GIT/docs/blob/'
                'd9eac762787b10f3bfe00309be1704bb24a814f5/'
                'docusaurus/docs/systems/hx5_d20/resources/open_source.mdx'],
            ref_images=[dict(
                url='https://raw.githubusercontent.com/ROBOTIS-GIT/docs/'
                    'd9eac762787b10f3bfe00309be1704bb24a814f5/'
                    'docusaurus/static/img/systems/hx5_d20/specifications/hardware/hx5_d20_rev2.png',
                page='https://github.com/ROBOTIS-GIT/docs/blob/'
                     'd9eac762787b10f3bfe00309be1704bb24a814f5/'
                     'docusaurus/docs/systems/hx5_d20/specifications/hardware.mdx',
                note='WARNING: Pinned ROBOTIS rev2 hardware illustration, showing the RIGHT hand and optional wrist frame. '
                     'This establishes family appearance/materials, not left-hand identity. '
                     f'For exact {side}-hand SKU geometry inspect sources/HX5-D20-{suffix.upper()}-page1.png '
                     'and its original PDF; the drawing is not mirrored or redrawn.')],
            claims=[
                f'LOCAL PRIMARY EVIDENCE: sources/HX5-D20-{suffix.upper()}.pdf contains the original '
                f'maker drawing bytes fetched from {pdf_url}; sources/HX5-D20-{suffix.upper()}-page1.png '
                'is the complete page rendered with macOS PDFKit and the matching -page1.txt is full-page '
                'PDFKit text extraction. Read the PNG for spatial dimensions and title block. '
                'sources/provenance.json records original URLs, SHA256 hashes and derived-file provenance. '
                'The newly downloaded PDF bytes match the original audit copy exactly.',
                'LOCAL SKU/REV2 BRIDGE: sources/hardware.mdx and sources/open_source.mdx are unmodified '
                'ROBOTIS docs at d9eac762787b10f3bfe00309be1704bb24a814f5. '
                'Read sources/hx5_d20_lineup_R.png for the maker suffix legend, and open_source.mdx '
                'for the maker links to the rev2 MJCF directory and both separately named SKU drawings. '
                'sources/download-2242.html (MLT) or sources/download-2239.html (MRT) preserves the '
                'maker download response containing the Dropbox link. The SKU-to-source association '
                'is corroborated by that documentation, handedness and drawing geometry; the PDF itself '
                'does not print the repository selector rev2. No separate retail-generation name is invented.',
                f'Live GRI row robotis-hx5-d20-{suffix} is published, commercial, {side}, '
               '20 DoF, XM335 and tactile sensing (robot_specs source 6610). '
               f'The maker product page identifies SKU {sku}.',
               'Maker hardware documentation and its hx5_d20_lineup_R.png explicitly decode '
               'HX=hand, 5=five fingers, D20=20 DoF, M=XM335, R=right, L=left, T=tactile. '
               'The same hardware document shows hx5_d20_rev2.png and names XM335-T323-T. '
               'The maker open-source resource page explicitly links the rev2 MJCF directory '
               'alongside the separately named HX5-D20-MLT and HX5-D20-MRT drawings.',
               f'The SKU-specific drawing from maker download {drawing} is titled '
               f'HX5-D20-{suffix.upper()} and dated 2025/11/20. Its 243 mm height and '
               '65.4 mm depth match the source visual bounds (243.03 and about 65.43 mm). '
               'Source finger inter-joint spacings are 35.5 mm; index/ring/little PIP joint '
               'heights are 161.75/163.75/144.75 mm, matching the drawing; middle is '
               '169.53 versus the drawing 169.5 mm. Palm, thumb arrangement and handedness '
               'match the drawing in a CPU-rendered orthographic check.',
               'rev1 and rev2 have different thumb origins and kinematics, so rev2 is not assumed '
               'to be merely an export iteration. No maker statement establishing a separately '
               'marketed retail generation was found. This entry identifies the current maker '
               'rev2 geometry matched to the named commercial SKU drawing, not every historical unit.',
               'At the source pin, both individual MJCFs compile with 20 hinge joints, 20 position '
               'actuators and no equality/mimic constraints: five independently articulated '
               'four-joint fingers. All 11 referenced STL assets per side were downloaded and '
               'compiled, including two palm collision meshes; no missing assets or LFS pointers. '
               'Root LICENSE is Apache-2.0 and robotis_hand_description/package.xml also declares '
               'Apache 2.0; the repository tree contains no nested license/NOTICE override.'],
           limits=(
               dict(en='Uses the maker’s hx5_d20_rev2 geometry. The source also contains an older rev1 '
                       'with different thumb geometry; the files do not establish a separately named retail generation.',
                    zh='采用制造商的hx5_d20_rev2几何模型。源仓库另含拇指几何不同的rev1，文件未说明其对应独立命名的零售代际。'),
               dict(en='The source has 20 independent hinge joints and no mimic coupling. Joint limits are rounded '
                       'in radians (for example 0.6 rad rather than exactly 35 degrees). Tactile sensing, force '
                       'performance and control electronics are not simulated by this viewer.',
                    zh='源模型包含20个独立旋转关节，无联动约束。关节限位以弧度近似表示（如0.6弧度而非精确35度）。'
                       '本查看器不模拟触觉传感、力性能或控制电子设备。'),
               dict(en='Geometry is for visualization, not manufacturing: spread width is about 208.5 mm versus '
                       '209.5 mm in the maker drawing; height/depth are about 243.03/65.43 mm versus 243/65.4 mm. '
                       'Source inertial mass is about 0.920 kg, not the shop’s 0.970 kg or manual’s 1.000 kg. '
                       'The separately supplied wrist-frame set, cables and accessories are not included.',
                    zh='几何模型仅供可视化，不用于制造：展开宽度约208.5毫米，制造商图纸为209.5毫米；'
                       '高度/厚度约243.03/65.43毫米，图纸为243/65.4毫米。源惯性质量约0.920千克，'
                       '不同于商店标称0.970千克或手册1.000千克。不含单独供应的腕部支架、线缆及附件。')))
      for suffix, side, drawing, sku, pdf_url in (
          ('mlt', 'left', 2242, '905-0059-000',
           'https://dl.dropboxusercontent.com/scl/fi/9ca4lvttaeypbpnowx45v/'
           'HX5-D20-MLT.pdf?rlkey=1109pwzijgsnef1hrbj2ox32w&dl=1'),
          ('mrt', 'right', 2239, '905-0058-000',
           'https://dl.dropboxusercontent.com/scl/fi/acnphlm73408uh1xbchzk/'
           'HX5-D20-MRT.pdf?rlkey=1yobbj7zbxswjy2muk0u7dqq5&dl=1'))],
    dict(
        gri='seyond-robin-w', cat='lidar',
        src='git:https://github.com/global-robot-index/robot-models@'
            '23ffb71a4af44c4a7e44d3117f8c41bb9ad2ecdb:'
            'review/seyond-robin-w/sources/robin_w.urdf.xacro',
        variant='ROBIN W — static exterior with connector; hardware revision unmarked',
        author='Clearpath Robotics (sensor description); GRI (macro invocation only)',
        origin='lab', license='Apache-2.0 AND BSD-3-Clause', fidelity=3,
        license_file=['LICENSE', 'NOTICE'],
        opts=dict(
            packages={'clearpath_sensors_description':
                      'git:https://github.com/clearpathrobotics/clearpath_common@'
                      '93f398c056b501a80f5ba0c623b7a8af9d9c38be:clearpath_sensors_description'},
            motion=r'(?!)', explode=0, internals=False, parts={r'.*': 'sensor'},
        ),
        ref_pages=[
            'https://seyond.com/products/robin-w/',
            'https://seyond.com/wp-content/uploads/2025/03/'
            'Seyond_Robin-W1G-Datasheet_EN_Public_V2.1.2.pdf',
            'https://seyond.com/wp-content/uploads/2025/06/Robin-W_Non-Automotive_EN_250304.pdf',
            'https://github.com/clearpathrobotics/clearpath_common/pull/169',
        ],
        ref_images=[
            dict(url='https://seyond.com/wp-content/uploads/2026/08/robin-w-fallback.png',
                 page='https://seyond.com/products/robin-w/',
                 note='Full maker ROBIN W reference. The listing has no stored photo; '
                      'do not treat this as a comparison against a listing photograph.'),
        ],
        claims=[
            'Published listing 273c37aa-0971-41a3-8593-f2949b139622 is Seyond ROBIN W. '
            'Maker page confirms 120 x 70 degree FOV, 905 nm and 150 m maximum range. '
            'Robin E1X is a different 30-mm-high, 120 x 20 degree product.',
            'The Git-pinned Apache-2.0 GRI wrapper only invokes the separately pinned BSD-3-Clause '
            'upstream seyond_lidar macro at identity '
            'parent origin. Standard Xacro/URDF import applies the original visual transform; '
            'no independently reconstructed transform, rescaling or component repositioning.',
            'One original STL, 173872 triangles, SHA256 '
            '1f1036852f56231d8bb499a8b0c71342f7ef547d0da08adf17f5da8e2e6db266; '
            'visual and collision share it, with inline grey material and no textures.',
            'Source-transformed depth/width/height are 124.813/104.847/85.242 mm. '
            'Maker W1G datasheet V2.1.2 page 2 shows 124.8 +/-1.5 mm overall depth '
            'including connector, 104.8 +/-0.5 mm width and 85 +/-0.5 mm height. '
            '106.7 mm is connector-excluded body depth, not the full model envelope.',
            'Root BSD-3-Clause copyright 2023 clearpathrobotics existed at mesh introduction '
            'fea713e78b3444c52d5e88d28a274033b17d2276 (PR169). The mesh Git blob and '
            'complete licence remain unchanged at the selected pin. README points to LICENSE; '
            'CMake installs meshes and urdf together. No Robin W carveout found. '
            'Full copyright, conditions and disclaimer accompany the imported package.',
            'Static engineering exterior only, with unmarked hardware revision and approximate '
            'grey appearance. No optical internals, simulation mass/inertia or scan performance '
            'are inferred from this display model. Source evidence is retained under '
            'review/seyond-robin-w/sources/.',
        ],
        limits=[
            dict(en='Static exterior with connector; no animation, exploded view or internals. '
                    'Approximate uniform grey, absent textures and labels; hardware revision '
                    'unmarked. The 124.8 mm connector-inclusive depth differs from the '
                    '106.7 mm nominal body depth. Not a simulation or optical-system model.',
                 zh='含连接器的静态外观；无关节动画、爆炸图或内部结构。'
                    '采用近似统一灰色，无贴图和标签，硬件版本未标注。'
                    '含连接器深度约124.8毫米，区别于106.7毫米标称机身深度。'
                    '不是仿真或光学系统模型。'),
        ],
    ),
    dict(
        gri='hesai-xt32',
        cat='lidar',
        src='git:https://github.com/clearpathrobotics/clearpath_common@'
            'b3b2bfe9a8b17a28b09428a156d9ec9fbaaab6ee:'
            'clearpath_sensors_description/meshes/hesai_xt32.stl',
        variant='XT32 — static exterior; hardware revision unmarked in source',
        author='Clearpath Robotics (XT32 sensor-description geometry)',
        origin='lab',
        license='BSD-3-Clause',
        fidelity=3,
        opts=dict(up='z', unit_scale=1.0, parts={r'.*': 'sensor'}),
        ref_images=[
            dict(
                pdf='https://www.dtc-solutions.de/fileadmin/user_upload/Bilder_Download/C0-XT32_16_Brochure_202211.pdf',
                pdf_page=0, pdf_image=7,
                page='https://www.dtc-solutions.de/fileadmin/user_upload/Bilder_Download/C0-XT32_16_Brochure_202211.pdf#page=1',
                note='Hesai-authored XT32/16 brochure, listing source 4363, page 1; '
                     'pypdf image index 7 (Im0.jpg), complete sensor exterior. '
                     'The photo is family-labelled XT32/16; exact XT32 identity additionally '
                     'comes from the live listing and upstream XT32 mesh name.',
            ),
            dict(
                pdf='https://www.dtc-solutions.de/fileadmin/user_upload/Bilder_Download/C0-XT32_16_Brochure_202211.pdf',
                pdf_page=1, pdf_image=4,
                page='https://www.dtc-solutions.de/fileadmin/user_upload/Bilder_Download/C0-XT32_16_Brochure_202211.pdf#page=2',
                note='Hesai brochure page 2; pypdf image index 4 (Im22.jpg), base-side '
                     'connector and attached cable detail. The source mesh includes the '
                     'connector projection but omits the trailing cable.',
            ),
        ],
        ref_pages=[
            'https://www.hesaitech.com/from-180-stereo-cameras-to-12-lidar-sensors-rethinking-people-flow-analytics-in-retail/',
            'https://www.dtc-solutions.de/fileadmin/user_upload/Bilder_Download/C0-XT32_16_Brochure_202211.pdf',
            'https://www.hesaitech.com/compare',
            'https://www.hesaitech.com/product/xt32',
            'https://github.com/clearpathrobotics/clearpath_common/blob/'
            'b3b2bfe9a8b17a28b09428a156d9ec9fbaaab6ee/'
            'clearpath_sensors_description/urdf/hesai_lidar.urdf.xacro',
        ],
        claims=[
            'Live GRI row 784309f3-e14e-4760-8753-63e582b87f0a names Hesai XT32, '
            'family XT; there is no listing photo or marked hardware revision. Its '
            'source 4363 is the Hesai-authored XT32/16 brochure mirrored by DTC Solutions. '
            'The listing has 32 channels, 0.8 kg, 120 m range, and 31-degree vertical FOV.',
            'The brochure page 1 explicitly gives height 76.00 mm and top/bottom diameters '
            '100.0/103.0 mm. Its photo shows a flat lid, cylindrical window and metal base; '
            'page 2 shows the base-side cable connector. The unchanged source mesh has '
            'those exterior forms. The 108.753 x 102.839 x 75.982 mm full envelope includes '
            'the connector projection: vertices beyond x=-52 mm occupy x=-57.244..-52.331, '
            'y=-5.910..5.910, z=3.090..14.910 mm. This is not a 108.75-mm body diameter.',
            'The source lid at z>=73 mm spans x=-49.906..49.900 mm; body/base Y span is '
            '102.839 mm. Together with 75.982-mm height these match the nominal '
            '100/103-mm diameters and 76-mm height to the mesh approximation. No rescaling '
            'or geometry changes are proposed. The connector, not a mounting plate, explains '
            'the extra X envelope. No trailing cable is present in the mesh.',
            'The live maker product-page search extract labels XT32 dimensions as diameter '
            '76 x height 103.2 mm, inconsistent with the explicitly labelled maker brochure '
            'and the maker compare-page search extract (top 100, bottom 103, height 76). '
            'Do not silently use the transposed web dimensions or claim a new revision; '
            'the listing-linked brochure is the primary dimensional reference here.',
            'Full visual closure is one binary STL, 3516 triangles, no textures. The pinned '
            'hesai_lidar.urdf.xacro references this mesh at unit scale with XT32 material naming; '
            'ROS dimensions are metres. Root LICENSE grants BSD-3-Clause; package.xml '
            'declares BSD; no mesh exclusions were found. Preserve the root copyright notice.',
            'Direct mesh import creates no joints and no simulation internals. Hardware '
            'revision remains unmarked; eligibility is for this named XT32 exterior, not '
            'XT32M, XT16, or all models in the separate XT32M/32/16 family listing.',
        ],
        limits=(
            dict(
                en='Static XT32 exterior from Clearpath’s sensor description; no articulation '
                   'or internal components. Hardware revision is not marked in the source. '
                   'The model omits the trailing cable and uses an untextured, approximate exterior.',
                zh='来自Clearpath传感器描述的XT32静态外观；不包含可动关节或内部组件。'
                   '源文件未标注硬件修订版。模型不含外接线缆，外观为无贴图近似模型。',
            ),
        ),
    ),
    dict(gri='neuromeka-moby-rp', cat='amr',
         src='git:https://github.com/neuromeka-robotics/moby-ros2@'
             '8bd5c2a52d155e883e329f294fb87a6930f2aaaa:moby_description/urdf/moby.urdf.xacro',
         variant='Moby-RP V3 with Indy7 — upstream moby_rp_v3; two depth cameras and two LiDARs',
         author='Neuromeka Co., Ltd.; Intel Corporation (included RealSense description)',
         origin='maker', fidelity=3, license='MIT AND Apache-2.0',
         license_file=['LICENSE.md', 'moby_description/package.xml',
                       'moby_description/urdf/realsense_d415.urdf.xacro',
                       'moby_description/urdf/realsense_d435.urdf.xacro'],
         declared_license=dict(spdx='Apache-2.0', holder='2023 Intel Corporation. All Rights Reserved.',
                               where=[
             'At pin 8bd5c2a52d155e883e329f294fb87a6930f2aaaa, '
             'moby_description/urdf/realsense_d435.urdf.xacro explicitly carries '
             '"Copyright 2023 Intel Corporation. All Rights Reserved." and '
             '"Licensed under the Apache License, Version 2.0". '
             'The original included RealSense source headers are retained in the combined notice.']),
         opts=dict(xacro_args=dict(name='moby', moby_type='moby_rp_v3', sim_gazebo='false'),
                   parts={r'^(top_frame|bottom_frame|link0)$': 'base',
                          r'^(fl|fr|rl|rr)_(rot|tract)_link$': 'wheel',
                          r'^link[1-3]$': 'arm', r'^link[45]$': 'wrist', r'^link6$': 'flange',
                          r'^(front|rear)_(camera|lidar).*': 'sensor'}),
         ref_pages=[
             'https://s3.ap-northeast-2.amazonaws.com/landing.neuromeka.com/upload/CompanyProfile/'
             'Neuromeka_Company+Profile+v.250731_ENG(youtube).pdf#page=23',
             'https://github.com/neuromeka-robotics/moby-ros2/tree/'
             '8bd5c2a52d155e883e329f294fb87a6930f2aaaa/moby_description'],
         ref_images=[dict(
             pdf='https://s3.ap-northeast-2.amazonaws.com/landing.neuromeka.com/upload/CompanyProfile/'
                 'Neuromeka_Company+Profile+v.250731_ENG(youtube).pdf',
             pdf_page=22, pdf_image=0,
             page='https://s3.ap-northeast-2.amazonaws.com/landing.neuromeka.com/upload/CompanyProfile/'
                  'Neuromeka_Company+Profile+v.250731_ENG(youtube).pdf#page=23',
             note='Official Neuromeka company profile v.250731 ENG, page 23, image 0 (Image169): '
                  'Moby-RP (V3.3) specification and photograph of the Indy-equipped demonstration. '
                  'The photographed gripper is not included in the source model.')],
         claims=[
             'Independent-review candidate, not publication approval. Live GRI source 5409 identifies '
             'Moby-RP V3.3; official Neuromeka Company Profile v.250731 ENG, PDF page 23, '
             'explicitly labels Moby-RP (V3.3): W660 x L960 x H600 mm, 180 kg, '
             '210 kg with Indy, 40 kg platform payload and Indy7 compatibility.',
             'Local primary evidence in this review packet: sources/Neuromeka_Company_Profile_v250731_ENG.pdf '
             '(unaltered official download; SHA256 '
             '30289278c6252dc36403b0d5ff35ad87e9198e887e497cb28522729dc3287729). '
             'Read PDF page 23, or sources/Neuromeka_Company_Profile_v250731_ENG-page23.txt '
             'for raw extracted text and sources/Neuromeka_Company_Profile_v250731_ENG-page23.png '
             'for the complete page including table and photograph. Original URL is retained in ref_pages.',
             'V3-to-V3.3 correspondence is corroborated, not an explicit upstream version equivalence: '
             'pinned README.md line 128 names moby_rp_v3 as a selectable robot; '
             'moby_bringup/param/moby_config.yaml line 1 sets moby_type: moby_rp_v3 for real bringup; '
             'moby_display.launch.py explicitly offers that selector. Local unchanged copies are '
             'sources/moby-ros2-README.md, sources/moby-ros2-moby_config.yaml and '
             'sources/moby-ros2-moby_display.launch.py; sources/pinned-repo-sources.json records '
             'their pinned URLs and hashes. sources/moby-ros2-moby_macro.xacro shows the V3 '
             'Indy7/two-camera/two-LiDAR assembly. Official PDF page 23 supplies the explicitly '
             'V3.3-labelled dimensions, Indy7 compatibility and photograph. Matching geometry and '
             'configuration corroborate the mapping, but no explicit maker statement equating '
             'the repository selector moby_rp_v3 with marketing revision V3.3 was found.',
             'Use explicit moby_rp_v3, not the different moby_rp default. The full maker configuration '
             'includes Indy7, two RealSense D435 cameras and two SICK TiM771S LiDAR meshes. '
             'No sensors, arm, brackets or source geometry are removed or invented.',
             'Source chassis/steering/wheels at zero pose measure L959.100 x W659.100 x H601.313 mm '
             'with chassis-top Z601.500 mm above the source footprint. This is an upstream approximation '
             'of the nominal 960 x 660 x 600 mm platform. Complete assembled bounds include Indy7 '
             'and must not be compared to the platform-only 600 mm height. No scale override.',
             'Keep all source joint types, axes, limits and mimic relations if present. Four steering '
             'and four traction joints plus the six arm joints describe kinematics, not autonomous '
             'navigation, safety certification or a validated mobile dynamics controller.',
             'Root LICENSE.md is MIT, copyright 2023 Neuromeka Co., Ltd., with no mesh exclusions. '
             'package.xml declares BSD-3-Clause; retain this published metadata, but do not call it '
             'a proven placeholder, an exclusive grant, or formal dual licensing. Intel source files '
             'retain Apache-2.0 headers and the complete Apache licence is bundled.',
             'INDEPENDENT REVIEW REQUIRED: Realsense_d435.stl and Sick_Tim771S.stl entered in '
             'f43744273229621629cb7eb5ff16f8506868612a without upstream attribution. Their exact '
             'derivation and ownership chains remain unverified. No contradictory third-party '
             'restriction was found; absence of per-file notices is not a restriction. Reviewer must '
             'assess root MIT coverage and these provenance gaps before any publication.',
             'Exact maker reference: the exhibition photograph embedded as Image169, image index 0, '
             'on official Neuromeka Company Profile v.250731 ENG PDF page 23 (page index 22), '
             'beside the explicit Moby-RP (V3.3) specification. It shows a platform-mounted Indy '
             'with a gripper; this source model stops at the arm flange and has no gripper. '
             'The photo is reference evidence only, not a redistributable model asset. '
             'No unversioned maker gallery is substituted.'],
         limits=[
             dict(en='The arm ends at its flange; no gripper or workpiece is included. '
                     'The maker reference photograph shows an equipped demonstration with a gripper.',
                  zh='机械臂模型止于法兰，不包含夹爪或工件。厂商参考照片展示了安装夹爪的演示配置。'),
             dict(en='Maker moby_rp_v3 configuration with Indy7, two depth cameras and two LiDARs; '
                     'the 40 kg figure is platform payload, not arm payload. Nominal 960 × 660 × 600 mm '
                     'dimensions describe the platform, not the complete assembly with its arm.',
                  zh='采用厂商 moby_rp_v3 配置，含 Indy7、两个深度相机和两个激光雷达；40 kg 为平台载荷，'
                     '并非机械臂载荷。标称 960 × 660 × 600 mm 为平台尺寸，不是含机械臂的整机尺寸。'),
             dict(en='Upstream chassis and wheel geometry approximates the nominal dimensions '
                     '(959.10 × 659.10 × 601.31 mm at zero pose); retained without rescaling. '
                     'Joint motion illustrates the description only, not autonomous navigation or safety performance.',
                  zh='上游底盘和车轮几何为标称尺寸的近似值（零位姿 959.10 × 659.10 × 601.31 mm），'
                     '保留原始比例。关节运动仅展示源描述，不代表自主导航或安全性能。')]),
    *[dict(gri=slug, cat='industrial-arm',
           src='git:https://github.com/RealManRobot/rm_robot@'
               '62869d45c2c66b8a0ee6265612ebb812a0f2ad5f:rm_description/urdf/' + path,
           variant=f'{model} Standard — 6 axes, 3 kg payload, 900 mm reach; no 6F/6FB sensor',
           author='RealMan Robotics', origin='maker', license='Apache-2.0', license_file='LICENSE',
           declared_license=dict(spdx='Apache-2.0', holder='2024 realman-robotics', where=[
               'https://github.com/RealManRobot/rm_robot/blob/62869d45c2c66b8a0ee6265612ebb812a0f2ad5f/README.md: '
               '"All packages of rm_robot are licensed under the Apache 2.0 license."',
               'https://github.com/RealManRobot/rm_robot/blob/62869d45c2c66b8a0ee6265612ebb812a0f2ad5f/LICENSE: '
               '"Copyright 2024 realman-robotics" and "Licensed under the Apache License, Version 2.0".']),
           opts=dict(parts={r'^base_link$': 'base', arm: 'arm', wrist: 'wrist',
                            r'^[Ll]ink6$': 'flange'}),
           ref_pages=[f'https://www.realman-robotics.cn/cn/products/{slug}.html',
                      'https://develop.realman-robotics.com/en/robot/ros/description',
                      'https://develop.realman-robotics.com/en/robot4th/download/model'],
           ref_images=[dict(
               url='https://www.realman-robotics.cn/prop/products-images/机械臂/' + image,
               page=f'https://www.realman-robotics.cn/cn/products/{slug}.html',
                note=f'Maker product-page image explicitly labelled {model} 标准版 (Standard).'),
                *([dict(
                    url='https://develop.realman-robotics.com/realman/docs/images/multimedia/en/robot/robotParameter/RML63OntologyParameters/RML_63_image1.png',
                    page='https://develop.realman-robotics.com/en/robot/robotParameter/RML63OntologyParameters/',
                    note='Official paired orthogonal RML63 drawing: the same upper link appears straight/tapered in one view and curved in the perpendicular view. Compare matching orientations; dimensions include 1072.1 mm height, 172 mm base offset, 380/405 mm arm segments.')]
                  if slug == 'rml63' else [])],
           claims=[
               f'The live {slug} listing and its official product-page source identify the Standard '
               '900 mm, 3 kg, six-axis arm; the same page separately specifies the 917 mm '
               'six-axis force-sensor version. Official ROS documentation separates ordinary '
               '63/eco63 selectors from _6f/_6fb variants. This entry uses the plain Standard URDF.',
               ('ECO63 resolves seven visual DAEs and seven collision STLs. All DAEs contain geometry '
                'without external image dependencies; all STLs have valid binary triangle-count lengths. '
                'The Standard final joint offset is 79.5 mm, versus 96.5 mm and a different terminal '
                'mesh in _6FB. Zero-pose forward kinematics gives an axial span of 900.0003 mm above '
                'the 162.5 mm base offset (410 + 380 + 110 mm nominal), with lateral offsets.'
                if slug == 'eco63' else
                'RML63 resolves seven valid binary STLs shared by visual and collision references, '
                'with no external textures. The Standard final joint offset is 115 mm, versus '
                '132.3 mm in _6FB and 143.6 mm in _6F, with distinct terminal geometry. Zero-pose '
                'forward kinematics gives an axial span of 899.9995 mm above the 172 mm base offset '
                '(380 + 405 + 115 mm nominal), with lateral offsets. The maker calls it '
                '"6 自由度长臂展仿人机械臂" (six-degree-of-freedom, long-reach anthropomorphic robotic arm); '
                'catalog classification is industrial-arm, not a complete humanoid robot.'),
               'The root LICENSE grants Apache-2.0, copyright 2024 realman-robotics. The pinned '
               'README explicitly says "All packages of rm_robot are licensed under the Apache 2.0 '
               'license." rm_description/package.xml instead says BSD and retains TODO author/'
               'maintainer fields. This inconsistency is disclosed without changing source metadata. '
               'The shipped LICENSE preserves the original root notice and adds the full standard '
               'Apache-2.0 text with the pinned declaration evidence; it is not byte-identical to the root notice.',
               'Source geometry, transforms and joint limits are unmodified inputs; the existing '
               'manifest serializer rounds limits to four decimal radians. The original terminal '
               'mesh is an approximately 68 x 73 x 29 mm tool interface, grouped as flange. '
               'RML63 link4 is a long arm segment and remains in the arm group. No geometry is split '
               'or invented. Package height is not reach; no scale correction is inferred from height.'],
           limits=(
               dict(en=f'Shows the {model} Standard standalone arm only, excluding 6F/6FB force sensors, '
                       'vision variants, end tools, external controller and installation geometry.',
                    zh=f'仅展示{model}标准版独立机械臂，不包含6F/6FB力传感器、视觉版本、'
                       '末端工具、外部控制器及安装环境几何。'),
               dict(en='Source transforms and limits are retained as inputs; manifest limits are rounded '
                       'to four decimal radians. Dimensions describe the zero pose, not the 900 mm '
                       'working radius. Kinematics confirm the nominal axial span with lateral offsets; '
                       'maximum tool workspace has not been independently validated. Root LICENSE/README '
                       'grant Apache-2.0; package.xml inconsistently declares BSD with TODO metadata.',
                    zh='源变换及限位作为输入保持不变；清单限位以弧度保留四位小数。尺寸对应零位姿，'
                       '并非900毫米工作半径。运动学确认标称轴向跨度并存在横向偏移；未独立验证最大'
                       '工具工作空间。根目录LICENSE/README授予Apache-2.0许可，package.xml则'
                       '不一致地标注BSD并保留TODO元数据。')))
      for slug, model, path, arm, wrist, image in [
          ('eco63', 'ECO63', 'ECO63/eco63.urdf', r'^Link[1-3]$', r'^Link[45]$',
           'ECO系列/ECO63/ECO63-标准版/前视图-标准版.png'),
          ('rml63', 'RML63', 'RML63/rml_63_description.urdf', r'^link[1-4]$', r'^link5$',
           'RML系列/RML63/RML63-标准版/63.109.png')]],
    *[dict(gri=slug, cat='industrial-arm',
           src='git:https://github.com/RealManRobot/rm_robot@'
               '62869d45c2c66b8a0ee6265612ebb812a0f2ad5f:rm_description/urdf/' + path,
           variant=f'{model} Standard — {dof} axes, 5 kg payload, 610 mm reach; no 6F/6FB sensor',
           author='RealMan Robotics', origin='maker', license='Apache-2.0',
           license_file='LICENSE',
           declared_license=dict(spdx='Apache-2.0', holder='2024 realman-robotics', where=[
               'https://github.com/RealManRobot/rm_robot/blob/62869d45c2c66b8a0ee6265612ebb812a0f2ad5f/README.md: '
               '"All packages of rm_robot are licensed under the Apache 2.0 license."',
               'https://github.com/RealManRobot/rm_robot/blob/62869d45c2c66b8a0ee6265612ebb812a0f2ad5f/LICENSE: '
               '"Copyright 2024 realman-robotics" and "Licensed under the Apache License, Version 2.0".']),
           opts=dict(parts={r'^base_?link$': 'base',
                            arm: 'arm', wrist: 'wrist', rf'^Link{dof}$': 'flange'}),
           ref_pages=[
               f'https://www.realman-robotics.cn/cn/products/{slug}.html',
               'https://develop.realman-robotics.com/en/robot/ros/description',
               'https://develop.realman-robotics.com/en/robot4th/download/model']
               + (['https://develop.realman-robotics.com/en/robot/robotParameter/RM75OntologyParameters/']
                  if slug == 'rm75' else []),
           ref_images=[dict(
               url='https://www.realman-robotics.cn/prop/products-images/机械臂/' + image,
               page=f'https://www.realman-robotics.cn/cn/products/{slug}.html',
               note=f'Official product-page image explicitly labelled {model} 标准版 (Standard). '
                    + ('RM65 and RM75 hero files are byte-identical on the maker site; this reused '
                       'image does not independently distinguish their axis counts.'
                        if slug in ('rm65', 'rm75') else ''))]
               + ([dict(
                   url='https://develop.realman-robotics.com/realman/docs/images/multimedia/en/robot/'
                       'robotParameter/RM75OntologyParameters/RM_75_image1.png',
                   page='https://develop.realman-robotics.com/en/robot/robotParameter/RM75OntologyParameters/',
                   note='Official RM75-B dimensional drawing explicitly labels joints 1–7 and 850.5 mm '
                        'zero-pose height. Page identifies B as Standard, d7=144 mm and 610 mm reach.')]
                  if slug == 'rm75' else []),
           claims=[
               f'The live {slug} listing and its exact manufacturer source page identify {dof} axes, '
               '5 kg payload and 610 mm reach. The manufacturer distinguishes Standard from the '
               '627 mm six-axis force-sensor version. Official ROS documentation maps ordinary '
               '65/75/eco65 model selectors separately from _6f/_6fb variants.',
               f'The pinned plain URDF resolves {dof + 1} visual DAE meshes and {dof + 1} collision '
               'STL meshes, including the base and every moving link. All STL byte lengths match '
               'their binary triangle counts; DAEs contain geometry, declare metre units and have '
               'no external image dependencies. No Xacro expansion is needed.',
               'The root LICENSE grants Apache-2.0, copyright 2024 realman-robotics. The pinned '
               'README explicitly says "All packages of rm_robot are licensed under the Apache 2.0 '
               'license." rm_description/package.xml instead declares BSD and contains TODO author/'
               'maintainer fields. This metadata inconsistency is disclosed, not rewritten; the '
               'Apache-2.0 assessment relies on the explicit repository-wide grant. The shipped LICENSE '
               'preserves the original root notice and adds the full standard Apache-2.0 text with '
               'the pinned declaration evidence; it is not byte-identical to the root notice.',
               'Source joint transforms, visual transforms and limits are unmodified inputs. The '
               'existing manifest serializer rounds joint limits to four decimal places in radians '
               '(visible for ECO65); no replacement physical limits are introduced. The '
               'terminal link is a separate approximately 68 x 73 x 29 mm tool-interface mesh, '
               'grouped as flange without splitting or inventing geometry. Zero-pose package '
               'height is not the manufacturer working radius.',
               ('Source zero-pose forward kinematics gives 610 mm from the shoulder joint to the '
                'terminal joint for RM65/RM75 (256 + 210 + 144 mm), above a 240.5 mm base offset. '
                'Their official hero image files are byte-identical and cannot independently prove '
                'six versus seven axes; use the maker model documentation and source joint chains.'
                if slug in ('rm65', 'rm75') else
                'ECO65 source zero-pose kinematics has a 610.0002 mm axial shoulder-to-terminal span '
                '(260 + 240 + 110 mm), with lateral offsets. First-to-last joint distance is '
                '616.3777 mm, not an independently validated maximum tool working radius. '
                'No scale correction is inferred from that difference.')],
           limits=(
               dict(en=f'Shows the {model} Standard arm only. Excludes 6F/6FB force-sensor versions, '
                       'vision variants, end tools, external controller and installation geometry. '
                       'The flange group is the original terminal tool-interface mesh.',
                    zh=f'仅展示{model}标准版机械臂。不包含6F/6FB力传感器版本、视觉版本、末端工具、'
                       '外部控制器及安装环境几何。法兰分组采用原始末端工具接口网格。'),
               dict(en='Maker transforms and joint limits are unmodified inputs, including rounded rotations. '
                       'The manifest rounds joint limits to four decimal places in radians. '
                       'Displayed dimensions describe the zero pose, not the 610 mm working radius. '
                       'Root LICENSE/README grant Apache-2.0; package.xml inconsistently says BSD '
                       'and retains TODO author/maintainer fields.',
                    zh='制造商的变换及关节限位作为输入保持不变，包括取整的旋转值。'
                       '清单中的关节限位以弧度保留四位小数。显示尺寸对应零位姿，'
                       '并非610毫米工作半径。根目录LICENSE/README授予Apache-2.0许可；'
                       'package.xml不一致地标注BSD，并保留TODO作者及维护者字段。')))
      for slug, model, dof, path, arm, wrist, image in [
          ('rm65', 'RM65', 6, 'RM65/rm_65.urdf', r'^Link[1-3]$', r'^Link[45]$',
           'RM系列/RM65/RM65-标准版/65-.209.png'),
          ('rm75', 'RM75', 7, 'RM75/rm_75.urdf', r'^Link[1-4]$', r'^Link[56]$',
           'RM系列/RM75/RM75-标准版/65-.209.png'),
          ('eco65', 'ECO65', 6, 'ECO65/eco65.urdf', r'^Link[1-3]$', r'^Link[45]$',
           'ECO系列/ECO65/ECO65-标准版/正视图-标准版.png')]],
    dict(gri='epson-gx8', cat='industrial-arm',
         src='git:https://github.com/Epson-Robots/epson-robot-ros2@'
             '7ead19a7189e052ab7fb49fdc6922f484f893cdd:'
             'epson_robot_description/models/GX8-C452S/urdf/epson_robot.urdf.xacro',
         variant='GX8-C452S — C-generation, 450 mm reach, 200 mm Z stroke, standard tabletop',
         author='Seiko Epson Corporation', origin='maker', license='Apache-2.0',
         license_file=['LICENSE', 'NOTICE.txt'],
         opts=dict(parts={r'^base_link$': 'base', r'^j[12]_link$': 'arm',
                          r'^j[34]_link$': 'wrist'}),
         ref_pages=[
             'https://files.support.epson.com/far/docs/gx_robot_r10.pdf',
             'https://epson.com/For-Work/Robots/SCARA/GX8C-SCARA-Robot/p/RGX8-C452SST8',
             'https://files.support.epson.com/far/docs/scara_gx8_robot_specification_sheet_cpd-62188_final.pdf'],
         ref_images=[
             dict(url='https://mediaserver.goepson.com/adaptivemedia/rendition?'
                      'id=2c1e7b98fd43a8e641a3e8595d768f544f71ff4d&'
                      'vid=2c1e7b98fd43a8e641a3e8595d768f544f71ff4d&'
                      'prid=1200Wx1200H&clid=SAPDAM&prclid=banner&'
                      'assetDescr=GX8C-452S_Product_04_690x460%402x',
                  page='https://epson.com/For-Work/Robots/SCARA/GX8C-SCARA-Robot/p/RGX8-C452SST8',
                  note='Maker GX8C-452S standard tabletop configuration, Product 04; not the cleanroom hero image.')],
         claims=[
             'Epson GX series Manual Rev.10, pp.144–145, decodes GX8-C452S as 450 mm arm length, '
             '200 mm joint-3 stroke, standard environment (IP20), tabletop mounting and standard rear cable routing. '
             'Pages 150–152 share the standard-model dimensional drawings across GX8-A/GX8-B/GX8-C452S; '
             'p.404 groups A/B/C under GX8. The generic GRI GX8 listing explicitly includes 450/550/650 mm '
             'and tabletop/ceiling/wall configurations with 8 kg maximum (4 kg rated) payload. This is the '
             'identified C-generation configuration, not a claim to depict the original 2022 A-generation.',
             'The pinned maker Xacro has four independent joints: J1/J2/J4 revolute and J3 prismatic. '
             'Its 200 mm and 250 mm horizontal joint offsets give 450 mm reach. J3 is a zero-size '
             'kinematic intermediary; its descendant J4 carries the shaft mesh, which inherits both '
             'J3 translation and J4 rotation. No separate flange or missing shaft is reconstructed.',
             'All four referenced STL meshes and all three included Xacros exist at the pin. '
             'The root Apache-2.0 licence names Seiko Epson Corporation; epson_robot_description/package.xml '
             'also declares Apache-2.0. The root LICENSE and NOTICE.txt are retained.',
             'Maker limits and transforms are unchanged: J1 -1.08210456234225 to 4.22369721593205 rad '
             '(approximately -62 to 242 degrees), J2 +/-2.57 rad, J3 -0.200000061035156 to 0 m, '
             'J4 +/-6.28318623410345 rad. J1 has a 304-degree span centred at +90 degrees. '
             'J2 is approximately +/-147.250153 degrees versus the manual +/-147.5 degrees. '
             'Rounded 1.57-radian visual rotations are retained. Independently transformed zero-pose '
             'geometry is approximately 599.54 x 268.84 x 708.73 mm; the shared drawing gives 709 mm height.'],
         limits=(
             dict(en='Shows GX8-C452S: C-generation, 450 mm reach, 200 mm Z stroke, standard IP20 tabletop '
                     'configuration with rear cable routing. It does not depict the original 2022 A-generation, '
                     '550/650 mm arms, long-stroke, wall/ceiling, bottom-cable, ESD, cleanroom or IP65 versions. '
                     'The controller, optional tooling and installation cabling are not represented.',
                  zh='展示GX8-C452S：C代、450毫米臂展、200毫米Z轴行程、标准IP20台面安装及后部出线配置。'
                     '不代表2022年原始A代、550/650毫米臂展、长行程、壁挂/吊装、底部出线、防静电、洁净室或IP65版本。'
                     '未展示控制器、可选末端工具及安装线缆。'),
             dict(en='Retains Epson’s precise source limits and rounded 1.57-radian visual rotations. '
                     'J1 is -62 to 242 degrees in the source coordinate convention; J2 is approximately '
                     '+/-147.250153 degrees rather than the manual +/-147.5 degrees. J3 has no separate '
                     'visible solid: its translation moves the shaft carried by J4. The shaft is grouped '
                     'as wrist; no separate flange geometry is invented.',
                  zh='保留爱普生源文件的精确关节限位及取整为1.57弧度的视觉旋转。'
                     '源坐标约定下J1为-62至242度；J2约为正负147.250153度，而非手册中的正负147.5度。'
                     'J3没有独立可见实体，其平移带动J4承载的轴；轴归入腕部，不虚构独立法兰几何。'))),
    *[dict(gri=f'elephant-robotics-mycobot-320-{version}', cat='cobot',
           src='git:https://github.com/elephantrobotics/mycobot_ros@'
               '8a2347b5db17d46b4955546fa862c61b61bcc035:'
               f'mycobot_description/urdf/mycobot_320_{version}_2022/new_mycobot_pro_320_{version}_2022.urdf',
           variant=f'myCobot 320 {version.upper()} — maker 2022 bare six-axis arm',
           author='Elephant Robotics', origin='maker', license='BSD-2-Clause',
           license_file=['mycobot_description/LICENSE', 'LICENSE'],
           ref_pages=[f'https://www.elephantrobotics.com/mycobot-320-{version}-cn/',
                      f'https://docs.elephantrobotics.com/docs/mycobot_320_{version}_en/'
                      f'11-ApplicationBaseROS/11.1-ROS1/11.1.{section}-320{version.upper()}/11.1.{section}.4-基础功能.html',
                      'https://github.com/elephantrobotics/mycobot_ros/blob/'
                      '8a2347b5db17d46b4955546fa862c61b61bcc035/'
                      f'mycobot_320/{package}/launch/mycobot_320_slider.launch'],
           claims=[f'The maker ROS manual explicitly identifies the 2022 myCobot 320-{version.upper()} and '
                   f'prescribes {package}/mycobot_320_slider.launch. At the pinned commit that launch file '
                   f'selects mycobot_320_{version}_2022/new_mycobot_pro_320_{version}_2022.urdf. '
                   'The exact published listing and maker product page specify 350 mm reach and 1000 g payload. '
                   'The source has seven visual links and six revolute joints; the variant-specific base meshes '
                   'and all original joint/visual transforms are retained.',
                   'The description package and its mesh assets carry BSD-2-Clause, Copyright 2020 Elephant '
                   'Robotics (mycobot_description/LICENSE). The repository README separately states BSD-3-Clause; '
                   'its root notice, including the upstream placeholder copyright name, is retained alongside '
                   'the package notice without replacing the specific description-package licence.'],
           limits=(dict(en=f'Shows the maker’s documented 2022 myCobot 320 {version.upper()} bare-arm configuration. '
                           'Optional grippers, cameras and AI-kit equipment are not fitted. This is not a claim '
                           'that all later hardware revisions have identical geometry.',
                        zh=f'展示制造商文档中的2022版myCobot 320 {version.upper()}裸臂配置；'
                           '未安装选配夹爪、相机或人工智能套件，不代表后续所有硬件修订版的几何均相同。'),))
      for version, section, package in (
          ('m5', '1', 'new_mycobot_320'),
          ('pi', '2', 'new_mycobot_320_pi'))],
    *[dict(gri=f'dji-robomaster-{slug}', cat='education',
           src='git:https://github.com/jeguzzi/robomaster_ros@'
               'a8cdf42b5a7157fa3699eaa9dbb6ae021570c9c3:'
               f'robomaster_description/urdf/robomaster_{model}.urdf.xacro',
           variant=f'RoboMaster {name} — community 2021 description, default exterior configuration',
           author='Jérôme Guzzi / jeguzzi/robomaster_ros', origin='community',
           license='MIT', license_file='LICENSE',
           opts=dict(motion=r'(?!)', explode=0, internals=False,
                     parts={r'wheel_link$': 'wheel',
                            r'camera|hit_sensor': 'sensor',
                            r'gripper': 'gripper',
                            r'^(arm_|rod_|triangle_|endpoint_bracket)': 'arm',
                            r'.*': 'body'}),
           ref_pages=[
               f'https://www.dji.com/support/product/robomaster-{slug}',
               f'https://www.dji.com/robomaster-{slug}/specs',
               manual,
               'https://github.com/jeguzzi/robomaster_ros/blob/'
               'a8cdf42b5a7157fa3699eaa9dbb6ae021570c9c3/docs/robomaster_description.rst',
               'https://github.com/jeguzzi/robomaster_ros/blob/'
               'a8cdf42b5a7157fa3699eaa9dbb6ae021570c9c3/docs/introduction.rst'],
           ref_images=([dict(
               url='https://se-cdn.djiits.com/tpc/uploads/spu/cover/'
                   '58d2ea1c-f1ef-420c-8ba1-d65fa3aa40f7@ultra.png',
               page='https://store.dji.com/product/robomaster-s1',
               note='DJI store product image recorded as the published S1 listing source image.')]
                 if model == 's1' else [dict(
                     pdf=manual, pdf_page=5, pdf_full_page=True,
                     page=manual + '#page=6',
                     note='DJI EP Core manual page 6, rendered in full: vector product diagram and numbered component legend. Measurement pose is not specified.')]),
           claims=[
               f'Live database GET on 2026-12-04 confirms the published education listing RoboMaster {name}. '
               'The pinned description documentation explicitly identifies S1 gimbal/blaster and EP Core '
               'arm/gripper/metal-extension configurations. Filename robomaster_ep is documented as EP Core, '
               'not a claim that the complete EP kit and EP Core electronics are interchangeable.',
               f'Default Xacro expansion resolves {all_refs} unique visual/collision mesh paths, including '
               f'{visual_refs} unique visual meshes, with no missing mesh files. Source mesh textures are present. '
               'No optional ToF sensors are enabled, no accessories are added, and source transforms and scale '
               'are retained. Source inventory and remaining identity gaps are recorded in SOURCE-AUDIT.md.',
               'Community repository root MIT grant, Copyright (c) 2021 Jérôme Guzzi, retained in full. '
               'Meshes were added by Jerome Guzzi in 98defe48905c473f16f0a41e126b3561e7cd381c '
               '(2021-03-22, Added meshes. Added S1). DAE contributor metadata says Blender User, not DJI. '
               'No maker approval or independently established original mesh authorship is claimed. '
               'Package.xml retains TODO: License declaration; geometry coverage of the root grant needs review.',
               'Independent PyCollada diagnosis reproduced both default-pose bounds and confirmed source '
               'transforms. sources/rm-independent-bboxes.json, rm-link-bboxes-mm.csv and rm-source-sha256.json '
               'retain the measurements and source hashes. This validates conversion transforms, not retail '
               'dimensional equivalence; qualified independent review is still required. No rescaling.',
               *(['LOCAL PRIMARY EVIDENCE: sources/rm-official-ep.pdf is the original DJI EP Core manual, '
                  'SHA256 1fdf9ead610849e6abe16174ac1d0d2fa95218fe20a8b1b24fe701eee804dfdf. '
                  'sources/rm-official-ep-page-6.png is the chosen full-page configuration diagram with '
                  'component legend (PDF zero-based page 5); manual p.57 supplies dimensions. '
                   'sources/rm-official-ep-provenance.json records URL and hashes. These are primary-document '
                   'copies, not exact retail dimension or pose approval. '
                   'PDF page index 5 has zero embedded images. The configured reference uses full-page '
                   'rendering, not embedded-image extraction; verify successful collection before visual review.']
                 if model == 'ep' else []),
               dimensions],
           limits=(
               dict(en=f'Shows the community description of RoboMaster {name}: {configuration}. '
                       'Default source pose, no optional ToF sensors, no reconstructed internals. '
                       'Part groups identify physical source components, not verified service assemblies.',
                    zh=f'展示社区描述文件中的RoboMaster {name}：{configuration_zh}。'
                       '采用源文件默认姿态，不安装可选ToF传感器，不重建内部结构。'
                       '部件分组对应源文件中的实体，不代表经验证的维修组件。'),
               dict(en=motion_note + ' Joint animation is disabled; this is not a claim of zero physical DoF. '
                        'Exploded view is disabled; components remain assembled.',
                    zh=motion_zh + '已关闭关节动画，并非声称实体机器人没有自由度。'
                        '爆炸视图已关闭，部件保持组装状态。'),
               dict(en='Third-party community geometry under the repository root MIT grant, pending asset-rights '
                       'review. The package licence field is TODO; Blender metadata does not prove original '
                       'authorship. DJI product references identify the hardware, not approval of this model. '
                       'Source material appearance may be simplified during conversion.',
                    zh='第三方社区几何采用仓库根目录MIT授权，具体资产权利仍待审核。'
                       '包内许可字段为TODO，Blender元数据不能证明原始作者身份。'
                       '大疆产品资料仅用于识别硬件，不表示大疆认可此模型。转换可能简化源材质外观。'),
               dict(en=dimensions, zh=dimensions_zh)))
      for slug, model, name, all_refs, visual_refs, manual, configuration, configuration_zh, motion_note, motion_zh, dimensions, dimensions_zh in [
          ('s1', 's1', 'S1', 48, 41,
           'https://dl.djicdn.com/downloads/robomaster-s1/20220429UM/RoboMaster_S1_User_Manual_v1.8_EN.pdf',
           'four Mecanum wheels, gimbal/blaster, gimbal-mounted camera and intelligent controller',
           '四个麦克纳姆轮、云台及发射器、安装在云台上的相机及智能中控',
           'The source has four wheel joints and two gimbal joints. Its pitch limits (-0.5236 to 0.4363 rad) '
           'are not reconciled to DJI controllable pitch -20 to +35 degrees, so full joint behaviour is unvalidated.',
           '源文件包含四个车轮关节及两个云台关节。源俯仰限位（-0.5236至0.4363弧度）'
           '尚未与大疆公布的可控俯仰范围（-20至+35度）对应，因此完整运动行为未获验证。',
           'DJI S1 specifications give 320 x 240 x 270 mm (length x width x height). '
           'Independent PyCollada reproduces unscaled source bounds 333.770426 x 245.068141 x 342.222640 mm. '
           'Upright antennas determine maximum height, but housing without antennas still reaches 277.373 mm, '
           'above DJI 270 mm; antennas do not explain the entire discrepancy. Source transforms are correct. '
           'Qualified independent identity review remains required; no rescaling or exact dimensional approval.',
           '大疆S1规格为320×240×270毫米（长×宽×高）。未缩放的源默认姿态为'
           '333.770426×245.068141×342.222640毫米，独立PyCollada计算已复现。'
           '竖直天线决定最大高度，但排除天线后外壳仍高277.373毫米，超过大疆270毫米；'
           '天线不能解释全部差异。源变换正确，仍须独立身份审核，不缩放或声称零售尺寸已获认可。'),
          ('ep-core', 'ep', 'EP Core', 64, 43,
           'https://dl.djicdn.com/downloads/ROBOMASTER_EP_CORE/20200727/RoboMaster_EP_Core_User_Manual_v1.0_EN.pdf',
           'four Mecanum wheels, parallel arm, gripper, metal extension and arm-mounted camera',
           '四个麦克纳姆轮、平行机构机械臂、夹爪、金属扩展平台及臂上相机',
           'The arm has partial mimic relationships, while gripper linkage joints are independent continuous '
           'joints without complete coupling. Coupled mechanics and physical end stops are not verified.',
           '机械臂仅包含部分随动关系，夹爪连杆关节为缺少完整耦合关系的独立连续关节。'
           '耦合机构运动及实体限位尚未验证。',
           'DJI EP Core manual/FAQ gives 390 x 245 x 330 mm and about 3.3 kg; its indexed support spec table '
           'also gives a conflicting 320 x 240 x 270 mm. The manual value is the identity reference, not a '
           'rescaling target. Independent PyCollada reproduces unscaled source bounds '
           '409.263974 x 245.068141 x 340.153908 mm: camera determines height, gripper finger the front extent. '
           'Source transforms are correct; DJI measuring pose is undefined. Original manual page 6 supplies '
           'the exact product configuration diagram, but not dimensional equivalence approval. '
           'Live listing has no accepted photo; qualified independent review remains required.',
           '大疆EP Core手册及常见问题给出390×245×330毫米、约3.3千克；'
           '索引中的支持规格表另列320×240×270毫米，与前者矛盾。手册尺寸用于身份参考，'
           '不是重新缩放的目标。独立PyCollada复现未缩放源尺寸409.263974×245.068141×340.153908毫米：'
           '相机决定高度，夹爪指端决定前缘。源变换正确，大疆测量姿态未明确。原始手册第6页提供'
           '准确产品配置图，但不代表尺寸等同性已获认可。线上条目无已接受照片，仍须独立审核。')]],
    dict(gri='clearpath-robotics-dingo', cat='amr',
         src='git:https://github.com/global-robot-index/robot-models@7b618453db74dffd9503a78519327660e073b530:'
             'gri_models/sources/wrappers/clearpath_do100.urdf.xacro',
         variant='Dingo-O (DO100) — standard bare four-mecanum-wheel platform',
         author='Clearpath Robotics (geometry); GRI (assembly wrapper)', origin='maker',
         license_file='../../../LICENSE',
         opts=dict(parts={r'^(front|rear)_(left|right)_wheel_link$': 'wheel'},
                   packages={'clearpath_platform_description':
                             'git:https://github.com/clearpathrobotics/clearpath_common@'
                             '66fac2a24fb6a4de6ded310e415def115f0b258d:clearpath_platform_description'}),
         ref_pages=['https://clearpathrobotics.com/dingo-indoor-mobile-robot/',
                    'https://github.com/clearpathrobotics/clearpath_common/blob/'
                    '66fac2a24fb6a4de6ded310e415def115f0b258d/'
                    'clearpath_platform_description/urdf/do100/do100.urdf.xacro'],
          ref_images=[
              dict(url='https://s3.amazonaws.com/assets.clearpathrobotics.com/wp-content/uploads/2023/10/09122116/Dingo-O-web-4.png',
                   page='https://clearpathrobotics.com/dingo-indoor-mobile-robot/',
                   note='Manufacturer Dingo-O bare-platform gallery photograph; close-up of chassis and mecanum wheels.'),
              dict(url='https://s3.amazonaws.com/assets.clearpathrobotics.com/wp-content/uploads/2026/07/16102106/DingoO_Website_1.png',
                   page='https://clearpathrobotics.com/dingo-indoor-mobile-robot/',
                   note='Manufacturer overall Dingo-O product rendering. Two upright antennas shown here are absent from the source model.')],
          claims=['The published Dingo listing specifies omnidirectional mobility, 13 kg weight, 20 kg payload '
                 'and 1.3 m/s speed, matching the maker Dingo product page. This is Dingo-O, not differential-drive '
                 'Dingo-D. The maker page gives 686 × 517 × 114 mm; unscaled DO100 source geometry measures '
                 'approximately 686.34 × 517.16 × 111.25 mm.',
                 'Apache-2.0 GRI assembly wrapper instantiates the unmodified BSD-3-Clause maker DO100 macro '
                 'with omni_4wd control and four mecanum wheels. Original mirrored wheel scales, joints and '
                 'visual transforms are retained. No external sensors, mounts or payload geometry are added.'],
         limits=(dict(en='Shows the standard bare Dingo-O omnidirectional platform, not Dingo-D. Optional sensor, '
                          'navigation, manipulation and charging packages are not fitted. The source model also omits '
                          'the upright antennas visible in the manufacturer’s overall product rendering.',
                       zh='展示标准裸机Dingo-O全向移动平台，而非Dingo-D；未安装选配传感器、导航、机械臂或充电套件。'
                          '源模型也未包含制造商整体产品渲染图中可见的直立天线。'),
                 dict(en='Unscaled maker geometry is approximately 686.34 × 517.16 × 111.25 mm, versus the maker’s '
                         '686 × 517 × 114 mm specification. The approximately 2.75 mm height difference is retained.',
                      zh='未经缩放的制造商几何约为686.34×517.16×111.25毫米，厂家规格为686×517×114毫米。'
                         '保留约2.75毫米的高度差。'))),
    *[dict(gri=slug, cat='amr',
           src='git:https://github.com/global-robot-index/robot-models@33e1e1f5f4e5a510783a0bbb7fcd538edad3dc9f:'
               f'gri_models/sources/wrappers/clearpath_{model}.urdf.xacro',
           variant=variant, author='Clearpath Robotics (geometry); GRI (assembly wrapper)', origin='maker',
           license_file='../../../LICENSE',
           opts=dict(parts={r'^(front|rear)_(left|right)_wheel_link$': 'wheel'}, packages={
               package: 'git:https://github.com/clearpathrobotics/clearpath_common@'
                        '66fac2a24fb6a4de6ded310e415def115f0b258d:' + package
               for package in packages}),
           ref_pages=['https://docs.clearpathrobotics.com/docs/ros/supported-components/',
                      'https://docs.clearpathrobotics.com/docs/ros/config/yaml/platform/drivetrain',
                      'https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/' +
                      ('husky/a300/user_manual_husky' if model == 'a300' else 'warthog/user_manual_warthog'),
                      'https://github.com/clearpathrobotics/clearpath_config/blob/'
                      f'ccb72ffd6cf67006e751124d4ec8f9797d2d9562/clearpath_config/sample/{model}/{model}_default.yaml'],
           claims=[claim,
                   'Local Apache-2.0 assembly wrapper instantiates unmodified BSD-3-Clause maker macros and meshes '
                   'from clearpath_common@66fac2a24fb6a4de6ded310e415def115f0b258d. '
                   'Configuration follows clearpath_config@ccb72ffd6cf67006e751124d4ec8f9797d2d9562. '
                   'Only ROS controller integration is disabled; no geometry is fabricated.'],
           limits=(dict(en='Shows the manufacturer’s standard four-outdoor-wheel configuration. Optional payloads, '
                           'tracks, manipulators and alternative wheel configurations are not represented.',
                        zh='展示制造商标准四轮户外轮胎配置，不包含选配载荷、履带、机械臂或其他车轮配置。'),
                   dict(en='The unscaled maker geometry measures about 990 × 698 × 381 mm; the manual lists '
                           '990 × 698 × 372 mm. The 9 mm height difference has not been corrected by scaling.',
                        zh='未经缩放的制造商几何模型约为990×698×381毫米；手册标注990×698×372毫米。'
                           '未通过缩放修正9毫米高度差。') if model == 'a300' else
                   dict(en='The unscaled maker geometry measures about 1524 × 1391 × 830 mm; the manual lists '
                           '1520 × 1380 × 830 mm. These small length/width differences are retained.',
                        zh='未经缩放的制造商几何模型约为1524×1391×830毫米；手册标注1520×1380×830毫米。'
                           '保留了这些较小的长宽差异。')))
      for slug, model, variant, packages, claim in (
          ('clearpath-robotics-husky-a300', 'a300',
           'Husky A300 — standard outdoor wheels, both bumpers and top plate',
           ('clearpath_platform_description', 'clearpath_sensors_description'),
           'Clearpath identifies Husky A300 separately from A200. The pinned a300_default.yaml specifies front and '
           'rear bumpers, default top plate and Phidgets IMU at xyz 0.059 0 0.161275 m; all are instantiated.'),
          ('clearpath-robotics-warthog-ugv', 'w200',
           'Warthog W200 — standard yellow four-wheel platform',
           ('clearpath_platform_description',),
           'Clearpath maps Warthog to W200. Its default drivetrain is diff_4wd with four outdoor wheels; '
           'the pinned w200_default.yaml specifies no optional attachments.'))],
    dict(gri='noetix-n2', cat='humanoid',
         src='git:https://github.com/Noetix-Robotics/noetix_n2_gym@153aad12dcc44aeafe378efe2f652873b02e0d89:'
             'resources/robots/N2/urdf/N2.urdf',
         variant='N2 maker simulation configuration (18 moving joints)',
         author='Noetix Robotics', origin='maker',
         ref_pages=['https://web.noetixrobotics.com/docs/通用人形机器人/N2%20综合使用文档'],
         claims=['The manufacturer N2 comprehensive manual links this training repository and describes '
                 '18 DoF (four per arm and five per leg), with standing dimensions 1140 × 491.38 × 280 mm. '
                 'This is the complete N2 URDF, not the reduced N2_10dof training variant.'],
         limits=(dict(en='Shows the manufacturer’s pinned 18-joint simulation configuration with fixed hands. '
                         'The source does not identify a hardware revision or serial-number range.',
                      zh='展示制造商发布的18关节仿真配置，双手固定。源文件未注明硬件修订版本或序列号范围。'),)),
    dict(gri='fourier-gr-1', cat='humanoid',
         src='git:https://github.com/FFTAI/Wiki-GRx-Models@7d96c758f048fe1bf92b3258864d94771ae0c093:'
             'GRX/GR1/gr1t1/urdf/gr1t1_fourier_hand_6dof.urdf',
         variant='GR-1 (GR1T1) with Fourier six-actuator hands',
         author='Fourier Intelligence', origin='maker',
         opts=dict(parts={r'^(left|right)_hand_(yaw|roll|pitch)_link$': 'arm'}),
         corresponding_source=dict(
             url='https://ajwvkxclddofaxvanhmj.supabase.co/storage/v1/object/public/media/models/sources/'
                 'fourier-gr-1--411572728c01ca1c-source.tar.gz',
             sha256='411572728c01ca1ca602f090227181c0e85b71189439e8ab22020202ad64085a',
             bytes=12819851,
             upstream_commit='7d96c758f048fe1bf92b3258864d94771ae0c093',
             upstream_file='GRX/GR1/gr1t1/urdf/gr1t1_fourier_hand_6dof.urdf',
             local_file='sources/fourier-gr-1--411572728c01ca1c-source.tar.gz'),
         ref_pages=['https://www.fftai.com/products-gr1'],
         claims=['The pinned upstream README maps GR-1 to GR1T1 with dexterous hands, and GR-1 Pro to GR1T2. '
                  'This package uses the GR1T1-directory URDF with Fourier six-actuator hands. '
                   'The upstream robot tag nevertheless says gr1t2; the original file is preserved unchanged.',
                   'Independent binary-source audit and actual rebuild results are available at '
                   'https://raw.githubusercontent.com/global-robot-index/robot-models/b2d7390/review/fourier-gr-1/source-completeness-audit.json '
                   'and https://raw.githubusercontent.com/global-robot-index/robot-models/b2d7390/review/fourier-gr-1/source-rebuild-audit.json . '
                   'The latter checks the final 411572728c01ca1c source capsule: all 67 upstream files match the pinned commit, '
                   'and rebuilding yields the identical GLB bytes. Dependencies were reused; a fresh dependency install was not tested. '
                   'These reports supplement the binary files that the text reader cannot open; assess their evidence rather than treating them as publication approval.'],
         limits=(dict(en='This model shows the GR1T1 version with Fourier hands. Other hand options and the GR-1 Pro revision are not represented.',
                       zh='此模型展示配备傅利叶灵巧手的GR1T1版本，不代表其他手部选项或GR-1 Pro版本。'),
                  dict(en='Upstream naming inconsistency: Fourier places this file in its GR1T1 directory, but the URDF robot tag says gr1t2.',
                       zh='上游命名存在不一致：傅利叶将此文件置于GR1T1目录中，但URDF的robot标签写为gr1t2。'))),
    # Official Orbbec source candidates; technical holds are recorded, not corrected by guessing.
    *[dict(
        gri=slug, cat=category,
        src='git:https://github.com/orbbec/OrbbecSDK_ROS2@'
            'ffba347cadc96d0457a91af59fc06cdf86052728:'
            f'orbbec_description/urdf/test_{model}.urdf.xacro',
        variant=f'{name} — static source exterior; geometry audit hold',
        author='Orbbec 3D Technology, Inc. (2023); SolidWorks URDF exporter metadata retained',
        origin='maker', license='Apache-2.0',
        license_file=['LICENSE', 'NOTICE', 'orbbec_description/package.xml',
                      f'orbbec_description/urdf/test_{model}.urdf.xacro',
                      f'orbbec_description/urdf/{shared}.urdf.xacro'],
        opts=dict(mesh_colours=True, motion=r'(?!)', explode=0, internals=False,
                  parts={r'.*': 'body'}),
        ref_pages=[page,
                   'https://github.com/orbbec/OrbbecSDK_ROS2/tree/'
                   'ffba347cadc96d0457a91af59fc06cdf86052728/orbbec_description'],
        claims=[
            f'Exact published DB slug {slug} and queue identity checked read-only. '
            f'Maker {name} page specifies W x H x D = {dimensions} mm. '
            f'DB snapshot, maker-page capture, mesh SHA-256s, transforms/materials and dimension '
            f'comparison are retained in review/{slug}/sources/.',
            f'The maker test_{model} wrapper explicitly includes {shared}.urdf.xacro. '
            'Shared 335/336 and 335L/336L descriptions are upstream mappings, not a claim '
            'that distinct retail variants have identical exterior details or optics.',
            'Root Apache-2.0 and the orbbec_description package Apache-2.0 declaration cover '
            'the official description/meshes; no asset carve-out found. Root NOTICE and both '
            'Xacro files are reproduced in LICENSE, retaining the original SolidWorks exporter '
            'metadata, including Stephen Brawner where present, without asserting CAD authorship.',
            'Source STL coordinates are imported in metres with original Xacro transforms and '
            'RGBA materials. No dimension-fitting scale, mesh deletion, transform correction or '
            'invented internal geometry. Frame-named meshes include real-looking optical/housing '
            'geometry and sometimes additional open planar fragments; names are not removal proof.',
            audit,
        ],
        limits=(
            dict(en='Static source exterior candidate only. Joint animation, exploded view and '
                    'internals are disabled. Zero animated joints does not mean zero physical '
                    'optics, sensors or electronics. Source CAD colours are not verified retail finishes.',
                 zh='仅为源文件静态外观候选模型。禁用关节动画、爆炸视图和内部结构。'
                    '零动画关节不表示没有真实光学器件、传感器或电子元件；CAD颜色未经实物验证。'),
            dict(en=audit,
                 zh='源几何仍有技术待核实项：保留原始网格、材质和坐标变换，未通过缩放、删除或猜测修正。'
                    '详细尺寸差异及待核实项见来源审计。'),
        ),
    ) for slug, category, name, model, shared, page, dimensions, audit in (
        ('orbbec-gemini-2', 'lidar', 'Gemini 2', 'gemini_2', 'gemini_2',
         'https://www.orbbec.com/products/stereo-vision-camera/gemini-2/',
         '90 x 25 x 30',
         'Hold: source W/H/D envelope is 89.4268/25.0247/30.1547 mm. Optical-frame meshes '
         'include duplicate lens-like bodies and separate four-triangle open fragments; RGB frame '
         'and optical-frame orientation differs. These require geometric interpretation before release.'),
        ('orbbec-gemini-2-l', 'lidar', 'Gemini 2 L', 'gemini_2_L', 'gemini_2_L',
         'https://www.orbbec.com/products/stereo-vision-camera/gemini-2l/',
         '124 x 29 x 26 (plus/minus 0.5)',
         'Hold: source W/H/D envelope is 124.0000/31.4900/27.6779 mm, exceeding the maker '
         'height/depth despite a 124/29/26 mm housing mesh. Optical meshes include open fragments '
         'and heavily disconnected faces; the IMU mesh mixes a cuboid with open planes. No mesh omitted.'),
        ('orbbec-gemini-335', 'other-component', 'Gemini 335', 'gemini_335', 'gemini_335_336',
         'https://www.orbbec.com/products/stereo-vision-camera/gemini-335/',
         '90 x 25 x 30',
         'Hold: upstream camera_left_ir_frame visual origin is -25 0 0 metres, producing '
         '25010.6000 mm assembly depth. Housing alone is about 89.4598/25.0247/30.0000 mm W/H/D. '
         'Do not infer a millimetre correction or remove the physical-looking IR lens mesh.'),
        ('orbbec-gemini-336', 'lidar', 'Gemini 336', 'gemini_336', 'gemini_335_336',
         'https://www.orbbec.com/products/stereo-vision-camera/gemini-336/',
         '90 x 25 x 30.7',
         'Hold: shared source camera_left_ir_frame visual origin is -25 0 0 metres, producing '
         '25010.6000 mm assembly depth. Shared housing depth is 30.0000 mm versus this variant '
         '30.7 mm maker specification. No transform or variant correction inferred.'),
        ('orbbec-gemini-335l', 'other-component', 'Gemini 335L', 'gemini_335_L', 'gemini_335_L_336_L',
         'https://www.orbbec.com/products/stereo-vision-camera/gemini-335l/',
         '124 x 29 x 27',
         'Hold: source W/H/D envelope is 124.0223/29.0312/32.4400 mm, while housing depth is '
         '27.0000 mm. Lens/IMU meshes contain separate four-triangle open fragments that extend '
         'the envelope. Mixed physical and possible annotation geometry cannot be deleted by link name.'),
        ('orbbec-gemini-336l', 'lidar', 'Gemini 336L', 'gemini_336_L', 'gemini_335_L_336_L',
         'https://www.orbbec.com/products/stereo-vision-camera/gemini-336l/',
         '124 x 29 x 27.7',
         'Hold: source W/H/D envelope is 124.0223/29.0312/32.4400 mm and includes open planar '
         'fragments mixed with lens/IMU meshes. Shared housing depth is 27.0000 mm versus this '
         'variant 27.7 mm maker specification. No geometry deletion or rescaling inferred.'),
        ('orbbec-gemini-335le', 'other-component', 'Gemini 335Le', 'gemini_335_Le', 'gemini_335_Le',
         'https://www.orbbec.com/gemini-335le/',
         '124 x 29 x 50',
         'Hold: source W/H/D envelope 124.0221/29.0349/50.0002 mm agrees closely with maker '
         'dimensions, but optical meshes mix lens solids with zero-thickness two-triangle planes. '
         'The IMU-named mesh contains a full-width housing section; do not remove it as a marker. '
         'Overlapping housing/frame geometry needs interpretation before release.'),
        ('orbbec-gemini-335lg', 'other-component', 'Gemini 335Lg', 'gemini_335_Lg', 'gemini_335_Lg',
         'https://www.orbbec.com/gemini-335lg/',
         '124 x 29 x 36',
         'Hold: source W/H/D envelope 124.0223/29.0289/36.0001 mm agrees closely with maker '
         'dimensions. Source retains duplicated optical-frame lens geometry and an IMU mesh mixing '
         'a cuboid, four open triangles and a small disconnected fragment; no whole frame is safe '
         'to omit based on its name. CAD materials are not verified physical finishes.'),
    )],
    *[dict(gri=f'intel-realsense-{model}', cat='other-component',
           src='git:https://github.com/realsenseai/realsense-ros@960306819f45006ca3f903aa046bed32c509679a:'
               f'realsense2_description/urdf/test_{model}_camera.urdf.xacro',
           variant=f'RealSense {model.upper()} — exterior camera model, no articulation',
           author='Intel / RealSense', origin='maker',
           opts=dict(xacro_args={'add_plug': 'false'}),
           ref_pages=[f'https://www.intelrealsense.com/depth-camera-{model}/'],
           limits=(dict(en='Official exterior camera geometry. No moving joints, internal electronics or optical performance are represented.',
                         zh='官方相机外观几何模型，不展示运动关节、内部电子元件或光学性能。'),
                    *([dict(en='The manufacturer mesh is a simplified shell: the front face omits the visible lenses and optical-window details.',
                            zh='制造商网格为简化外壳：正面省略了可见镜头及光学窗口细节。')]
                      if model in ('d405', 'd415') else [])))
      for model in ('d405', 'd415', 'd435', 'd455')],
    dict(gri='pollen-robotics-reachy-2', cat='mobile-manipulator',
         src='git:https://github.com/pollen-robotics/reachy2_mujoco@f6d8284e812d3b96b557e2e844d55bd09d6e3ee6:'
             'reachy2_mujoco/description/modified_urdf/reachy2.urdf',
         variant='Reachy 2 — Pollen Robotics simulation model',
         author='Pollen Robotics', origin='maker',
         ref_pages=['https://www.pollen-robotics.com/reachy/']),
    dict(gri='intel-realsense-d435i', cat='other-component',
         src='menagerie:realsense_d435i/d435i.xml',
         variant='RealSense D435i — exterior camera model, no articulation',
         author='Intel / Binit Shah / Google DeepMind', origin='lab',
          ref_pages=['https://www.realsenseai.com/products/depth-camera-d435i/'],
          ref_images=[dict(url='https://www.realsenseai.com/wp-content/uploads/2025/07/D435i.png',
                           page='https://www.realsenseai.com/products/depth-camera-d435i/',
                           note='Product image embedded in the manufacturer page titled D435i, which describes the D435 camera with an added IMU.')],
         limits=(dict(en='Exterior camera model derived from Intel RealSense geometry. No moving joints, internal electronics or optical performance are represented.',
                      zh='基于Intel RealSense几何文件的相机外观模型，不展示运动关节、内部电子元件或光学性能。'),),
         claims=['Menagerie realsense_d435i/README.md identifies the D435i and describes derivation from IntelRealSense/realsense-ros. '
                 'The package LICENSE is Apache-2.0 with Copyright 2023 Intel Corporation. '
                 'The MJCF contains one camera body with visual meshes and no joints.']),
    # Review-only candidate: historical/current EVE association requires independent judgment.
    # community denotes the preservation repository, not the original geometry authors.
    dict(gri='1x-eve', cat='humanoid',
         src='git:https://github.com/robot-descriptions/halodi-robot-models@5d1d5eb3c15c9979f94b9611142158b9d80127ba:'
             'eve_r3_description/urdf/eve_r3.urdf',
          variant='Historical EVE R3 — Halodi, qb hands (source revision May 2022)',
         author='Halodi Robotics AS / Jesper Smith; qbrobotics hands; preserved by robot-descriptions',
         origin='community', license='Apache-2.0 AND BSD-3-Clause',
         license_file=['License.md', 'eve_r3_description/License.md',
                       'eve_r3_description/urdf.in/eve_r3.in.urdf', 'qb_hand_description/License.md'],
          opts=dict(mesh_colours=True, parts={r'^(base|ankle_y_link)$': 'base',
                                             r'^[lr]_wheel$': 'wheel'}),
         ref_pages=['https://web.archive.org/web/20221123152855/https://www.halodi.com/eve',
                    'https://web.archive.org/web/20240918041240/https://www.1x.tech/androids/eve'],
         ref_images=[
             dict(url='https://images.squarespace-cdn.com/content/v1/63567d738cbd8e3dbc0321da/'
                      'dd568985-b4f8-486b-a8e6-25c977e827d6/eve3.png',
                  page='https://web.archive.org/web/20221123152855/https://www.halodi.com/eve',
                  note='Historical reference: maker evolution page labels this image "Eve (2019)". '
                       'Exposed shells and anthropomorphic hands; the geometry-era attribution is a visual inference.'),
             dict(url='https://images.squarespace-cdn.com/content/v1/63567d738cbd8e3dbc0321da/'
                      '9d38e204-cd7d-453d-ba9d-d52e7742810b/Eve2-21.png',
                  page='https://web.archive.org/web/20221123152855/https://www.halodi.com/eve',
                  note='Later comparison, NOT this model: maker labels this image "Eve (2022)". '
                       'Fabric covers and two-finger Robotiq grippers resemble the current listing photograph.'),
             dict(url='https://ajwvkxclddofaxvanhmj.supabase.co/storage/v1/object/public/media/robots/1x-eve.png?v=1795996464',
                  page='https://www.1x.tech/press',
                  note='Current listing photo from the 1X press kit, EVE-Industrial_Full.jpeg. '
                       'Later covered industrial configuration; NOT an exact appearance reference for this historical model.')],
         limits=(
              dict(en='Historical configuration: exposed-shell EVE R3 with qb anthropomorphic hands, NOT the later '
                      'fabric-covered industrial EVE with two-finger grippers pictured in this listing.',
                   zh='历史配置：采用外露分段外壳和qb仿人手的EVE R3，并非本页照片中采用织物覆盖和双指夹爪的后期工业版EVE。'),
             dict(en='The source geometry is 182.7 cm tall at zero pose, versus the listing specification of 188 cm; '
                     'no forced scaling was applied. The URDF inertial mass sum (80.61 kg) is simulation data, '
                     'not a hardware weight specification or a payload claim.',
                  zh='源几何模型零位姿高度为182.7厘米，本页规格为188厘米；未强制缩放。URDF惯性质量总和80.61千克仅为仿真数据，'
                     '不代表实机重量规格，也不构成负载能力声明。'),
             dict(en='The source contains 21 revolute, two continuous and 72 fixed joints. All 66 finger mimic '
                     'declarations and both synergy drivers are on fixed joints: fingers remain static; no extra '
                     'finger articulation or hand capability has been invented.',
                  zh='源文件包含21个旋转关节、2个连续关节和72个固定关节。66个手指联动声明及两个协同驱动均属于固定关节；'
                     '手指保持静态，未添加额外手指运动或虚构手部能力。'),
             dict(en='Halodi-authored files are preserved in the community robot-descriptions archive, not a currently '
                     'maintained maker repository. "2019-era" is inferred from the maker image labeled Eve (2019); '
                     'the pinned source commit is dated 18 May 2022, not a claim that the geometry was released in 2022.',
                  zh='Halodi编写的文件由社区robot-descriptions存档保存，并非厂商当前维护的仓库。“2019年时期”根据厂商标注Eve (2019)'
                     '的图片推断；固定源提交日期为2022年5月18日，并不表示该几何模型于2022年发布。'),
             dict(en='Source mesh materials are reduced to display colors; face graphics and texture detail are not '
                     'reproduced faithfully. Halodi geometry retains Apache-2.0 and qb hand assets retain BSD-3-Clause.',
                  zh='源网格材质简化为显示颜色，面部图案和纹理细节无法忠实再现。Halodi几何保留Apache-2.0许可，qb手部资产保留BSD-3-Clause许可。')),
         claims=[
             'Pinned repository Readme.md: "Available models" / "Eve R3" and "The Halodi Robot Models are licensed '
             'under the Apache License, Version 2.0." eve_r3_description/urdf.in/eve_r3.in.urdf preserves '
             '"Copyright 2019 Halodi Robotics AS" and author Jesper Smith. qb_hand_description/License.md is the '
             'full BSD 3-Clause text with "Copyright (c) 2016-2018, qbrobotics®". Both full licenses ship unchanged.',
             'https://web.archive.org/web/20221123152855/https://www.halodi.com/eve labels its timeline '
             '"The evolution of eve", including "Eve (2019)" and "Eve (2022)"; specifications quote "Height: 182cm", '
             '"Weight: 86kg", "23 Degrees of Freedom (DoF)" and "Lifts 8kg per arm". This establishes maker '
             'lineage, not exact equivalence to the current industrial configuration.',
             'https://web.archive.org/web/20240918041240/https://www.1x.tech/androids/eve quotes '
             '"6 foot 2 inches", "192 pounds" and "33 pound carry capacity"; these are the current listing sources. '
             'Per-arm historical payload and total carry capacity are not equivalent measures.',
             'Parsed source: 96 links, 95 joints (21 revolute, 2 continuous, 72 fixed); 66 mimic elements all on '
             'fixed joints and both qbhand_*_synergy_joint drivers fixed. 108 mesh references resolve to 25 OBJ '
             '(16 Halodi, 9 qb), 25 MTL and 32 PNG files with no missing dependency. Zero-pose raw XYZ extents '
             'are 0.632411 x 0.609636 x 1.827187 m. Independent reviewers must decide listing association.']),
    # --- MuJoCo Menagerie (the original 20) ---
    dict(gri='unitree-g1', cat='humanoid', src='menagerie:unitree_g1/g1_with_hands.xml', variant='G1 29-DoF with 3-finger hands', author=MJ, origin='lab',
         options=['dex3-1', 'waist-3dof', 'wrist-2dof'], limits=G1_VISOR),  # robot_options keys this geometry shows
    dict(gri='unitree-h1', cat='humanoid', src='menagerie:unitree_h1/h1.xml', variant='H1', author=MJ, origin='lab'),
    dict(gri='apptronik-apollo', cat='humanoid', src='menagerie:apptronik_apollo/apptronik_apollo.xml', variant='Apollo', author='Apptronik / Google DeepMind', origin='lab',
         opts={'max_error': 0.005}),  # keeps the thin rod on the torso from collapsing into a needle and stays under the 250k-face budget
    dict(gri='booster-t1', cat='humanoid', src='menagerie:booster_t1/t1.xml', variant='T1', author='Booster Robotics / Google DeepMind', origin='lab',
         opts=dict(parts={r'^(left|right)_hand_link$': 'arm'})),  # forearm link with a rounded end, no hand (visual review)
    dict(gri='fourier-n1', cat='humanoid', src='menagerie:fourier_n1/n1.xml', variant='N1', author='Fourier / Google DeepMind', origin='lab',
         opts=dict(split=[dict(body='torso_link', name='head shell', part='head', above=0.055)])),  # head shell is inside the torso mesh
    # The EDU depth camera, the foot-end force sensors and the hand-held controller (standard on X and EDU) are not in the
    # model: the configurator names them under the 3D view.
    dict(gri='unitree-go2', cat='quadruped', src='menagerie:unitree_go2/go2.xml', variant='Go2', author=MJ, origin='lab',
         not_shown=['controller', 'depth-camera', 'foot-force']),
    dict(gri='boston-dynamics-spot', cat='quadruped', src='menagerie:boston_dynamics_spot/spot.xml', variant='Spot (no arm)', author=MJ, origin='lab'),
    dict(gri='anybotics-anymal', cat='quadruped', src='menagerie:anybotics_anymal_c/anymal_c.xml', variant='ANYmal C', author='ANYbotics / Google DeepMind', origin='lab'),
    dict(gri='universal-robots-ur5e', cat='cobot', src='menagerie:universal_robots_ur5e/ur5e.xml', variant='UR5e', author=MJ, origin='lab'),
    dict(gri='universal-robots-ur10e', cat='cobot', src='menagerie:universal_robots_ur10e/ur10e.xml', variant='UR10e', author=MJ, origin='lab'),
    dict(gri='fanuc-crx-5ia', cat='cobot', src='menagerie:fanuc_crx5ia/crx5ia.xml', variant='CRX-5iA', author=MJ, origin='lab'),
    dict(gri='kuka-lbr-iiwa-14-r820', cat='cobot', src='menagerie:kuka_iiwa_14/iiwa14.xml', variant='LBR iiwa 14 R820', author=MJ, origin='lab'),
    dict(gri='ufactory-xarm-7', cat='cobot', src='menagerie:ufactory_xarm7/xarm7.xml', variant='xArm 7 with gripper', author=MJ, origin='lab'),
    dict(gri='ufactory-lite-6', cat='cobot', src='menagerie:ufactory_lite6/lite6.xml', variant='Lite 6', author=MJ, origin='lab'),
    dict(gri='flexiv-rizon-4', cat='cobot', src='menagerie:flexiv_rizon4/flexiv_rizon4.xml', variant='Rizon 4', author='Flexiv / Google DeepMind', origin='lab'),
    dict(gri='kinova-gen3', cat='cobot', src='menagerie:kinova_gen3/gen3.xml', variant='Gen3 7-DoF with the vision module', author=MJ, origin='lab',
         options=['edition:gen3-7dof', 'vision-module'],  # Menagerie's file uses the bracelet with vision module
         claims=[GEN3_INTERFACE],
         ref_images=[dict(url='https://raw.githubusercontent.com/Kinovarobotics/ros2_kortex/b2aa46b29ae8fadd5b293c57e3500925c61eb8e8/doc/resources/kinova-gen3-7dof-robotiq-2f-85.jpg',
                          page='https://github.com/Kinovarobotics/ros2_kortex',
                          note="photo from Kinova's own ros2_kortex README: Gen3 7DoF with the vision module and a Robotiq 2F-85 gripper "
                               "(the gripper is an accessory, not part of the arm)")]),  # kinovarobotics.com renders its product pages with JavaScript
    # Kinova Gen3 configurator bodies, from Kinova's ros2_kortex gen3.xacro (dof, vision and gripper arguments). Kinova's
    # Gen3 FAQ: "You can have either six or seven degrees of freedom, ... and a wrist with or without an integrated vision
    # module" and "Kinova officially supports the Robotiq 2F-85 and 2F-140 grippers". The gripper files come from Robotiq's
    # own robotiq_description. Pose: Kinova's MoveIt "Home" state (the Menagerie base uses the same home keyframe).
    *[dict(gri='kinova-gen3', asset='kinova-gen3-' + '-'.join([f'{d}dof'] + (['vision'] if v else []) + ([g.replace('robotiq_', '').replace('_', '-')] if g else [])),
           cat='cobot', src='rd:gen3_description', author='Kinova (ros2_kortex)', origin='maker',
           variant=f'Gen3 {d}-DoF' + (' with the vision module' if v else ' without vision module')
                   + (f", Robotiq {g[8:].upper().replace('_', '-')} gripper" if g else '') + ' (Kinova model file gen3.xacro)',
           options=[f'edition:gen3-{d}dof'] + (['vision-module'] if v else []) + ([g.replace('_', '-')] if g else []),
           ref_images=[dict(url='https://raw.githubusercontent.com/Kinovarobotics/ros2_kortex/b2aa46b29ae8fadd5b293c57e3500925c61eb8e8/doc/resources/kinova-gen3-7dof-robotiq-2f-85.jpg',
                            page='https://github.com/Kinovarobotics/ros2_kortex',
                            note="photo from Kinova's own ros2_kortex README: Gen3 7DoF with the vision module and a Robotiq 2F-85 gripper")],
           ref_pages=['https://www.kinovarobotics.com/product/gen3-robots'], claims=[GEN3_INTERFACE],
           opts=dict(xacro_args={'dof': str(d), 'vision': 'true' if v else 'false', 'gripper': g},
                     cfg=GEN3_HOME[d], packages=ROBOTIQ_PKG,
                     parts={r'^robotiq': 'gripper', r'^spherical_wrist_\d_link$': 'wrist', r'^bracelet_link$': 'flange'}))
      for d in (6, 7) for v in (False, True) for g in ('', 'robotiq_2f_85', 'robotiq_2f_140') if not (d == 7 and v and not g)],
    dict(gri='unitree-z1', cat='cobot', src='menagerie:unitree_z1/z1.xml', variant='Z1', author=MJ, origin='lab'),
    dict(gri='hello-robot-stretch-3', cat='mobile-manipulator', src='menagerie:hello_robot_stretch_3/stretch.xml', variant='Stretch 3', author='Hello Robot / Google DeepMind', origin='lab'),
    dict(gri='pal-robotics-tiago', cat='mobile-manipulator', src='menagerie:pal_tiago/tiago.xml', variant='TIAGo', author='PAL Robotics / Google DeepMind', origin='lab'),
    dict(gri='shadow-robot-shadow-dexterous-hand', cat='dexterous-hand', src='menagerie:shadow_hand/right_hand.xml', variant='Shadow Dexterous Hand (right)', author=MJ, origin='lab', opts=dict(upright=True)),

    # --- MuJoCo Menagerie, added with the universal pipeline ---
    dict(gri='shadow-robot-dex-ee', cat='dexterous-hand', src='menagerie:shadow_dexee/shadow_dexee.xml', variant='DEX-EE', author='Shadow Robot / Google DeepMind', origin='lab', opts=dict(upright=True),
         ref_pages=['https://shadowrobot.com/dex-ee_series/']),  # the maker's DEX-EE page (home page shows the five-finger hand)
    dict(gri='franka-robotics-franka-research-3', cat='cobot', src='menagerie:franka_fr3/fr3.xml', variant='FR3', author='Franka Robotics / Google DeepMind', origin='lab',
         limits=(FR3_REV,)),
    # FR3 with Franka's own end effectors, from Franka's franka_description at the same arm revision as Menagerie's FR3
    # (Menagerie converted fr3 from it). Configurator assemblies; the arm meshes store linear colours (Blender 3.6),
    # the end-effector meshes display values, so only the arm links are converted.
    *[dict(gri='franka-robotics-franka-research-3', asset=f'franka-robotics-franka-research-3-{k}', cat='cobot',
           src=FRANKA + 'robots/fr3/fr3.urdf.xacro', variant=f'FR3 with the {name} (Franka model file fr3, end effector "{k.replace("-", "_")}")',
           author='Franka Robotics (franka_description)', origin='maker', options=[k], limits=(FR3_REV,),
           ref_pages=['https://franka.de/accessories', 'https://franka.de/franka-research-3'],
           opts=dict(xacro_args={'robot_type': 'fr3', 'hand': 'true', 'ee_id': k.replace('-', '_')}, cfg=FR3_HOME,
                     colours_linear=r'^fr3_link\d$',  # part groups as in Menagerie's FR3, so the swap keeps the labels
                     parts={r'^fr3_link[1-4]$': 'arm', r'^fr3_link[56]$': 'wrist', r'^fr3_link7$': 'flange',
                            r'^fr3_(hand|leftfinger|rightfinger|cobot_pump)': 'gripper'}))
      for k, name in (('franka-hand', 'Franka Hand'), ('cobot-pump', 'Cobot Pump'))],

    # --- Maker-published descriptions (robot_descriptions.py index) ---
    dict(gri='unitree-b2', cat='quadruped', src='rd:b2_description', variant='B2 (standing pose)', author='Unitree Robotics (unitree_ros)', origin='maker',
         opts=dict(cfg={f'{l}_{j}_joint': v for l in ('FL', 'FR', 'RL', 'RR') for j, v in (('thigh', 0.8), ('calf', -1.5))})),
    dict(gri='ufactory-xarm-5', cat='cobot', src='rd:xarm6_description', variant='xArm 5 (xarm_device with dof=5)', author='UFACTORY (xarm_ros2)', origin='maker',
         opts=dict(xacro_args={'robot_type': 'xarm', 'dof': '5'}),
         limits=(dict(en="The arm is shown without its control box. The wrist connector is simplified; the socket detail is omitted.",
                      zh="模型仅展示机械臂，不含控制箱。腕部接头经过简化，未展示插座细节。"),),
         photo_resolution=[dict(part='Wrist connector and ports', kind='c', note='The supplied wrist mesh simplifies the socket, as disclosed.'),
                           dict(part='Control box', kind='c', note='The separate controller is not included in the arm file, as disclosed.')],
         ref_images=[dict(page='https://www.ufactory.cc/products/ufactory-xarm-series',
                          url='https://www.ufactory.cc/upfiles/products/0928fc4b890f27a6.webp',
                          note='Manufacturer image labelled UFACTORY xArm 5 on the xArm series page.')],
         ref_pages=['https://www.shop.ufactory.cc/products/xarm-5']),
    # Use the arm macro to select the correct tool generation, then detach at the fixed mount.
    *[dict(gri='ufactory-'+slug, cat='dexterous-hand', src='rd:xarm6_description',
           variant=name, author='UFACTORY (xarm_ros2)', origin='maker',
           opts=dict(tool_root=root, xacro_args={flag: 'true', **args}, motion='(?!)',
                     parts={r'.*(finger|knuckle).*': 'fingers', r'.*gripper.*': 'gripper'},
                     **options),
           photo_resolution=[dict(part=p, kind='c', note=en) for p in omissions],
           limits=(dict(en='Static tool only. The host arm, external cables and hoses are not shown. The pose does not indicate working stroke.',
                        zh='仅展示静态末端工具，不含机械臂、外接线缆和气管。图示姿态不代表工作行程。'), dict(en=en, zh=zh)))
      for slug, name, root, flag, args, options, omissions, en, zh in (
          ('g2-gripper', 'Gripper G2', 'xarm_gripper_base_link', 'add_gripper', dict(gripper_version='G2'),
           dict(export_speck=dict(body='xarm_gripper_base_link', centre_m=[-.249856, .473153, .099976], faces=300),
                part_colours={'finger': [.38, .39, .41, 1], 'knuckle': [.26, .27, .29, 1]}),
           ('Finger pads',), 'Fingers and linkages use grey finishes for clarity. The lighter pad faces are not separately coloured.',
           '为便于辨认，夹指和连杆采用灰色。浅色指垫表面未单独着色。'),
          ('bio-gripper', 'BIO Gripper G2', 'bio_gripper_base_link', 'add_bio_gripper', dict(gripper_version='G2'),
           dict(cfg={'right_finger_joint': .025}, part_colours={'finger': [.59, .60, .62, 1]}),
           ('Top metal strip', 'Side port'), 'The supplied model omits the metal strip on top of the housing and the round side port. Finger finishes are simplified.',
           '原厂模型未包含外壳顶部的金属条和侧面圆形接口。夹指表面颜色已简化。'),
          ('gripper-lite', 'Gripper Lite', 'uflite_gripper_link', 'add_gripper', dict(robot_type='lite'),
           dict(part_colours={'finger': [.23, .24, .26, 1]}), (), 'Finger colour is approximate.', '夹指颜色为近似效果。'),
          ('vacuum-gripper-lite', 'Vacuum Gripper Lite', 'uflite_vacuum_gripper_link', 'add_vacuum_gripper',
           dict(robot_type='lite'), {}, ('Top recess and fasteners',),
           'The two screw heads in the top recess are omitted. The suction cup is shown opaque.',
           '顶部凹槽中的两颗螺钉头未建模。吸盘以不透明形式显示。'))],
    dict(gri='ufactory-xarm-6', cat='cobot', src='rd:xarm6_description', variant='xArm 6', author='UFACTORY (xarm_ros2)', origin='maker',
         limits=(XARM_BOX,)),
    # Configurator assemblies: UFACTORY's xArm page lists Gripper G2, BIO Gripper G2 and the Vacuum
    # Gripper as official accessories, and xarm_ros2 draws each of them on the arm (xacro arguments
    # add_gripper / add_bio_gripper / add_vacuum_gripper, gripper_version G2).
    *[dict(gri='ufactory-xarm-6', asset=f'ufactory-xarm-6-{k}', cat='cobot', src='rd:xarm6_description',
           variant=f'xArm 6 with the {name} (UFACTORY model files, xacro argument {arg})',
           author='UFACTORY (xarm_ros2)', origin='maker', options=[k], limits=(XARM_BOX,),
           ref_pages=['https://www.ufactory.cc/products/ufactory-xarm-series'],
           opts=dict(xacro_args={arg: 'true', **extra},
                     parts={r'^link[45]$': 'wrist', r'^link6$': 'flange'}))  # same groups as the bare arm
      for k, name, arg, extra in (('gripper-g2', 'Gripper G2', 'add_gripper', {'gripper_version': 'G2'}),
                                  ('bio-gripper-g2', 'BIO Gripper G2', 'add_bio_gripper', {'gripper_version': 'G2'}),
                                  ('vacuum-gripper', 'Vacuum Gripper', 'add_vacuum_gripper', {}))],
    dict(gri='ufactory-850', cat='cobot', src='rd:xarm6_description', variant='UFACTORY 850', author='UFACTORY (xarm_ros2)', origin='maker',
         opts=dict(xacro_args={'robot_type': 'uf850', 'dof': '6'}), ref_pages=['https://www.ufactory.cc/products/ufactory-850']),
    dict(gri='flexiv-rizon-10', cat='cobot', src='rd:rizon10_description', variant='Rizon 10', author='Flexiv (flexiv_description)', origin='maker',
         opts=dict(cfg=dict(joint4=1.57))),  # same home pose as Menagerie Rizon 4
    # Flexiv sells these as "Rizon 4 + F/T Sensor" / "Rizon 10 + F/T Sensor" (21 / 39 kg vs 20 / 38 kg);
    # its description calls them Rizon4s / Rizon10s and only the flange link (link7) differs:
    # 43 mm longer, which is exactly the extra reach Flexiv publishes for the F/T versions.
    dict(gri='flexiv-rizon-4-f-t-sensor', cat='cobot', src=FLEXIV + 'urdf/flexiv.urdf.xacro',
         variant='Rizon 4 + F/T Sensor (model files "Rizon4s", flange 43 mm longer than on Rizon 4)',
         author='Flexiv (flexiv_description)', origin='maker',
         claims=[FT_CLAIM.format(n=4, z='0.124', r='876 mm', rs='919 mm'), FT_PAGE],
         opts=dict(xacro_args={'robot_type': 'Rizon4s'}, cfg=dict(joint4=1.57))),
    dict(gri='flexiv-rizon-10-f-t-sensor', cat='cobot', src=FLEXIV + 'urdf/flexiv.urdf.xacro',
         variant='Rizon 10 + F/T Sensor (model files "Rizon10s", flange 43 mm longer than on Rizon 10)',
         author='Flexiv (flexiv_description)', origin='maker',
         # the listing's own photo was the Flexiv controller box (rejected 29 Nov 2026); the arm is the Rizon 10
         ref_images=[dict(url='https://oss-flexiv-web-com.flexiv.com/image/index/rizon.png?x-oss-process=image/resize,w_2000,limit_0/format,jpg/interlace,1/quality,Q_90',
                          page='https://www.flexiv.com', note='Rizon arm product shot on the Flexiv home page; the F/T Sensor version differs only at the flange')],
         claims=[FT_CLAIM.format(n=10, z='0.124', r='941 mm', rs='984 mm'), FT_PAGE],
         opts=dict(xacro_args={'robot_type': 'Rizon10s'}, cfg=dict(joint4=1.57))),
    # Kinova's product page draws its pictures with scripts; its technical sheet (PDF) has the
    # product photo the independent visual reviewer needs (no Gen3 lite reference before, 30 Nov 2026).
    dict(gri='kinova-gen3-lite', cat='cobot', src='rd:gen3_lite_description', variant='Gen3 lite with 2-finger gripper', author='Kinova (ros2_kortex)', origin='maker',
         ref_images=[dict(pdf='https://www.kinovarobotics.com/uploads/Kinova_Onepager_Gen3-Lite_2024_EN_2024-07-11-171759_yykn.pdf',
                          page='https://www.kinovarobotics.com/product/gen3-lite-robots',
                          note="product photo from Kinova's Gen3 lite technical sheet (2024), with its standard 2-finger gripper")]),
    # Link 6: Kinova's ros2_link6 (README: 'This repository is licensed under the Apache License, Version 2.0';
    # link6_description/package.xml Apache-2.0, while link6_description/LICENSE holds an untitled BSD 3-clause text):
    # both notices ship. Pose: config/initial_positions.yaml of the description (joint_3 1.57).
    dict(gri='kinova-link-6', cat='cobot', src='git:https://github.com/Kinovarobotics/ros2_link6@be13f6ddffd9898eb24675e993b406d628820aa0:link6_description/urdf/link6.urdf.xacro',
         variant='Link 6 (Kinova model file link6.urdf.xacro, no gripper)', author='Kinova (ros2_link6)', origin='maker',
         license_file=['LICENSE', 'link6_description/LICENSE'], opts=dict(cfg={'joint_3': 1.57}),
         ref_images=[dict(url='https://raw.githubusercontent.com/Kinovarobotics/ros2_link6/be13f6ddffd9898eb24675e993b406d628820aa0/doc/resources/KINOVA_Link6.jpg',
                          page='https://github.com/Kinovarobotics/ros2_link6', note="Kinova's Link 6 photo in its ros2_link6 README")],
         ref_pages=['https://www.kinovarobotics.com/product/link-6']),
    dict(gri='psyonic-ability-hand', cat='dexterous-hand', src='rd:ability_hand_mj_description', variant='Ability Hand', author='PSYONIC (ability-hand-api)', origin='maker', opts=dict(upright=True)),
    dict(gri='universal-robots-ur3e', cat='cobot', src='rd:ur3e_description', variant='UR3e', author='Universal Robots (ROS2 description)', origin='maker', opts=dict(cfg=UR_HOME)),
    dict(gri='universal-robots-ur16e', cat='cobot', src='rd:ur16e_description', variant='UR16e', author='Universal Robots (ROS2 description)', origin='maker', opts=dict(cfg=UR_HOME)),
    # UR's own description reuses the UR5e / UR10e meshes for these (config/<type>/visual_parameters.yaml)
    dict(gri='universal-robots-ur7e', cat='cobot', src='rd:ur7e_description', variant='UR7e', author='Universal Robots (ROS2 description)', origin='maker', opts=dict(cfg=UR_HOME)),
    dict(gri='universal-robots-ur12e', cat='cobot', src='rd:ur12e_description', variant='UR12e', author='Universal Robots (ROS2 description)', origin='maker', opts=dict(cfg=UR_HOME)),

    # --- Community descriptions (third-party conversions; flagged as such) ---
    dict(gri='kuka-lbr-iiwa-7-r800', cat='cobot', src='rd:iiwa7_description', variant='LBR iiwa 7 R800', author='facebookresearch/differentiable-robot-model', origin='community',
         opts=dict(cfg=dict(iiwa_joint_2=0.785398, iiwa_joint_4=-1.5708))),  # Menagerie iiwa 14 'home' pose
    dict(gri='abb-robotics-dual-arm-yumi-irb-14000', cat='cobot', src='rd:yumi_description', variant='YuMi IRB 14000 (dual arm)', author='ankurhanda/robot-assets', origin='community'),
]

# --- Official maker repositories (cloned at a pinned commit) ---
UROS = 'git:https://github.com/unitreerobotics/unitree_ros@ed3803887b2690d445b534084df0c50d7507d76a:robots/'
UMJ = 'git:https://github.com/unitreerobotics/unitree_mujoco@1eb6642e3f3fdfb7fb13a9794fd6a2dd93ea0e7d:unitree_robots/'
DEEP = 'git:https://github.com/DeepRoboticsLab/deep_robotics_model@d1a3900e7faf7eda9e28f20715b42e871dbfd295:'
BOOSTER = 'git:https://github.com/BoosterRobotics/booster_assets@12a97516f57469078707afb587a5f84c1cb110d1:robots/'
AGIBOT = 'git:https://github.com/AgibotTech/agibot_x2_urdf@575cc6b988f976c23550e0db85aa1e5475d3652d:'
AGIBOT_A3 = 'git:https://github.com/AgibotTech/A3-A3U-robot-model@4a7d69bd5d09a1d4f92e3954dcd60bfbb98d2a77:'
AGIBOT_G2 = 'git:https://github.com/AgibotTech/genie_sim_robot_model@fb6de335f6a293605204a17608cf0b22b1fef6de:'
A3_REV = dict(en='AgiBot publishes model files for four A3 body versions (T2.0, T2.5, T3.0 and P1.0); this model uses the latest, P1.0, '
                 'which may differ in details from the robot you receive.',
              zh='智元发布了A3四个机身版本（T2.0、T2.5、T3.0与P1.0）的模型文件；此模型采用最新的P1.0版本，细节可能与实际交付的机器人有所不同。')
X2_ARMS = {'left_shoulder_roll_joint': 0.12, 'right_shoulder_roll_joint': -0.12}
LINKER = 'git:https://github.com/linker-bot/linkerhand-urdf@49f26021b0a91ff5c33150df22970c07bb548672:'
LINKER_SIM = 'git:https://github.com/linker-bot/linker-sim-assets@a2fe2a7918392664b3459e15a5f755789ae8d1af:'  # tag v1.0.0
DOOSAN = 'git:https://github.com/DoosanRobotics/doosan-robot2@243af5d1a071f030818bbcd6e9e5ee23d9edacae:dsr_description2/urdf/'
TM = 'git:https://github.com/TechmanRobotInc/tmr_ros2@c40bfc0d296337311f311c837861fd6318b00407:tm_description/urdf/'
DOBOT = 'git:https://github.com/Dobot-Arm/DOBOT_6Axis_ROS2_V4@7807ef8fb31e8f86a76cd474a4a9cddffef6eca9:dobot_rviz/urdf/'
FANUC_ALL = 'git:https://github.com/FANUC-CORPORATION/fanuc_description@fb40c9803a826ba68c7c8e28ba904a25efa7fcd2:'
FANUC_DETAILS = {
    'm-710id-50m': ('Main-arm access cover',
                    'The circular access cover on the main arm is not shown.',
                    '模型未展示主臂上的圆形检修盖。'),
    'm-800-60-20b': ('Connectors and external cabling',
                    'The shoulder and elbow motors are shown without most external cable bundles and connectors.',
                    '肩部和肘部电机的大部分外部线束及接头未展示。'),
    'r-1000ia-80f': ('connectors and ports',
                     'The elbow panel shows two connectors rather than the three in the product photo.',
                     '模型肘部面板显示两个接头，产品照片中为三个。'),
    'r-2000-125f-31e': ('Curved main arm',
                        'The two oval openings on the side of the main arm are not shown.',
                        '模型未展示主臂侧面的两个椭圆形开口。'),
    'r-2000id-100fh': ('Lower pivot cable and connectors',
                       'The cable loop at the lower pivot is shortened and connector details are simplified.',
                       '下部转轴处的线缆环已缩短，接头细节已简化。'),
    'r-2000id-210fh': ('Connectors and cable bundles',
                       'The cable bundles and connectors at the upper and lower joints and base are simplified or omitted.',
                       '上下关节和底座处的线束和接头已简化或省略。'),
}
FANUC = FANUC_ALL + 'fanuc_crx_description/robot/'
ROKAE = 'git:https://github.com/RokaeRobot/rokae_ros2@d6a508c38513d4c39b2f10f14275d0e26df7fb43:rokae_description/urdf/'
KUKA = 'git:https://github.com/kuka-ros/kuka_robot_descriptions@5ddbc41ce8726fd680bcc19562d78bcabfbdf96d:'
KUKA_REFS = {'kr-16-r2010-2': dict(ref_images=[dict(
    pdf='https://www.kuka.com/-/media/kuka-downloads/files/87f2706ce77c4318877932fb36f6002d/kr-cybertech-en.pdf?hash=072FC6BBC84B328D41F59E1B62A14B82&rev=625b256814e2452abb821395f7679076',
    pdf_page=1, page='https://www.kuka.com/en-us/products/robotics-systems/industrial-robots/kr-cybertech',
    note="photo from KUKA's KR CYBERTECH brochure (2024), which lists the KR 22 R1610-2, KR 20 R1810-2, KR 16 R2010-2, "
         "KR 16 R1610-2, KR 12 R1810-2 and KR 8 R2010-2; these types share one arm design and differ in reach")])}
CYBERDOG = 'git:https://github.com/MiRoboticsLab/cyberdog_simulator@da6383903b9591e15432284e9356d840fd334c66:cyberdog_robot/cyberdog_description/'
UBTECH = 'git:https://github.com/UBTECH-Robot/Walker_TienKung_URDF@6901312d8516fc0e7f0410ed6a55a6bd8bfbfa5e:'
LEJU = 'git:https://github.com/LejuRobotics/kuavo-ros-opensource@44e6b4b5be5cc194fd62c596524b2b90e52008d6:'
SHADOW = 'git:https://github.com/shadow-robot/sr_common@172c3d9c3715ee75eb10dfe4ee57e26a342b4529:'
SHADOW_SERIES = 'https://shadowrobot.com/dexterous-hand-series/'
REACHY = ('git:https://github.com/pollen-robotics/reachy_mini@a4e5fcac1ef000889386309bd4e23693f9366ba5:'
          'src/reachy_mini/descriptions/reachy_mini/')
LEJU_MANUAL = ('https://kuavo.lejurobot.com/manual/basic_usage/kuavo-ros-control/docs/1%E4%BA%A7%E5%93%81%E4%BB%8B%E7%BB%8D/'
               '%E4%BA%94%E4%BB%A3%E4%BA%A7%E5%93%81/KUAVO_5%20%E8%BF%9B%E9%98%B6%E7%89%88%E4%BA%A7%E5%93%81%E4%BB%8B%E7%BB%8D/')
LEJU_REV = dict(en='Leju publishes model files for several KUAVO 5 body revisions; this model uses revision 5.5 with the '
                   'two-finger grippers, which may differ in details from the robot you receive.',
                zh='乐聚发布了多个KUAVO 5机身版本的模型文件；此模型采用带二指夹爪的5.5版本，细节可能与实际交付的机器人有所不同。')
RAINBOW = 'git:https://github.com/RainbowRobotics/rbpodo_ros2@5e8294a985e7ce5e20e70564c2681130afc5f502:rbpodo_description/'
# rbpodo_description/robots/rb3_1200e_u/README.md (Rainbow's own note, "to be fixed")
RB3_1200_NOTE = (dict(en="Rainbow Robotics notes that its model places the second axis 169.2 mm above the base, 3.7 mm higher than the 165.5 mm in its drawing.",
                      zh='Rainbow Robotics 说明其模型中第二轴距底座 169.2 毫米，比图纸中的 165.5 毫米高 3.7 毫米。'),)
# Yaskawa's official ROS 2 support packages: no licence file, but the owner declares the licence in the README badges and
# in every *_support/package.xml (REP 149 licence tag), so `declared_license` writes those statements next to the text.
YASKAWA = 'git:https://github.com/Yaskawa-Global/motoman_ros2_support_packages@a77f186048bd3c35fc3bb5142f9d9270dbebe69f:'
ROBOTIQ = 'git:https://github.com/robotiq/robotiq-ros@2aa9724d6f74a24595ae1eadd9eae0176d447966:'
STRETCH4 = 'git:https://github.com/hello-robot/stretch4_urdf@46aaace1c235d1d828352f5f06593380e4401e9e:'
ROBOTERA = 'git:https://github.com/roboterax/models@e8660e664e39e5b80ebb1f252e1b77b0e6929cff:'
ASTRIBOT = 'git:https://github.com/Astribot-Dev/astribot_descriptions@273fbfba177dbc68b2ce197de9b0854223ee733c:'
# ROS-Industrial community support packages (not the makers' own): Staubli (staubli_experimental, Apache-2.0 LICENSE;
# materials from staubli_resources in ros-industrial/staubli) and ABB (ros-industrial/abb: no licence file, every
# package.xml declares Apache-2.0).
STAUBLI = 'git:https://github.com/ros-industrial/staubli_experimental@256a71acea2161b64e12af1a6b925a7f26695007:'
STAUBLI_RES = {'staubli_resources': 'git:https://github.com/ros-industrial/staubli@367d92ec7432867d9ba87c3399d49a940c4afc67:staubli_resources'}
TX2_90_PHOTO = 'https://ajwvkxclddofaxvanhmj.supabase.co/storage/v1/object/public/media/robots/staubli-tx2-90.png'
DENSO = 'git:https://github.com/DENSORobot/denso_robot_ros2@2805694999b0375861e632426b5abc484d9a9936:'
PAL_SEA = 'git:https://github.com/pal-robotics/pal_sea_arm@47558dd9cb16b7783a83b8d57acbefb4811facbd:'
ESTUN = 'git:https://github.com/ESTUN-R-D/estun_description@c866ca32eb714ab4f1a746bdd69313c2c03b7f60:'
COMAU = 'git:https://github.com/Comau/COMAU-ROS2-DRIVER@13af064b7a2b9fc1db3b24fb1d514850903e84cb:comau_ros2_client/comau_description/'
MYCO = 'git:https://github.com/Comau/MyCo-ROS2@069d868d02f2e96db58206113fe7069661a048b1:myco_description/'
# nj-165-30.urdf.xacro (line 309) gives link_5 a visual path in a package that does not exist
# (package://nj_165_30/meshes/link_5.STL); its collision line 322 names the real file, which GRI uses.
COMAU_FIX = {'nj-165-30': {'opts': {'mesh_paths': {
    'package://nj_165_30/meshes/link_5.STL':
        'comau_ros2_client/comau_description/nj-165-30_description/meshes/nj-165-30/link_5.STL'}}}}
# Comau's NJ files show the main links only (checked: no link for cables, balancing or linkage parts), and colour
# two arms grey; the MyCo files match the MyCo on Comau's product pages, while a November 2026 family picture shows a
# newer look (independent visual review, 2 Dec 2026).
# The SolidWorks-to-URDF exporter writes the same package.xml into every package it creates.
SW_EXPORTER = ('The SolidWorks-to-URDF exporter (ros/solidworks_urdf_exporter, commit 882169e) writes this package.xml itself: '
               'SW2URDF/URDF/PackageXMLWriter.cs sets author "TODO" (line 48), licence "BSD" (line 50) and the description '
               '"This package contains configuration data, 3D models and launch files" (line 90), so the "BSD" tag is the '
               "tool's default, not a licence chosen by the repository owner: https://github.com/ros/solidworks_urdf_exporter/blob/"
               '882169e28952f0d17c87d7eab98826454421aabf/SW2URDF/URDF/PackageXMLWriter.cs#L44-L95')
# wrist-centre reach measured on the source joint origins vs Comau's maximum horizontal reach (mm)
COMAU_REACH = {'nj4-110-2-2': (2230, 2210), 'nj4-170-2-9': (2814, 2918), 'nj-60-2-2': (2258, 2258),
               'nj-220-2-7': (2731, 2701), 'nj-165-3-0': (3040, 3000), 'nj-130-2-6': (2644, 2616),
               'racer-3-0-63': (630, 630), 'racer-5-0-80': (803, 809), 'racer-7-1-4': (1436, 1436)}
COMAU_PAGE = 'https://www.comau.com/en/our-offer/products-and-solutions/robot-team/'
NJ_PARTS = dict(en="Comau's model files show the main arm links only: cables, hoses and parts mounted on the outside of "
                    "the real arm (such as balancing or linkage parts) are not included.",
                zh='柯马的模型文件仅包含机械臂主体连杆：真实机械臂外部的线缆、软管及外装部件（如平衡或连杆部件）未包含在内。')
NJ_GREY = dict(en="Comau's files colour this arm grey; the real robot is painted Comau orange.",
               zh='柯马的模型文件将此机械臂设为灰色；实际机器人为柯马橙色。')
NJ_AURA = dict(en="Comau's model file for this arm takes its shapes from a folder named after AURA (nj4-170-aura), Comau's "
                    "collaborative arm, so details may differ from the NJ4 170-2.9 you receive.",
               zh='柯马此机械臂的模型文件取用名为AURA（nj4-170-aura，柯马的协作机械臂）的文件夹中的外形，因此细节可能与实际交付的NJ4 170-2.9有所不同。')
# Reach checked for the reviewers where they could not compare it (independent evidence review, 2 Dec 2026).
MYCO_REACH = {g: [f"Stretching the arm in the source file https://raw.githubusercontent.com/Comau/MyCo-ROS2/"
                  f"069d868d02f2e96db58206113fe7069661a048b1/myco_description/urdf/MyCo-{f}.urdf.xacro (sum of the joint "
                  f"origins from joint 1 to the wrist centre) gives a horizontal reach of {r} mm, equal to the {r} mm maximum "
                  f"horizontal reach on Comau's product page. The larger 'reach_from_joint2_m' in facts.json is the farthest "
                  f"piece of geometry in the shipped pose, not the same measurement."]
              for g, f, r in (('3-0-59', '3-0.59', 590), ('8-1-30', '8-1.30', 1300))}
MYCO_FAMILY = 'https://www.comau.com/wp-content/uploads/2026/11/MyCo-Comau-Cobots-Family-3-30kg-payload.jpg'
MYCO_LOOK = dict(en="Built from Comau's MyCo model files. The arm links in some of Comau's current MyCo pictures look "
                     "straighter, so the robot you receive may look different.",
                 zh='基于柯马发布的MyCo模型文件。柯马部分最新MyCo图片中的手臂连杆看起来更直，'
                    '因此实际交付的机器人外观可能有所不同。')
ONROBOT = 'git:https://github.com/OnRobot/onrobot-ros2@1b24536e4ae58b127025a4336fd1f06109c54801:'
PAL_UTILS = {'pal_urdf_utils': 'git:https://github.com/pal-robotics/pal_urdf_utils@f5871001173e140b48d7a41debf04cc76babf1d2:'}
ABB = 'git:https://github.com/ros-industrial/abb@45f4769d826cf3ac62a65495f2db67b78b0c81df:'
ABB_LICENCE = dict(spdx='Apache-2.0', where=[
    'README.md of ros-industrial/abb (branch noetic-devel) shows licence badges for Apache-2.0 and BSD-3-Clause',
    'package.xml of abb_resources and of every abb_irb*_support package used here declares <license>Apache-2.0</license> '
    '(maintainer: ROS-Industrial community)'])
ABB_FAMILY = lambda fam, v: dict(
    en=f"ABB builds the {fam} in several payload and reach versions; this model shows the {v}, so its size can differ from the figures listed for the family.",
    zh=f"ABB的{fam}有多种负载和臂展版本；此模型展示的是{v}，尺寸可能与该系列列出的数据不同。")
YASKAWA_LICENCE = dict(spdx='BSD-3-Clause', where=[
    'README.md of Yaskawa-Global/motoman_ros2_support_packages shows the licence badges "license - Apache-2.0" and "license - BSD-3-Clause".',
    'Every robot package manifest (motoman_<model>_support/package.xml, 40 packages) declares <license>BSD-3-Clause</license>; '
    'maintainers: Eric Marcil <techsupport@motoman.com> and G.A. vd. Hoorn (TU Delft Robotics Institute).'])
# Facts for the evidence reviewer where the model's zero pose hides the advertised reach (independent evidence
# review, 1 Dec 2026: the HC30PL stands with its forearm level, so the measured distance from the 2nd joint is
# shorter than the stretched-out reach Yaskawa publishes).
YASKAWA_CLAIMS = {
    'hc30pl': ['In hc30pl_macro.xacro at the pinned commit (https://raw.githubusercontent.com/Yaskawa-Global/'
               'motoman_ros2_support_packages/a77f186048bd3c35fc3bb5142f9d9270dbebe69f/motoman_hc20_support/urdf/'
               'hc30pl_macro.xacro) joint_3 sits 0.820 m above joint_2 and joint_4 0.880 m ahead of joint_3, so the '
               'arm stretched out reaches 0.820 + 0.880 = 1.700 m from the 2nd joint to the wrist centre, which is '
               'the 1700 mm horizontal reach on Yaskawa\'s HC30PL page. In the shipped zero pose the upper arm stands '
               'vertical and the forearm level, so the farthest point measured from the 2nd joint is shorter.'],
}


def _legs(names, values):
    return {f'{l}_{j}': v for l in names for j, v in values}


GO2_STAND = _legs(('FL', 'FR', 'RL', 'RR'), (('thigh_joint', 0.9), ('calf_joint', -1.8)))
DEEP_STAND = _legs(('FL', 'FR', 'HL', 'HR'), (('HipY_joint', -0.8), ('Knee_joint', 1.6)))

CATALOG += [
    # Unitree (unitree_ros / unitree_mujoco, BSD-3-Clause)
    dict(gri='unitree-b2-w', cat='quadruped', src=UMJ + 'b2w/b2w.xml', variant='B2-W (standing pose)', author='Unitree Robotics (unitree_mujoco)', origin='maker',
         opts=dict(cfg=_legs(('FL', 'FR', 'RL', 'RR'), (('thigh_joint', 0.8), ('calf_joint', -1.5))))),
    dict(gri='unitree-go2-w', cat='quadruped', src=UMJ + 'go2w/go2w.xml', variant='Go2-W (standing pose)', author='Unitree Robotics (unitree_mujoco)', origin='maker',
         opts=dict(cfg=GO2_STAND)),
    dict(gri='unitree-a2', cat='quadruped', src=UMJ + 'a2/a2.xml', variant='A2 (standing pose)', author='Unitree Robotics (unitree_mujoco)', origin='maker',
         opts=dict(cfg=GO2_STAND)),
    dict(gri='unitree-h2', cat='humanoid', src=UROS + 'h2_description/H2.urdf', variant='H2', author='Unitree Robotics (unitree_ros)', origin='maker'),
    # camera_link.STL also contains two flat 6-triangle planes 16 cm wide in front of the face (CAD
    # construction geometry, not hardware; flagged by the independent visual review)
    dict(gri='unitree-r1', cat='humanoid', src=UROS + 'r1_description/R1.urdf', variant='R1', author='Unitree Robotics (unitree_ros)', origin='maker',
         opts=dict(drop=[dict(body='camera_link', max_faces=8, why='flat CAD construction planes in front of the face, not hardware')])),
    # R1 AIR body for the R1 configurator: Unitree's R1 page gives the AIR 20 joints (arms 4, legs 6, no waist or
    # head joints), the joints of R1_AIR.urdf; its torso and head are one fixed pelvis mesh.
    dict(gri='unitree-r1', asset='unitree-r1-air', cat='humanoid', src=UROS + 'r1_air_description/R1_AIR.urdf',
         variant='R1 AIR (Unitree model file R1_AIR: 20 joints, 4-DoF arms, no waist or head joints)',
         author='Unitree Robotics (unitree_ros)', origin='maker', options=['edition:air'],
         ref_pages=['https://www.unitree.com/R1'],
         # the fixed head is part of the pelvis mesh (everything 32 cm or more above the pelvis frame)
         opts=dict(split=[dict(body='pelvis_link', name='head', part='head', above=0.32)]),
         claims=['The unitree_ros README at the pinned commit lists "R1 Air | r1_air_description | URDF | 20 | No waist or head joints; no catkin package" '
                 '(https://raw.githubusercontent.com/unitreerobotics/unitree_ros/ed3803887b2690d445b534084df0c50d7507d76a/robots/README.md).',
                 'Unitree\'s R1 page table gives "Degree of Freedom(Total Joints)" 20 for R1 AIR, "Single Arm" 4, and "/" for waist and head '
                 '(https://www.unitree.com/R1).']),
    dict(gri='unitree-dex3-1', cat='dexterous-hand', src=UROS + 'dexterous_hand_description/dex3_1/dex3_1_r.urdf', variant='Dex3-1 (right)',
         author='Unitree Robotics (unitree_ros)', origin='maker', opts=dict(upright=True)),
    dict(gri='unitree-dex5-1', cat='dexterous-hand', src=UROS + 'dexterous_hand_description/dex5_1/Dex5-URDF-R/Dex5-URDF-R.urdf', variant='Dex5-1 (right)',
         author='Unitree Robotics (unitree_ros)', origin='maker',
         opts=dict(upright=True, parts={r'^base_link': 'palm', r'^Link_1': 'thumb', r'^Link_[2-5]': 'fingers'})),  # finger 1 = yaw/roll base (thumb)
    # Deep Robotics (deep_robotics_model, BSD-3-Clause)
    dict(gri='deep-robotics-lite3', cat='quadruped', src=DEEP + 'Lite3/mjcf/Lite3.xml', variant='Lite3 (standing pose)', author='Deep Robotics (deep_robotics_model)', origin='maker', refs=['images/rendered/gridless/low_res/LITE3-stance.png'],
         opts=dict(cfg=DEEP_STAND)),
    dict(gri='deep-robotics-x30', cat='quadruped', src=DEEP + 'X30/mjcf/X30.xml', variant='X30 (standing pose)', author='Deep Robotics (deep_robotics_model)', origin='maker', refs=['images/rendered/gridless/low_res/X30-stance.png'],
         opts=dict(cfg=DEEP_STAND)),
    dict(gri='deep-robotics-dr02', cat='humanoid', src=DEEP + 'DR02/mjcf/standard/DR02_std.xml', variant='DR02 standard edition (Deep Robotics model file DR02_std: 21 joints, 4-DoF arms ending in caps)',
         author='Deep Robotics (deep_robotics_model)', origin='maker', refs=['images/rendered/gridless/low_res/DR02D.png'],
         # The earlier label said hands come with the Pro; the evidence review (30 Nov 2026) found the maker's page
         # does not say that (its DR02 arm length only "excludes the end effector"), so the label states the file only.
         limits=(dict(en="Deep Robotics' model of the standard DR02 ends the arms in round caps; an end effector fitted to the robot is not part of the model.",
                      zh='云深处标准版DR02模型的手臂末端为圆形端盖；机器人上安装的末端执行器不包含在模型中。'),),
         options=['edition:dr02']),
    # DR02 Pro body for the DR02 configurator: Deep Robotics' page gives the Pro 31 active DoF (arms 7, waist 3,
    # head 2, legs 6), exactly the joints of DR02_pro.xml; its hands are rigid shapes (no finger joints).
    dict(gri='deep-robotics-dr02', asset='deep-robotics-dr02-pro', cat='humanoid', src=DEEP + 'DR02/mjcf/pro/DR02_pro.xml',
         variant='DR02 Pro (Deep Robotics model file DR02_pro: 7-DoF arms, 3-DoF waist, 2-DoF head)',
         author='Deep Robotics (deep_robotics_model)', origin='maker', options=['edition:dr02-pro'],
         refs=['images/rendered/gridless/low_res/DR02P.png'], ref_pages=['https://www.deeprobotics.cn/products/detail/5.html'],
         limits=(dict(en='The hands in Deep Robotics\' DR02 Pro model are rigid shapes without finger joints; the end effector delivered (a gripper or a dexterous hand) depends on the order.',
                      zh='云深处DR02 Pro模型中的手为无手指关节的刚性外形；实际交付的末端执行器（夹爪或灵巧手）以订单为准。'),)),
    # Deep Robotics' Lynx page lists M20 / M20 Pro / M20S tabs; the listing's specs (35 kg, 15 kg payload) are the M20 tab
    dict(gri='deep-robotics-lynx-m20', cat='quadruped', src=DEEP + 'M20/mjcf/M20.xml', variant='Lynx M20, standing pose (standard M20; M20 Pro and M20S are separate versions)',
         author='Deep Robotics (deep_robotics_model)', origin='maker', refs=['images/rendered/gridless/low_res/M20-stance.png'],
         ref_pages=['https://www.deeprobotics.cn/en/index/lynx.html'],
         # knees-out stance as in Deep Robotics' render; gives the 570 mm standing height on the maker page
         opts=dict(cfg={f'{l}_{j}_joint': v * (1 if l[0] == 'f' else -1) for l in ('fl', 'fr', 'hl', 'hr') for j, v in (('hipy', 0.3), ('knee', -1.2))})),
    # Xiaomi (cyberdog_simulator, Apache-2.0). Xiaomi's simulator runs its cyberdog_locomotion controller,
    # whose README says it was fully tested only on CyberDog 2 (铁蛋2代); 12 leg joints = the 12 motors in
    # the listing. Zero pose = straight legs outside the knee limits (-145..-30 degrees), so a standing pose.
    dict(gri='xiaomi-cyberdog-2', cat='quadruped', src=CYBERDOG + 'xacro/robot.xacro', variant='CyberDog 2 (standing pose)',
         author='Xiaomi (cyberdog_simulator)', origin='maker', ref_pages=['https://www.mi.com/cyberdog2'],
         claims=['https://raw.githubusercontent.com/MiRoboticsLab/cyberdog_locomotion/master/README.md: '
                 "'**警告**：该运动控制代码只在铁蛋2代上进行了充分测试。对于铁蛋1代，仅支持1代APP中除作揖和打滚之外的功能' "
                 '(the controller is fully tested only on CyberDog 2; CyberDog 1 only partly supported).',
                 'https://raw.githubusercontent.com/MiRoboticsLab/cyberdog_simulator/main/ReadMe.md line 4: '
                 "'该仿真平台需和cyberdog_locomotion仓通信进行使用' (the simulator works together with cyberdog_locomotion).",
                 'https://raw.githubusercontent.com/MiRoboticsLab/cyberdog_simulator/da6383903b9591e15432284e9356d840fd334c66/'
                 'cyberdog_robot/cyberdog_description/xacro/const.xacro: body_mass 4.03, abad 0.354, hip 0.482, knee 0.116, rotor 0.0567 kg '
                 '(4 legs x 3 links + 12 rotors: about 8.5 kg in total); compare with the weight Xiaomi publishes for CyberDog 2.'],
         # the head shell is part of body.dae and the feet are part of the knee meshes; the camera, IMU and
         # foot links only carry 1 mm boxes or 9 mm spheres, so they are grouped with body and legs
         # (independent visual review, 29 Nov 2026)
         opts=dict(cfg=_legs(('FL', 'FR', 'RL', 'RR'), (('hip_joint', 0.8), ('knee_joint', -1.5))),
                   parts={r'^(base_link|imu_link|\w+_camera_link)$': 'body', r'_foot$': 'leg'})),
    # UBTECH (Walker_TienKung_URDF, OpenAtom Open Hardware Licence 1.0). The 'with hands' file has 42 active
    # joints (54 revolute, 12 of them mimic finger joints): legs 6x2, waist 1, head 3, arms 7x2, hands 6x2 =
    # the joint breakdown of the 'Embodied Intelligence' Walker TienKung listing (TK2301), not the TK2101
    # Walker TienKung with 4-DoF arms and no hands.
    dict(gri='ubtech-walker-tienkung-embodied', cat='humanoid', src=UBTECH + 'urdf/tiangong2.0_pro_with_hands.urdf',
         variant='Walker TienKung with 6-DoF hands, 42 active joints (UBTECH model file "tiangong2.0_pro_with_hands")',
         author='UBTECH (Walker_TienKung_URDF)', origin='maker',
         claims=['https://raw.githubusercontent.com/UBTECH-Robot/Walker_TienKung_URDF/6901312d8516fc0e7f0410ed6a55a6bd8bfbfa5e/README_en.md: '
                 "'Walker TienKung is a full-size humanoid robot under UBTECH.'",
                 'urdf/tiangong2.0_pro_with_hands.urdf at the same commit: 54 revolute joints, 12 of them with a <mimic> '
                 'element (coupled finger joints), so 42 independently driven joints; links sum to about 69 kg.']),
    # UBTECH (WalkerS2-Model, OpenAtom Open Hardware Licence 1.0, (c) 2026 UBT). The README says the files are for
    # the Walker S2 EDU explorer edition; the folder walker_s2_urdf_with_hand3 carries the third-generation
    # dexterous hands (50 revolute joints). The listing photo showed Cruzr S2 (GRI#18 photo check); the view is
    # compared with the maker's own picture of Walker S2.
    dict(gri='ubtech-walker-s2', cat='humanoid',
         src='git:https://github.com/UBTECH-Robot/WalkerS2-Model@ca2ab983363d52a5e22ddf3a4d979ceaa675c374:walker_s2_urdf_with_hand3/walker_s2.urdf',
         variant='Walker S2 with third-generation dexterous hands (UBTECH model file "walker_s2_urdf_with_hand3")',
         author='UBTECH (WalkerS2-Model)', origin='maker',
         opts=dict(mesh_paths={'meshes/L_ankle_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_ankle_pitch_link.STL', 'meshes/L_ankle_roll_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_ankle_roll_link.STL', 'meshes/L_elbow_yaw_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_elbow_yaw_link.STL', 'meshes/L_hip_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_hip_pitch_link.STL', 'meshes/L_hip_roll_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_hip_roll_link.STL', 'meshes/L_hip_yaw_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_hip_yaw_link.STL', 'meshes/L_knee_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_knee_pitch_link.STL', 'meshes/L_shoulder_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_shoulder_pitch_link.STL', 'meshes/L_shoulder_roll_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_shoulder_roll_link.STL', 'meshes/L_sixforce_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_sixforce_link.STL', 'meshes/L_wrist_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_wrist_pitch_link.STL', 'meshes/L_wrist_roll_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/L_wrist_roll_link.STL', 'meshes/R_ankle_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_ankle_pitch_link.STL', 'meshes/R_ankle_roll_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_ankle_roll_link.STL', 'meshes/R_elbow_yaw_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_elbow_yaw_link.STL', 'meshes/R_hip_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_hip_pitch_link.STL', 'meshes/R_hip_roll_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_hip_roll_link.STL', 'meshes/R_hip_yaw_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_hip_yaw_link.STL', 'meshes/R_knee_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_knee_pitch_link.STL', 'meshes/R_shoulder_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_shoulder_pitch_link.STL', 'meshes/R_shoulder_roll_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_shoulder_roll_link.STL', 'meshes/R_sixforce_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_sixforce_link.STL', 'meshes/R_wrist_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_wrist_pitch_link.STL', 'meshes/R_wrist_roll_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/R_wrist_roll_link.STL', 'meshes/base_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/base_link.STL', 'meshes/head_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/head_pitch_link.STL', 'meshes/head_yaw_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/head_yaw_link.STL', 'meshes/waist_pitch_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/waist_pitch_link.STL', 'meshes/waist_yaw_link.STL': 'walker_s2_v1_world_description/meshes/s2_v1_world_complex/waist_yaw_link.STL'}),
         limits=(dict(en="The maker publishes this file for the Walker S2 EDU explorer edition; it has 50 revolute joints including the dexterous hands. Body shells come from the maker's detailed set (s2_v1_world_complex) for 29 body links and the third-generation hands from the hand3 file; the two shoulder-yaw and two elbow-roll shells are the maker's simplified ones, because the detailed ones sit in a frame turned by 90 degrees. The maker's file has a floating world joint that is not a robot joint and is not counted. Industrial configurations may differ.",
                      zh='厂商将该文件标注为适用于Walker S2 EDU探索者版，含灵巧手共50个旋转关节。机身外壳取自厂商的精细模型集（29个机身连杆），灵巧手取自hand3文件；两个肩偏航和两个肘滚动外壳为厂商的简化模型，因为精细版本的坐标系旋转了90度。文件中的浮动世界关节不是机器人关节，不计入。工业版配置可能不同。'),),
         claims=['https://raw.githubusercontent.com/UBTECH-Robot/WalkerS2-Model/ca2ab983363d52a5e22ddf3a4d979ceaa675c374/README.md: '
                 "'该模型文件适用于 Walker S2 EDU 探索者' (this model file is for the Walker S2 EDU explorer) and the folder "
                 "'walker_s2_urdf_with_hand3/  # 带 3 代灵巧手的 URDF'; the file has 50 revolute joints."]),
    # Leju Robotics (kuavo-ros-opensource, MIT). The model readme groups biped5x as the 5th-generation humanoid
    # and lists biped_s200053 / biped_s200055 as the 53 / 55 bodies with the two-finger gripper (二指夹爪);
    # Leju's KUAVO 5 Advanced Edition manual: 29 DoF without end effectors (head 2, arms 7x2, legs 6x2,
    # waist 1) and the two-finger gripper as standard, which the biped5x files have (12 + 1 + 14 + 2).
    # The manual names no body revision, so the latest gripper file (55) is used and disclosed.
    # KUAVO 4Pro (22 DoF, 5-DoF arms) has no matching file; KUAVO 5-W: chassis revision 62 vs 63 undecided.
    dict(gri='leju-kuavo-5', cat='humanoid', src=LEJU + 'src/kuavo_assets/models/biped_s200055/urdf/biped_s200055.urdf',
         variant='KUAVO 5 Advanced Edition with two-finger grippers (Leju model file "biped_s200055", body revision 5.5)',
         author='Leju Robotics (kuavo-ros-opensource)', origin='maker', limits=(LEJU_REV,),
         refs=['src/kuavo_assets/models/biped_s55/kuavo_5.5.png'], ref_pages=[LEJU_MANUAL],
         # the wrist cameras sit on the grippers and the waist camera on the torso, not on the head
         # (independent visual review, 29 Nov 2026)
         opts=dict(parts={r'^(camera_[lr]_base|[lr]_d405_camera(_connect)?)$': 'hand',
                          r'^waist_camera(_base)?$': 'torso'}),
         claims=['https://raw.githubusercontent.com/LejuRobotics/kuavo-ros-opensource/44e6b4b5be5cc194fd62c596524b2b90e52008d6/'
                 "src/kuavo_assets/models/readme.md: section '#5代人形' lists 'biped_s200053 | 二指夹爪' and "
                 "'biped_s200055 | 二指夹爪 | ... | 55 机身，末端为 lejuclaw'.",
                 LEJU_MANUAL + ": 'KUAVO机器人5代进阶版包含头、躯干、手臂、腿部，腰部全身总共29个自由度（不含末端）' and "
                 "'手臂标配末端二指爪'; the file has 29 body joints (leg_l1-6, leg_r1-6, waist_yaw, zarm_l1-7, zarm_r1-7, "
                 "zhead_1-2) plus 8 gripper linkage joints."]),
    dict(
        gri='leju-kuavo-5-w', cat='humanoid',
        src='git:https://github.com/LejuRobotics/kuavo-ros-opensource@'
            '6e79552e3cd2a627419fa4b87a13c401f780f17c:'
            'src/kuavo_assets/models/biped_s300063/urdf/biped_s300063.urdf',
        variant='KUAVO 5-W MaxB-reference candidate with BrainCo hands '
                '(biped_s300063; folded source-zero pose; static exterior only)',
        author='Leju Robotics (kuavo-ros-opensource)', origin='maker', fidelity=3,
        # Preserve actual declarations without inventing a BSD version or copyright.
        # This unresolved identifier intentionally remains review under existing policy.
        license='LicenseRef-Leju-MIT-BSD-Unresolved',
        license_file=[
            'LICENSE',
            'src/kuavo_assets/package.xml',
            'src/kuavo_assets/models/biped_s300063/package.xml',
            'src/kuavo_assets/models/biped_s60/package.xml',
        ],
        opts=dict(motion=r'(?!)', explode=0.0, internals=False, parts={r'.*': 'body'}),
        ref_pages=[
            'https://kuavo.lejurobot.com/beta_manual/basic_usage/kuavo-ros-control/docs/'
            '1%E4%BA%A7%E5%93%81%E4%BB%8B%E7%BB%8D/%E8%BD%AE%E8%87%82%E4%BA%A7%E5%93%81/'
            'Kuavo%205-W%20MAX%20B%E7%89%88%E4%BA%A7%E5%93%81%E4%BB%8B%E7%BB%8D/',
            'https://github.com/LejuRobotics/kuavo-ros-opensource/blob/'
            '6e79552e3cd2a627419fa4b87a13c401f780f17c/src/kuavo_assets/config/kuavo_v300063/kuavo.json',
        ],
        ref_images=[
            dict(
                url='https://kuavo.lejurobot.com/beta_manual/assets/images/'
                    '%E4%BA%94%E4%BB%A3_%E7%81%B5%E5%B7%A7%E6%89%8B%E6%9C%BA%E5%99%A8%E4%BA%BA_'
                    '%E6%B8%B2%E6%9F%93%E5%9B%BE-60fd6bbebf83d60761be4d1952d53a07.jpg',
                page='https://kuavo.lejurobot.com/beta_manual/basic_usage/kuavo-ros-control/docs/'
                     '1%E4%BA%A7%E5%93%81%E4%BB%8B%E7%BB%8D/%E8%BD%AE%E8%87%82%E4%BA%A7%E5%93%81/'
                     'Kuavo%205-W%20MAX%20B%E7%89%88%E4%BA%A7%E5%93%81%E4%BB%8B%E7%BB%8D/',
                note='Exact MaxB manual product image and live listing image_meta.source_image. '
                     'Dexterous hands and wheeled folding support; not the KUAVO 5 biped.',
            ),
            dict(
                url='https://kuavo.lejurobot.com/beta_manual/assets/images/'
                    '%E4%BA%94%E4%BB%A3%E8%BD%AE%E8%87%82_%E7%81%B5%E5%B7%A7%E6%89%8B%E6%9C%BA%E5%99%A8%E4%BA%BA_'
                    '%E4%BA%A7%E5%93%81%E8%A7%84%E6%A0%BC%E5%9B%BE%E7%A4%BA-28063eb08f54c347123fd9e457fd1928.png',
                page='https://kuavo.lejurobot.com/beta_manual/basic_usage/kuavo-ros-control/docs/'
                     '1%E4%BA%A7%E5%93%81%E4%BB%8B%E7%BB%8D/%E8%BD%AE%E8%87%82%E4%BA%A7%E5%93%81/'
                     'Kuavo%205-W%20MAX%20B%E7%89%88%E4%BA%A7%E5%93%81%E4%BB%8B%E7%BB%8D/',
                note='Full MaxB product-layout drawing from the same maker manual; '
                     'local full HTML, article text and drawings retained under review sources.',
            ),
        ],
        claims=[
            'Read-only live DB confirms published slug leju-kuavo-5-w, UUID '
            '217bfdaf-79fe-4f94-a970-acb6ce58b11a. Description explicitly references MaxB; '
            'specs are 2200 mm, 245 kg, 36 physical DoF. Its source photo is the exact MaxB manual image.',
            'Git commit 6e79552e3cd2a627419fa4b87a13c401f780f17c has tree '
            '3ffc2057c4ebe6d27a277e233f362a01554af0c2. Entry and all 56 STL payloads match Git objects.',
            'Pinned kuavo_v300063 config selects EndEffectorType=[qiangnao, qiangnao]. '
            'MaxB manual links BrainCo/Stark hand documentation and specifies D405 wrist cameras. '
            'This is the dexterous-hand wheeled candidate, not s200063 grippers or the 5 biped.',
            'Source has two seven-joint arms, four wheel centers spaced 477.3 x 477.3 mm, '
            'folding support and dexterous hands. No independent maker wheelbase number was obtained.',
            'Full root MIT text and original BSD-3/BSD package declarations are bundled verbatim. '
            'Model packages explicitly mention 3D models but contain TODO authorship. Exact BSD terms '
            'and camera/hand upstream notice scope remain unresolved; licence status must stay review.',
            'Evidence, hashes, full maker manual HTML/text and physical geometry measurements are '
            'retained in review/leju-kuavo-5-w/sources/. No source meshes, pose, scale or coupling changed.',
        ],
        limits=(
            dict(en='MaxB-reference candidate only: BrainCo dexterous hands, wheeled folding support '
                    'and source biped_s300063 configuration. Not a generic KUAVO 5-W configuration '
                    'or the KUAVO 5 biped. Exact chassis revision and camera/hand CAD provenance '
                    'scope require independent evidence review.',
                 zh='仅为MaxB参考候选：BrainCo灵巧手、轮式折叠支撑及biped_s300063配置；'
                    '不是所有5-W配置或双足KUAVO 5的通用替代。底盘版本及相机/手部CAD来源范围待独立审核。'),
            dict(en='Static exterior in the unmodified folded source-zero pose: orbit only, no '
                    'joint animation, exploded view or internals. Maker specifies 36 physical DoF; '
                    'zero animated joints does not mean zero hardware DoF. Folding dynamics and '
                    'finger coupling are unvalidated; no coupling or independent actuator count is invented.',
                 zh='原始折叠零位静态外观，仅支持旋转查看，无关节动画、爆炸图或内部视图。'
                    '厂家标注36个物理自由度；零动画关节不代表硬件零自由度。未验证折叠动力学或手指耦合。'),
            dict(en='Unscaled source-zero dimensions are approximately 827 x 720 x 1554 mm. '
                    'Maker lists 2200 mm height; analytic upright extension is approximately 2242 mm '
                    'and is not collision-tested or an exact dimensional match. Source inertial sum '
                    '205.6 kg differs from listed 245 kg; model inertia completeness is unverified. '
                    'The maker 790 mm arm-length endpoints have not been reconciled.',
                 zh='未缩放零位尺寸约827×720×1554毫米；厂家高度2200毫米，解析直立估计2242毫米，'
                    '未作碰撞验证或精确尺寸匹配。模型惯性质量约205.6千克，与标注245千克不同；'
                    '惯性完整性及790毫米臂长端点尚未核实。'),
            dict(en='Licence hold: root MIT and original BSD declarations retained. Precise BSD '
                    'terms/copyright and third-party hand/camera geometry notice scope are unresolved. '
                    'This candidate is not approved for publication or redistribution.',
                 zh='许可暂缓：保留根目录MIT全文和原始BSD声明；具体BSD条款、版权及第三方手部/相机'
                    '几何通知范围未明确。本候选未获发布或再分发批准。'),
        ),
    ),
    # Shadow Robot (sr_common): the Lite hands are Shadow's "hand_g" (fixed wrist, 4-joint thumb, 4-joint
    # fingers). Shadow relicensed the repository from GPL-2.0 to BSD-3-Clause in Sept 2022 (commit bda95932
    # replaced LICENSE; the xacros carry BSD headers); sr_description/package.xml still has an old 'GPL' tag.
    # Extra Lite = no middle finger (Shadow's own xacro: "extra_lite hand doesn't have mf"). The Super Lite
    # keeps one finger, but no Shadow file or page says which one, so it is not built.
    *[dict(gri=f'shadow-robot-shadow-dexterous-hand-{k}', cat='dexterous-hand', src=SHADOW + 'sr_description/robots/sr_hand.urdf.xacro',
           variant=f'Shadow Dexterous Hand {name} (right; Shadow model "hand_g", fingers {fingers})',
           author='Shadow Robot (sr_common)', origin='maker', ref_pages=[SHADOW_SERIES],
           ref_images=[dict(url='https://shadowrobot.com/wp-content/uploads/2022/10/dexterous-series.png',
                            page=SHADOW_SERIES,
                            note="Shadow's series image: from left, Lite (3 fingers + thumb), Extra Lite "
                                 "(2 fingers + thumb), Super Lite (1 finger + thumb), each on its forearm housing")],
           claims=[SHADOW_SERIES + f": the comparison table lists the {name} with '{dof}' and 'No. of Fingers' "
                   f"'{nf} + 1 (thumb)', 'No. of Finger Joints 4', 'No. of Thumb Joints 4', 'No. of Wrist Joints 0'.",
                   *extra],
           opts=dict(upright=True, xacro_args={'hand_type': 'hand_g', 'hand_version': 'G1M5', 'side': 'right',
                                               'fingers': fingers}))
      for k, name, fingers, dof, nf, extra in (
          ('lite', 'Lite', 'th ff mf rf', '13 DOF across 16 joints', 3, ()),
          ('extra-lite', 'Extra Lite', 'th ff rf', '10 DOF across 12 joints', 2,
           ('https://github.com/shadow-robot/sr_common/blob/172c3d9c3715ee75eb10dfe4ee57e26a342b4529/'
            "sr_description/hand/xacro/process_fingers_parameter.xacro lines 52-54: '<!-- extra_lite hand doesn't have mf -->' "
            "and 'Please use fingers=\"tf ff rf\" instead!'.",)))],
    # Pollen Robotics (reachy_mini, Apache-2.0; meshes are Git LFS: `git lfs pull --include "src/reachy_mini/
    # descriptions/reachy_mini/urdf/assets/*.stl"`). The head sits on a six-rod Stewart platform, a closed linkage
    # that the URDF cuts open, so only the body yaw and the two antennas are animated.
    # HELD (independent evidence review, 30 Nov 2026): the README says "Hardware design files are licensed under
    # Creative Commons BY-SA-NC" next to the Apache-2.0 code licence, and the meshes are exports of the hardware CAD.
    # Non-commercial terms block publication until Pollen Robotics confirms the meshes may be shown on GRI.
    dict(gri='pollen-robotics-reachy-mini', cat='service', src=REACHY + 'urdf/robot_no_collision.urdf',
         variant='Reachy Mini (Pollen Robotics model "reachy_mini"; the wireless and Lite versions share the body)',
         author='Pollen Robotics (reachy_mini)', origin='maker', ref_pages=['https://pollen-robotics.com/reachy-mini/'],
         license='CC-BY-NC-SA',
         limits=(dict(en='The six head motors drive a closed rod linkage that the published model cannot move, so '
                         'only the body rotation and the two antennas move here.',
                      zh='头部由六个电机驱动闭环连杆，公开的模型无法再现该运动，因此这里只演示机身旋转和两根天线。'),),
         opts=dict(motion=r'yaw_body|(left|right)_antenna',
                   drop=[dict(body='dummy_torso_yaw', max_faces=12, why='12-triangle placeholder box of a dummy frame')],
                   parts={r'^body_foot_3dprint$': 'base', r'^(xl_330|head|camera.*|dc15_a01_horn_dummy_[78])$': 'head',
                          r'^(stewart_link_rod.*|passive_.*|closing_.*)$': 'joint'}),
         claims=['https://pollen-robotics.com/reachy-mini/ compares Reachy Mini and Reachy Mini Lite and says '
                 '"Same body and motion" for both versions.',
                 'https://github.com/pollen-robotics/reachy_mini/blob/a4e5fcac1ef000889386309bd4e23693f9366ba5/src/reachy_mini/'
                 'descriptions/reachy_mini/urdf/robot_no_collision.urdf has joints stewart_1 to stewart_6 (the six head motors), '
                 'yaw_body, left_antenna and right_antenna, plus passive joints of the rods.']),
    # Booster Robotics (booster_assets, BSD-3-Clause)
    dict(gri='booster-k1', cat='humanoid', src=BOOSTER + 'K1/K1_22dof.xml', variant='K1 (22 DoF)', author='Booster Robotics (booster_assets)', origin='maker'),
    # AgiBot (agibot_x2_urdf, Mulan PSL v2). The repo has two X2 Ultra revisions; v1.4.0 is the current one
    # (nameplate 'X2 Ultra -N', upgraded motors, reinforced structure). AgiBot's X2 page sells it as
    # 'X2 Ultra (New Version)': 31 body DoF, dexterous hands optional (+16 DoF = the 47 on the page).
    # The repo also has X2-Ultra_omnihand / _omnipicker files: candidates for an official configurator.
    # X2_ARMS: arms 7 degrees out from the zero pose; in the zero pose the OmniHand thumbs cut into the thighs
    # (independent visual review, 29 Nov 2026). Same pose for all three files so the configurator swap is steady.
    dict(gri='agibot-x2-ultra', cat='humanoid', src=AGIBOT + 'X2_URDF-v1.4.0/X2-Ultra.xml', opts=dict(cfg=X2_ARMS),
         variant='X2 Ultra (New Version), 31 body DoF without the optional dexterous hands (nameplate "X2 Ultra -N", AgiBot model files v1.4.0)',
         author='AgiBot (agibot_x2_urdf)', origin='maker', refs=['X2_URDF-v1.4.0/visual/x2_ultra_new_version.png'],
         ref_pages=['https://www.agibot.com/products/X2']),
    # AgiBot A3 (A3-A3U-robot-model, Mulan PSL v2). Since 30 Nov 2026 the README lists four base versions,
    # T2.0 -> T2.5 -> T3.0 -> P1.0 ("P1.0 being the latest version"), all with 31 movable joints; P1.0 keeps
    # T3.0's head stereo camera. AgiBot's A3 page does not say which version ships, so the latest file is used
    # and the choice is disclosed (re-pinned from T3.0 after the upstream monitor flagged the change).
    dict(gri='agibot-a3', cat='humanoid', src=AGIBOT_A3 + 'a3_p1d0/urdf/model.urdf', limits=(A3_REV,),
         variant='A3, body version P1.0 (AgiBot model file a3_p1d0, the latest of four versions)', author='AgiBot (A3-A3U-robot-model)', origin='maker',
         ref_pages=['https://www.agibot.com/products/A3'],
         claims=['README_EN.md of the repository at the pinned commit lists the A3 versions T2.0, T2.5, T3.0 and "P1.0 (latest)" '
                 '(a3_p1d0/) and says "The version order is T2.0 -> T2.5 -> T3.0 -> P1.0, with P1.0 being the latest version" and '
                 '"Without dexterous hands, each model has 31 movable joints"; a3_p1d0/urdf/model.urdf has 31 revolute joints.']),
    dict(gri='agibot-a3-ultra', cat='humanoid', src=AGIBOT_A3 + 'a3_ultra_p1d0/urdf/model.urdf',
         opts=dict(parts={r'^(left|right)_hand_camera_Link$': 'hand'}),
         variant='A3 Ultra, P1.0 directory with dexterous hands (source robot name A3_ULTRA_T3D0)',
         author='AgiBot (A3-A3U-robot-model)', origin='maker',
         ref_pages=['https://www.agibot.com/products/A3'],
         limits=(dict(en="This is AgiBot's A3 Ultra model from the P1.0 directory. AgiBot says its base URDF is identical to T3.0: "
                        "31 movable body joints plus 16 finger joints per hand. These 63 modeled joints are not a verified "
                        "count of independently actuated degrees of freedom, and the hand configuration may differ from the robot sold.",
                      zh='此模型来自智元A3 Ultra的P1.0目录。智元说明其基础URDF与T3.0相同：本体31个可动关节，每只手16个手指关节。'
                         '这63个建模关节不代表已核实的独立驱动自由度，手部配置可能与实际销售的机器人不同。'),),
         claims=['README_EN.md at the pinned commit identifies a3_ultra_p1d0 as A3 Ultra P1.0 (latest), '
                 'and says the base URDF and MJCF are identical to T3.0. The URDF robot name remains A3_ULTRA_T3D0.',
                 'a3_ultra_p1d0/urdf/model.urdf contains 63 revolute joints: 31 body joints and 16 finger joints per hand. '
                 'This is a source-file joint count, not a claim that it equals the commercial listing DOF specification.']),
    # AgiBot G2 (genie_sim_robot_model, Apache-2.0; THIRD_PARTY_NOTICES section 7 names the G2 body, both arm
    # versions and both grippers as AgiBot's own files). The package default is used: crs arms with OmniPicker
    # grippers; the choice is disclosed. Zero pose holds the arms straight out, so they are lowered to the sides.
    # The four wheel-steering joints count towards AgiBot's "26 full-body DOFs"; the drive wheels do not.
    dict(gri='agibot-g2', cat='mobile-manipulator', src=AGIBOT_G2 + 'robots/genie/g2/g2_crs_omnipicker.urdf.xacro',
         variant='AGIBOT G2 with OmniPicker grippers (AgiBot Genie Sim model "g2_crs_omnipicker", crs arms)',
         author='AgiBot (genie_sim_robot_model)', origin='maker',
         license_file=['robots/genie/LICENSE', 'THIRD_PARTY_NOTICES'],
         limits=(dict(en='AgiBot publishes G2 model files with two arm versions (crs and crsB) and several end effectors; this model uses the default, crs arms with OmniPicker grippers, which may differ from the robot you receive.',
                      zh='智元发布的G2模型文件包含两种手臂版本（crs与crsB）和多种末端执行器；此模型采用默认配置，即crs手臂配OmniPicker夹爪，可能与实际交付的机器人有所不同。'),),
         ref_images=[dict(pdf='https://cms-tos.agibot.com/manuals/20261029/20261112/AGIBOT-Product-Brochure-EN-20261029-b3a1750497f9.pdf',
                          pdf_page=9, pdf_image=1, page='https://www.agibot.com/',
                          note="product photo of the AGIBOT G2 from AgiBot's product brochure (October 2026), page 10")],
         opts=dict(cfg={'idx21_arm_l_joint1': 1.5708, 'idx22_arm_l_joint2': -1.3, 'idx61_arm_r_joint1': 1.5708, 'idx62_arm_r_joint2': 1.3},
                   parts={r'^body_link\d$': 'torso'}),
         claims=['THIRD_PARTY_NOTICES at the pinned commit, section 7 "AgiBot Genie G2 (Mobile Manipulation Platform)", says the xacro '
                 'descriptions, meshes and collision geometry "for the G2 robot body (T2 variant), CRS/CRS-B dual arms, Omnipicker '
                 'gripper, and SwiftPicker gripper are authored by AgiBot Inc. and released under the Apache License 2.0".',
                 "AgiBot's product brochure (October 2026, page 10) says \"26 full-body DOFs, with engaging and agile head and waist "
                 'motion control; Four-steered-wheel chassis design" and lists "Full-Body DOFs (Excluding End-Effectors)" 26; the model '
                 'has 5 body (waist/lift) joints, 3 head joints, 2 x 7 arm joints and 4 wheel-steering joints = 26, plus 4 drive '
                 'wheels and the gripper joints.']),
    # LinkerBot (linkerhand-urdf, Apache-2.0)
    *[dict(gri=f'linkerbot-linker-hand-{g}', cat='dexterous-hand', src=LINKER + p, variant=f'Linker Hand {v} (right)', author='LinkerBot (linkerhand-urdf)',
           origin='maker', opts=dict(upright=True), ref_pages=[f"https://www.linkerbot.cn/details/LinkerHand{v.replace(' ', '')}/"])
      for g, v, p in (('l6', 'L6', 'L6/right/linkerhand_l6v3.1_right.urdf'), ('l20', 'L20', 'L20/right/linkerhand_l20_right.urdf'),
                      ('l20-lite', 'L20 Lite', 'L20lite/right/linkerhand_l20lite_right.urdf'), ('o6', 'O6', 'O6/right/linkerhand_o6_right.urdf'),
                      ('o20', 'O20', 'O20/right/linkerhand_o20_right.urdf'))],
    # The repository's O30 folder holds files named "O30i" (revision 0803); 20 independent joints, as LinkerBot's
    # O30 page states. This repository's L30 file is not used: 20 joints, the listed L30 Pro has 17 active + 4 passive.
    # The file colours its links green, brown and purple and has no thumb-root bellows (independent visual review,
    # 29 Nov 2026): shown in one light neutral finish, both differences disclosed.
    dict(gri='linkerbot-linker-hand-o30', cat='dexterous-hand',
         src=LINKER + 'O30/urdf_0803-right/src/linkerhand_O30i_right.urdf/linkerhand_O30i_right-0803.urdf',
         variant='Linker Hand O30 (right; model files "linkerhand_O30i", revision 0803)', author='LinkerBot (linkerhand-urdf)',
         origin='maker', opts=dict(upright=True, colour=(0.86, 0.86, 0.86, 1.0)),
         limits=(dict(en='The rubber bellows around the thumb root is not part of the published model, and the model is '
                         'shown in one neutral grey instead of the white and silver finish of the product.',
                      zh='公开的模型不包含拇指根部的橡胶护套，且模型以统一的中性灰色显示，而非产品的白色和银色外观。'),),
         ref_pages=['https://www.linkerbot.cn/details/LinkerHandO30/'],
         claims=['The file sits in the folder "O30" of LinkerBot\'s linkerhand-urdf repository '
                 '(https://github.com/linker-bot/linkerhand-urdf/tree/49f26021b0a91ff5c33150df22970c07bb548672/O30) and has 20 revolute '
                 'joints without mimic joints; LinkerBot\'s O30 page says "Linker Hand O30采用高自由度直驱设计，全手20个关节均可独立运动" '
                 '(https://www.linkerbot.cn/details/LinkerHandO30/).',
                 'The only package.xml in the repository (O30/urdf_0803-right/src/linkerhand_O30i_right.urdf/package.xml, '
                 'https://raw.githubusercontent.com/linker-bot/linkerhand-urdf/49f26021b0a91ff5c33150df22970c07bb548672/O30/'
                 'urdf_0803-right/src/linkerhand_O30i_right.urdf/package.xml) is the unedited template of the SolidWorks '
                 'URDF exporter: author "TODO", maintainer "TODO@email.com", license "BSD". The repository owner\'s own licence '
                 'file is the root LICENSE, Apache License 2.0 '
                 '(https://github.com/linker-bot/linkerhand-urdf/blob/49f26021b0a91ff5c33150df22970c07bb548672/LICENSE).',
                 SW_EXPORTER]),
    # The L30 Pro comes from LinkerBot's newer linker-sim-assets (v1.0.0): its "l30" files have 21 joints, 4 of them
    # coupled (mimic), i.e. 17 driven + 4 passive, as LinkerBot's L30 Pro page lists (its address says LinkerHandL30).
    # Independent visual review (29 Nov 2026): no thumb-root bellows, and the palm housing is the link
    # "wrist_carpal_link0" while "hand_base_link" is the forearm housing. The file's texture is one uniform grey
    # (16x16 palette, all 128), so the hand is shown in the same light neutral finish as the O30.
    dict(gri='linkerbot-linker-hand-l30-pro', cat='dexterous-hand', src=LINKER_SIM + 'hands/l30/l30_right.urdf',
         variant='Linker Hand L30 Pro (right; LinkerBot model file "l30_right", linker-sim-assets v1.0.0)',
         author='LinkerBot (linker-sim-assets)', origin='maker',
         opts=dict(upright=True, colour=(0.86, 0.86, 0.86, 1.0),
                   parts={r'^rh_hand_base_link$': 'wrist', r'^rh_wrist_carpal_link0$': 'palm'}),
         limits=(dict(en='The rubber bellows around the thumb root is not part of the published model, and the model is '
                         'shown in one neutral grey instead of the white and silver finish of the product.',
                      zh='公开的模型不包含拇指根部的橡胶护套，且模型以统一的中性灰色显示，而非产品的白色和银色外观。'),),
         ref_pages=['https://www.linkerbot.cn/details/LinkerHandL30/'],
         claims=['hands/l30/l30_right.urdf in LinkerBot\'s linker-sim-assets at tag v1.0.0 '
                 '(https://github.com/linker-bot/linker-sim-assets/blob/a2fe2a7918392664b3459e15a5f755789ae8d1af/hands/l30/l30_right.urdf) '
                 'has 21 revolute joints, 4 of which carry a <mimic> tag; LinkerBot\'s page https://www.linkerbot.cn/details/LinkerHandL30/ '
                 'is titled "Linker Hand L30 Pro" and says "17个主自由度 + 4个被动自由度".']),
    # Doosan Robotics (doosan-robot2 MuJoCo models, Apache-2.0)
    *[dict(gri=f'doosan-robotics-{m}', cat='cobot', src=DOOSAN + f'{m}.urdf', variant=m.upper(), author='Doosan Robotics (doosan-robot2)', origin='maker')
      for m in ('m1013', 'm0617', 'm1509', 'm0609', 'h2017', 'h2515', 'a0509', 'a0912', 'e0509')],
    dict(gri='doosan-robotics-p3020', cat='industrial-arm', src=DOOSAN + 'p3020.urdf', variant='P3020', author='Doosan Robotics (doosan-robot2)', origin='maker'),
    # Techman Robot (tmr_ros2 nominal kinematics, BSD-3-Clause)
    dict(gri='techman-tm25s', cat='cobot',
         src='git:https://github.com/TechmanRobotInc/TM_Cobots_ROS2_Description@377e2aacd95318903bc293bf694a044801e78128:tm_description/cobot_s/tm25s_description/xacro/tm25sft.urdf.xacro',
         variant='TM25S — official FT configuration (camera and integrated force-torque sensor)',
         author='TECHMAN ROBOT INC. (TM_Cobots_ROS2_Description)', origin='maker',
         license='BSD-3-Clause', license_file='LICENSE',
         opts=dict(xacro_args=dict(ns='', prefix='', color='emeraldgreen', dae_parse_gzskin='false')),
         limits=[
             dict(en="Modelled from Techman's official FT configuration: an arm with an eye-in-hand camera and integrated force-torque sensor. This equipment matches the maker's description of the TM25S as having built-in force sensing.",
                  zh='模型来自达明官方 FT 配置，包含机械臂、手眼相机及集成式力／力矩传感器。该硬件配置与厂商对 TM25S 内置力感测功能的描述一致。'),
             dict(en="Techman's documents do not explicitly tie the retail TM25S SKU to the tm25sft file name. The FT source's distal joint offset is 39 mm longer than the plain source's; the original FT geometry and dimensions are retained.",
                  zh='达明文档未明确将零售 TM25S 型号与 tm25sft 文件名对应。FT 源文件的末端关节偏移长度比普通配置增加 39 毫米；本模型保留原始 FT 几何与尺寸。'),
             dict(en='Only the arm and its integral mounting base are shown. The external pedestal, controller, pendant, gripper and workcell accessories are not included.',
                  zh='仅展示机械臂及其一体式安装底座，不包含外部立柱、控制器、示教器、夹爪或工作站附件。'),
             dict(en='Original source dimensions and the nominal zero pose are retained without rescaling. The 1,902 mm reach describes the workspace, not the height of the model in this pose.',
                  zh='保留源文件尺寸和标称零位姿态，未调整比例。1,902 毫米臂展描述工作范围，并非模型在此姿态下的高度。'),
             dict(en='The listing gives 0.03 mm repeatability, whereas the captured maker catalogue gives ±0.05 mm. Source simulation masses total about 79.8 kg for this FT model (79.2 kg for the earlier plain model), versus the listed and maker-specified 82.1 kg. Simulation masses are not a verified product weight.',
                  zh='本页面列出的重复定位精度为 0.03 毫米，所保存的厂商目录则标为 ±0.05 毫米。此 FT 模型的源文件仿真质量合计约 79.8 千克（先前普通模型为 79.2 千克），页面及厂商规格为 82.1 千克。仿真质量不代表经核实的产品重量。'),
         ],
         claims=[
             'Pinned source guide tm_description/TM_Cobots_ROS2_Description.md: '
             '"Standard Configuration: Base robot model equipped with the integrated Eye-in-Hand Camera module"; '
             '"FT Configuration: Advanced variant featuring both the Eye-in-Hand Camera and an integrated Force-Torque (FT) Sensor." '
             'It does not identify retail standard force sensing as internal joint sensing.',
             'Pinned standard/FT macros set joint_6 origin xyz to "0.000000 -0.152950 0.000000" / '
             '"0.000000 -0.191950 0.000000", respectively: a 39 mm distal offset difference. '
             'Both contain a fixed ft_frame; that frame alone does not establish sensor geometry. '
             'FT uses its own tm25sft mesh directory.',
             'Captured maker page says "Equipped with a built-in Force Torque Sensor at the end of the robot"; '
             'catalogue p10 (first PDF page) says "Force Sensing Standard" for TM25S. '
             'The official camera-plus-FT configuration is selected as the equipment-level match to this retail description. '
             'No explicit retail SKU-to-file-name crosswalk is supplied; this limitation is disclosed, not silently resolved.',
             'Evidence quotes and hashes: robots/techman-tm25s/ft-evidence.md and '
             'review/techman-tm25s/sources/. Repeatability 0.03 vs 0.05 mm and FT source mass 79.772 vs 82.1 kg '
             '(prior plain source 79.201 kg) '
             'are disclosed discrepancies only; no listing specs or simulation masses were edited.',
         ]),
    *[dict(gri=f'techman-robot-{m}', cat='cobot', src=TM + f'{m}-nominal.urdf', variant=v, author='Techman Robot (tmr_ros2)', origin='maker')
      for m, v in (('tm5-700', 'TM5-700'), ('tm5-900', 'TM5-900'), ('tm12', 'TM12'), ('tm14', 'TM14'), ('tm16', 'TM16'), ('tm20', 'TM20'))],
    # Dobot's README explicitly identifies the education E6 as ME6.
    dict(gri='dobot-magician-e6', cat='education', src=DOBOT + 'me6_robot.urdf',
         variant='Magician E6 (ME6), bare six-axis arm', author='Dobot (DOBOT_6Axis_ROS2_V4)',
         origin='maker', license='MIT', license_file='LICENSE',
         ref_pages=['https://www.dobot-robots.com/products/education/magician-e6.html'],
         opts=dict(parts={'^base_link$': 'base', '^Link[123]$': 'arm', '^Link[456]$': 'wrist'})),
    # Dobot (DOBOT_6Axis_ROS2_V4, MIT) - README: "CR Series: CR3, CR5, CR7, CR10, CR12, CR16, CR20, CR30H"
    *[dict(gri=f'dobot-{g}', cat='cobot', src=DOBOT + f'{f}_robot.urdf', variant=v, author='Dobot (DOBOT_6Axis_ROS2_V4)', origin='maker')
      for g, f, v in (('cr3', 'cr3', 'CR3'), ('cr5', 'cr5', 'CR5'), ('cr7', 'cr7', 'CR7'), ('cr10', 'cr10', 'CR10'), ('cr12', 'cr12', 'CR12'),
                      ('cr-30h', 'cr30h', 'CR30H'), ('cr5af', 'cr5af', 'CR5AF'), ('cr10af', 'cr10af', 'CR10AF'),
                      ('cr20af', 'cr20af', 'CR20AF'), ('nova-2', 'nova2', 'Nova 2'), ('nova-5', 'nova5', 'Nova 5'))],
    dict(gri='dobot-cr16', cat='cobot', src=DOBOT + 'cr16_robot.urdf',
         variant='CR16 — maker bare six-axis arm (not CR16A or CR16LA)',
         author='Dobot (DOBOT_6Axis_ROS2_V4)', origin='maker',
         license='MIT', license_file='LICENSE',
         ref_pages=['https://de.dobot-robots.com/products/cr-series/cr16.html',
                    'https://de.dobot-robots.com/media/upload/cr/size-cr16.jpg'],
         ref_images=[dict(url='https://de.dobot-robots.com/media/upload/cr-list/lists/cr16-ys(1).png',
                          page='https://de.dobot-robots.com/products/cr-series/cr16.html',
                          note='Official bare-arm product image visibly marked DOBOT CR16; no payload tooling.')],
         claims=['The maker CR16 page identifies 16 kg payload, 1000 mm working radius and 1223 mm maximum reach. '
                 'Its dimensioned drawing matches source offsets of 176.5, 512, 363 and 125 mm; '
                 '512 + 363 + 125 = 1000 mm. The pinned cr16_robot.urdf contains six revolute joints and '
                 'seven visual meshes, with one additional fixed dummy-root joint.',
                 'The repository root LICENSE is MIT, Copyright 2026 Dobot, and covers the supplied CR16 assets. '
                 'All seven referenced STL files were checked; none is an identical copy of its corresponding '
                 'CR10 mesh. Original source geometry, transforms and joint limits are retained.'],
         limits=(dict(en='Shows the bare CR16 arm, not CR16A or CR16LA. Controller, cables, optional SafeSkin and '
                         'end-effector tooling are not represented.',
                      zh='展示CR16裸臂，而非CR16A或CR16LA；不包含控制器、线缆、选配SafeSkin或末端工具。'),
                 dict(en='Unscaled zero-pose geometry measures approximately 231.8 × 395.0 × 1231.8 mm; '
                         'the maker drawing gives 1223 mm upright height. The source terminal joint offset is '
                         '108.4 mm versus 111.4 mm in the drawing. These differences have not been corrected.',
                      zh='未经缩放的零位几何约为231.8×395.0×1231.8毫米，厂家图纸直立高度为1223毫米。'
                         '源模型末端关节偏移为108.4毫米，图纸为111.4毫米；未修正这些差异。'),
                 dict(en='Source J3 limits are approximately ±163.9°, versus the maker’s ±160°. Source velocity '
                         'limits are approximately 179.9°/s for J1–J2 and 222.9°/s for J3–J6, versus the maker’s '
                         '120°/s and 180°/s. Simulation limits are retained and are not physical operating specifications.',
                      zh='源模型J3限位约为±163.9°，厂家规格为±160°。源模型J1–J2速度限值约179.9°/秒，'
                         'J3–J6约222.9°/秒，厂家分别为120°/秒和180°/秒。保留仿真限值，不作为实际运行规格。'))),
    # Held: CR6AL. Its meshes in DOBOT_6Axis_ROS2_V4 are byte-identical copies of the CR10 meshes, while its
    # joint offsets belong to another layout, so the links float apart (independent visual review, 2 Dec 2026).
    # Dobot desktop arms (MIT, Dobot's own MG400_ROS and M1Pro-ROS). The MG400 is a parallel-link arm: its file
    # cuts the linkage open and couples the passive links to the motors with mimic joints, which keep the
    # parallel bars and the level end plate as on the real arm, so all four axes move.
    *[dict(gri=f'dobot-{g}', cat='cobot', src=f'git:https://github.com/Dobot-Arm/{repo}@{sha}:{p}_description/urdf/{p}_description.urdf',
           variant=f'{name} (Dobot model file {p}_description)', author=f'Dobot ({repo})', origin='maker',
           opts={'parts': parts, **opts}, limits=limits,
           claims=[f'The licence file at the root of Dobot-Arm/{repo} (commit {sha[:7]}) is the MIT licence, "Copyright (c) 2022 Dobot". '
                   f'{p}_description/package.xml still holds the SolidWorks-to-URDF exporter template: author "TODO", maintainer "TODO@email.com" '
                   f'and licence "BSD", the exporter\'s default text: https://raw.githubusercontent.com/Dobot-Arm/{repo}/{sha}/{p}_description/package.xml',
                   SW_EXPORTER,
                   *claims])
      for g, repo, sha, p, name, parts, opts, limits, claims in (
          ('mg400', 'MG400_ROS', '2bcf6a988311096a6096a2dc4de60dc76f72e80e', 'mg400', 'MG400',
           {r'^link(1|2_1|2_2|3_1|3_2|4_2)$': 'arm', r'^link(4_1|5)$': 'wrist'}, {},
           # the file ends in a 40 mm shaft (link5.STL, 40 x 40 x 85 mm); the round tool flange is not modelled
           # (independent visual review, 2 Dec 2026)
           (dict(en="Dobot's MG400 model ends in a plain shaft: the round tool flange of the real arm is not part of it.",
                 zh='越疆的MG400模型末端为一根光轴，实物上的圆形工具法兰不包含在模型中。'),), []),
          # the file leaves J1, J2 and J4 unlimited (continuous); Dobot's product page gives their ranges
          # (independent evidence review, 2 Dec 2026). joint1 is the lift (Dobot's J3, 0-0.25 m in the file).
          ('m1-pro', 'M1Pro-ROS', '561c9ceb55d7d94de9df6d684a05172330155354', 'm1pro', 'M1 Pro',
           {r'^Link[123]$': 'arm', r'^Link4$': 'flange'},
           {'joint_limits': {'joint2': (-1.4835, 1.4835), 'joint3': (-2.2689, 2.2689), 'joint4': (-6.2832, 6.2832)}}, (),
           ['Dobot\'s M1 Pro page (https://www.dobot-robots.com/products/dobot-series/m1-pro.html) gives "Range of Motion J1 ±85° J2 ±130° '
            'J3 5 mm ~ 245 mm J4 ±360°". In the file, joint2 turns the first arm link on the column (Dobot J1), joint3 the second link '
            '(J2), joint1 is the vertical lift (J3) and joint4 the end shaft (J4); GRI applies these ranges because the file marks the '
            'three rotary joints as continuous.']))],
    # FANUC (fanuc_description, Apache-2.0; REUSE layout with LICENSES/)
    dict(gri='fanuc-crx-25ia', cat='cobot', src=FANUC + 'crx30ia.urdf.xacro',
         variant='CRX-25iA (official shared CRX-30iA description)',
         author='FANUC (fanuc_description)', origin='maker',
         license='Apache-2.0', license_file='LICENSES/Apache-2.0.txt',
         ref_pages=[
             'https://github.com/FANUC-CORPORATION/fanuc_description/issues/10#issuecomment-4250073416',
             'https://github.com/FANUC-CORPORATION/fanuc_driver_doc/blob/e295d229138cb4dd0f0ffa80075f2bcce281c812/docs/environment/supported_models.md',
         ],
         claims=[
             'FANUC maintainer fanuc-ros-maintainer01 explicitly states: "You can use the CRX-30iA URDF files as the official ones for CRX-25iA." '
             'The pinned supported-models table maps CRX-30iA (CRX-25iA) to crx30ia; neither the listing nor that mapping says CRX-25iA/L.',
             'The source has seven visual links and six revolute joints. Its world-to-base 0.75 m attachment offset is retained on import; '
             'standard grounding translates geometry and joint origins together, without adding a pedestal or altering relative link transforms.',
         ],
         limits=[
             dict(en="FANUC designates its CRX-30iA model files as the official description for CRX-25iA. This viewer uses that shared description; it does not assign a 30 kg payload rating to this listing.",
                  zh='FANUC 指定 CRX-30iA 模型文件作为 CRX-25iA 的官方描述。本视图采用该共享模型，并不据此将本产品的额定负载认定为 30 千克。'),
             dict(en="The six joints use FANUC's shared description and its published model limits. This is a geometry viewer, not a validated controller or a guarantee of every CRX-25iA production revision's appearance or operating limits. No gripper, controller or pedestal is shown.",
                  zh='六个关节采用 FANUC 共享模型及其模型关节限位。本视图用于展示几何结构，并非经验证的控制器，也不保证对应所有 CRX-25iA 生产版本的外观或运行限位。模型不含夹爪、控制柜或底座支架。'),
         ]),
    *[dict(gri=f'fanuc-{g}', cat='cobot', src=FANUC + f'{f}.urdf.xacro', variant=v, author='FANUC (fanuc_description)', origin='maker',
           license='Apache-2.0', license_file='LICENSES/Apache-2.0.txt')
      for g, f, v in (('crx-10ia', 'crx10ia', 'CRX-10iA'), ('crx-10ia-l', 'crx10ia_l', 'CRX-10iA/L'), ('crx-20ia-l', 'crx20ia_l', 'CRX-20iA/L'),
                      ('crx-30ia', 'crx30ia', 'CRX-30iA'))],
    # GRI lists these as families; the specs on each listing come from one variant's FANUC page, so that variant is built
    *[dict(gri=f'fanuc-{g}', cat='industrial-arm', src=FANUC_ALL + f, variant=v, author='FANUC (fanuc_description)', origin='maker',
           license='Apache-2.0', license_file='LICENSES/Apache-2.0.txt')
      for g, f, v in (('lr-mate-200id', 'fanuc_lrmate_description/robot/lrmate200id.urdf.xacro', 'LR Mate 200iD (7 kg, 717 mm)'),
                      ('r-2000ic', 'fanuc_r2000_description/robot/r2000ic_165f.urdf.xacro', 'R-2000iC/165F (the variant whose specs the listing shows)'),
                      ('m-10id', 'fanuc_m10_description/robot/m10_12_14d.urdf.xacro', 'M-10iD/12 (the variant whose specs the listing shows)'),
                      ('m-20id', 'fanuc_m20_description/robot/m20_25_18d.urdf.xacro', 'M-20iD/25 (the variant whose specs the listing shows)'))],
    # Exact FANUC robot descriptions. Food/Clean uses the fc file, not the standard arm.
    *[dict(gri=f'fanuc-{g}', cat='cobot' if g.startswith('crx-') else 'industrial-arm',
           src=FANUC_ALL + file, variant=name, author='FANUC (fanuc_description)', origin='maker',
           limits=([dict(en="FANUC’s engineering model shows the black and red drive housings without the yellow lower-joint cover seen in the product photo.",
                         zh="发那科工程模型未包含产品照片中的黄色下关节罩，可见黑红色驱动器外壳。")]
                   if g in ('m-20-12-23d', 'm-20-35-18d') else
                   [dict(en=FANUC_DETAILS[g][1], zh=FANUC_DETAILS[g][2])] if g in FANUC_DETAILS else []),
           photo_resolution=([dict(part=part, kind='c', note='The maker description omits the outer yellow cover. The exposed lower drive housings are disclosed next to the viewer.')
                              for part in (['Lower joint and cover'] if g == 'm-20-12-23d' else
                                           ['Lower rotating body and joint housing', 'Lower-joint cover'])]
                             if g in ('m-20-12-23d', 'm-20-35-18d') else
                             [dict(part=part, kind='c', note=FANUC_DETAILS[g][1])
                              for part in ([FANUC_DETAILS[g][0], 'Covers'] if g == 'r-2000-125f-31e' else [FANUC_DETAILS[g][0]])]
                             if g in FANUC_DETAILS else []),
           license='Apache-2.0', license_file='LICENSES/Apache-2.0.txt')
      for g, file, name in (
          ('crx-3ia', 'fanuc_crx_description/robot/crx3ia.urdf.xacro', 'CRX-3iA'),
          ('lr-mate-10-11a', 'fanuc_lrmate_description/robot/lrmate10_11a.urdf.xacro', 'LR Mate/10-11A'),
          ('lr-mate-10-11a-food-clean', 'fanuc_lrmate_description/robot/lrmate10_11afc.urdf.xacro', 'LR Mate/10-11A Food/Clean'),
          ('lr-mate-25-19a', 'fanuc_lrmate_description/robot/lrmate25_19a.urdf.xacro', 'LR Mate/25-19A'),
          ('lr-mate-25-19a-food-clean', 'fanuc_lrmate_description/robot/lrmate25_19afc.urdf.xacro', 'LR Mate/25-19A Food/Clean'),
          ('lr-mate-35-14a', 'fanuc_lrmate_description/robot/lrmate35_14a.urdf.xacro', 'LR Mate/35-14A'),
          ('m-10-16-11d', 'fanuc_m10_description/robot/m10_16_11d.urdf.xacro', 'M-10/16-11D'),
          ('m-10-8-20d', 'fanuc_m10_description/robot/m10_8_20d.urdf.xacro', 'M-10/8-20D'),
          ('m-20-12-23d', 'fanuc_m20_description/robot/m20_12_23d.urdf.xacro', 'M-20/12-23D'),
          ('m-20-35-18d', 'fanuc_m20_description/robot/m20_35_18d.urdf.xacro', 'M-20/35-18D'),
          ('m-710ic-12l', 'fanuc_m710_description/robot/m710ic_12l.urdf.xacro', 'M-710iC/12L'),
          ('m-710ic-20l', 'fanuc_m710_description/robot/m710ic_20l.urdf.xacro', 'M-710iC/20L'),
          ('m-710ic-20m', 'fanuc_m710_description/robot/m710ic_20m.urdf.xacro', 'M-710iC/20M'),
          ('m-710ic-50e', 'fanuc_m710_description/robot/m710ic_50e.urdf.xacro', 'M-710iC/50E'),
          ('m-710ic-50s', 'fanuc_m710_description/robot/m710ic_50s.urdf.xacro', 'M-710iC/50S'),
          ('m-710id-50m', 'fanuc_m710_description/robot/m710id_50m.urdf.xacro', 'M-710iD/50M'),
          ('m-710id-70', 'fanuc_m710_description/robot/m710id_70.urdf.xacro', 'M-710iD/70'),
          ('m-800-60-20b', 'fanuc_m800_description/robot/m800_60_20b.urdf.xacro', 'M-800/60-20B'),
          ('m-810-190-20b', 'fanuc_m810_description/robot/m810_190_20b.urdf.xacro', 'M-810/190-20B'),
          ('m-810-270-27b', 'fanuc_m810_description/robot/m810_270_27b.urdf.xacro', 'M-810/270-27B'),
          ('r-1000ia-130f', 'fanuc_r1000ia_description/robot/r1000ia_130f.urdf.xacro', 'R-1000iA/130F'),
          ('r-1000ia-80f', 'fanuc_r1000ia_description/robot/r1000ia_80f.urdf.xacro', 'R-1000iA/80F'),
          ('r-2000-120r-39e', 'fanuc_r2000_description/robot/r2000_120r_39e.urdf.xacro', 'R-2000/120R-39E'),
          ('r-2000-125f-31e', 'fanuc_r2000_description/robot/r2000_125f_31e.urdf.xacro', 'R-2000/125F-31E'),
          ('r-2000-180f-27e', 'fanuc_r2000_description/robot/r2000_180f_27e.urdf.xacro', 'R-2000/180F-27E'),
          ('r-2000-210f-31e', 'fanuc_r2000_description/robot/r2000_210f_31e.urdf.xacro', 'R-2000/210F-31E'),
          ('r-2000-210r-31e', 'fanuc_r2000_description/robot/r2000_210r_31e.urdf.xacro', 'R-2000/210R-31E'),
          ('r-2000-225f-27e', 'fanuc_r2000_description/robot/r2000_225f_27e.urdf.xacro', 'R-2000/225F-27E'),
          ('r-2000-270r-31e', 'fanuc_r2000_description/robot/r2000_270r_31e.urdf.xacro', 'R-2000/270R-31E'),
          ('r-2000-300f-27e', 'fanuc_r2000_description/robot/r2000_300f_27e.urdf.xacro', 'R-2000/300F-27E'),
          ('r-2000id-100fh', 'fanuc_r2000_description/robot/r2000id_100fh.urdf.xacro', 'R-2000iD/100FH'),
          ('r-2000id-165fh', 'fanuc_r2000_description/robot/r2000id_165fh.urdf.xacro', 'R-2000iD/165FH'),
          ('r-2000id-210fh', 'fanuc_r2000_description/robot/r2000id_210fh.urdf.xacro', 'R-2000iD/210FH'),
      )],
    # Epson uses rb_model for the limits and mesh paths as well as the robot file.
    *[dict(gri=f'epson-robots-{family.lower()}-{model.lower()}', cat='industrial-arm',
           src='git:https://github.com/Epson-Robots/epson-robot-ros2@9b3cdb3acf633f61affcb91a473b272950b718b2:'
               f'epson_robot_description/models/{model}/urdf/epson_robot.urdf.xacro',
           variant=f'{family} {model}', author='Epson (epson_robot_description)', origin='maker',
           license='Apache-2.0', license_file=['LICENSE', 'NOTICE.txt'],
           limits=([dict(en="The overhead cable is grouped with the arm in the parts view. Its protective hose is shown as a smooth loop without ribs.",
                         zh="在部件视图中，顶部线缆与机械臂归为一组。保护套管以光滑弧线表示，未展示波纹。")] if model.startswith('GX4-') else []),
           photo_resolution=([dict(part=part, kind='c', note='The hose ribs are omitted in the supplied mesh and this is disclosed.')
                              for part in ('Overhead protective hose', 'Overhead hose')]
                             if model.startswith('GX4-') else []),
           opts=dict(xacro_args=dict(rb_model=model),
                     **(dict(shared_visual=dict(parent='j3_link', child='j4_link')) if model.startswith('GX4-') else {}),
                     parts={r'^j[12]_link$': 'arm', r'^j[34]_link$': 'flange'} if family == 'SCARA' else {}))
      for family, models in (
          ('SCARA', ('GX4-C251S', 'GX4-C301S', 'GX4-C351S', 'RS4-C351S', 'RS6-C552S')),
          ('ProSix', ('CX4-A601S', 'CX7-A701S', 'CX7-A901S')),
      ) for model in models],
    # ROKAE (rokae_ros2, Apache-2.0)
    dict(gri='rokae-sr3-3-0-7c', cat='cobot', src=ROKAE + 'xMateSR3.urdf.xacro', variant='xMate SR3', author='ROKAE (rokae_ros2)', origin='maker'),
    dict(gri='rokae-sr5-5-0-9c', cat='cobot', src=ROKAE + 'xMateSR5.urdf.xacro', variant='xMate SR5', author='ROKAE (rokae_ros2)', origin='maker'),
    # ROKAE CR series: the repository's xMateCR<n> files are the 6-axis CR models. Each file's link
    # lengths give the reach in ROKAE's comparison table (e.g. CR12: sqrt((0.76 + 0.54 + 0.127)^2 +
    # 0.15^2) = 1.435 m vs 1434 mm). Not used: xMateCR7 (its links add up to about 1.2 m, while the
    # CR7-7/0.98C reaches 988 mm, so the file may be an earlier CR7) and the 5-axis CR20 versions.
    # Held: xMateCR35. Its header names the CR35-4519C (CR35-45/1.9C, 1947 mm), while its link
    # lengths give the 2246 mm of the CR35-35/2.2C, so the file cannot be matched to either listing
    # (independent evidence review, 1 Dec 2026).
    *[dict(gri=f'rokae-{g}', cat='cobot', src=ROKAE + f'xMate{f}.urdf.xacro',
           variant=f'{name} (ROKAE model file xMate{f})', author='ROKAE (rokae_ros2)', origin='maker',
           ref_pages=['https://www.rokae.com/cn/product/1/xMateCobots.html'],
           # the comparison cards on ROKAE's page carry one image per model (img title = model name)
           ref_images=[dict(url=f'https://www.rokae.com/public/uploads/{img}.png',
                            page='https://www.rokae.com/cn/product/1/xMateCobots.html',
                            note=f"ROKAE's product image of the {name} (comparison card titled '{name}' on the maker's page)")],
           claims=[f"ROKAE's comparison table on https://www.rokae.com/cn/product/1/xMateCobots.html lists "
                   f"'{name}' with {reach} mm reach (臂展范围) and 6 axes. In rokae_description/urdf/xMate{f}.urdf.xacro "
                   f"at the pinned commit the joint offsets are upper arm {a} m, forearm {b} m, wrist {c} m "
                   f"sideways and {d} m to the flange: sqrt(({a} + {b} + {d})^2 + {c}^2) = "
                   f"{((a + b + d) ** 2 + c ** 2) ** 0.5:.3f} m."])
      for g, f, name, reach, a, b, c, d, img in (
          ('cr12-12-1-4c', 'CR12', 'CR12-12/1.4C', 1434, 0.76, 0.54, 0.15, 0.127, '20240307/6f0b7cbddb043cd1c95a3ef5a3f1b42e'),
          ('cr18-18-1-0c', 'CR18', 'CR18-18/1.0C', 1062, 0.52, 0.405, 0.15, 0.127, '20240307/84ae9cc29587eb4725c7a47fad9f82f4'),
          ('cr20-20-1-8c', 'CR20', 'CR20-20/1.8C', 1798, 0.9, 0.75, 0.17, 0.14, '20240307/f3efc579eb673772e16670de91da120a'))],
    # KUKA (kuka_robot_descriptions, Apache-2.0; formerly kroshu/, package.xml maintainers have @kuka.com
    # addresses). Only exact type matches: F (foundry), HO, CR, C01 and PA versions are separate products.
    # Pose: the initial joint positions in KUKA's ros2_control xacro (A2 -90 deg, A3 +90 deg, KUKA's home).
    # Colours: the Blender-exported meshes store linear values (1 0.0999 0 is sRGB 255/89/0, KUKA orange;
    # 0.0331 is sRGB 51 grey), so they are converted to the display values GRI packages store.
    # KR 16 R2010-2: KUKA's product page shows only the newer KR CYBERTECH (-3) family, so the visual reviewer could not
    # confirm the type (30 Nov 2026); KUKA's KR CYBERTECH brochure has a photo of the -2 generation it belongs to.
    *[dict(gri=f'kuka-{g}', cat=c, src=KUKA + f, variant=v, author='KUKA (kuka_robot_descriptions)', origin='maker',
           opts=dict(cfg='ros2_control', colours_linear=True), **KUKA_REFS.get(g, {}))
      for g, c, f, v in (('kr-20-r3100', 'industrial-arm', 'kuka_iontec_support/urdf/kr20_r3100.urdf.xacro', 'KR 20 R3100'),
                         ('kr-35-r1840-3', 'industrial-arm', 'kuka_cybertech_support/urdf/kr35_r1840_3.urdf.xacro', 'KR 35 R1840-3'),
                         ('kr-8-r2100-2-arc-hw', 'industrial-arm', 'kuka_cybertech_support/urdf/kr8_r2100_2_arc_hw.urdf.xacro', 'KR 8 R2100-2 arc HW'),
                         ('kr-16-r2010-2', 'industrial-arm', 'kuka_cybertech_support/urdf/kr16_r2010_2.urdf.xacro', 'KR 16 R2010-2'),
                         ('kr-340-r3400-2', 'industrial-arm', 'kuka_fortec_support/urdf/kr340_r3400_2.urdf.xacro', 'KR 340 R3400-2'),
                         ('lbr-iisy-3-r760', 'cobot', 'kuka_lbr_iisy_support/urdf/lbr_iisy3_r760.urdf.xacro', 'LBR iisy 3 R760'),
                         ('lbr-iisy-8-r930', 'cobot', 'kuka_lbr_iisy_support/urdf/lbr_iisy8_r930.urdf.xacro', 'LBR iisy 8 R930'),
                         ('lbr-iisy-11-r1300', 'cobot', 'kuka_lbr_iisy_support/urdf/lbr_iisy11_r1300.urdf.xacro', 'LBR iisy 11 R1300'),
                         ('lbr-iisy-15-r930', 'cobot', 'kuka_lbr_iisy_support/urdf/lbr_iisy15_r930.urdf.xacro', 'LBR iisy 15 R930'))],
    # KUKA family listings: one documented type each (KR QUANTEC: the listing's 120 kg / 2701 mm are the KR 120 R2700-2;
    # KR FORTEC: 340 kg; KR CYBERTECH: 35 kg; KR AGILUS: the 1101 mm top reach), named in the variant and the limitation.
    *[dict(gri=f'kuka-{g}', cat='industrial-arm', src=KUKA + f, variant=f'{v} (one type of the {fam} family)',
           author='KUKA (kuka_robot_descriptions)', origin='maker', opts=dict(cfg='ros2_control', colours_linear=True),
           limits=(dict(en=f'KUKA builds the {fam} in several payload and reach types; this model shows the {v}, so its size can differ from the figures listed for the family.',
                        zh=f'库卡{fam}系列有多种负载和臂展型号；此模型展示的是{v}，尺寸可能与该系列列出的数据不同。'),))
      for g, fam, f, v in (('kr-quantec', 'KR QUANTEC', 'kuka_quantec_support/urdf/kr120_r2700_2.urdf.xacro', 'KR 120 R2700-2'),
                           ('kr-fortec', 'KR FORTEC', 'kuka_fortec_support/urdf/kr340_r3400_2.urdf.xacro', 'KR 340 R3400-2'),
                           ('kr-cybertech', 'KR CYBERTECH', 'kuka_cybertech_support/urdf/kr35_r1840_3.urdf.xacro', 'KR 35 R1840-3'),
                           ('kr-agilus', 'KR AGILUS', 'kuka_agilus_support/urdf/kr10_r1100_2.urdf.xacro', 'KR 10 R1100-2'))],
    # Rainbow Robotics (rbpodo_ros2, Apache-2.0, maintained by Rainbow Robotics). Each product page offers drawings of an
    # "E-Version" (control box CB04/CB05) and a "U-Version" (CB06-CB08); the U files exist for every listed model, so we use
    # them throughout. No file for the RB6-920.
    *[dict(gri=f'rainbow-robotics-{g}', cat='cobot', src=RAINBOW + f'robots/{f}.urdf', variant=f'{v}, U-Version (Rainbow model file "{f}")',
           author='Rainbow Robotics (rbpodo_ros2)', origin='maker', ref_pages=[f'https://rainbow-robotics.com/products/{g}/'],
           claims=['Rainbow Robotics names its U-Version files with the suffix "_u": the README next to the file '
                   'rb3_1200e_u is titled "# RB3 1200E (U-Version)" (https://raw.githubusercontent.com/RainbowRobotics/'
                   'rbpodo_ros2/5e8294a985e7ce5e20e70564c2681130afc5f502/rbpodo_description/robots/rb3_1200e_u/README.md).'],
           **({'limits': RB3_1200_NOTE} if g == 'rb3-1200' else {}))
      for g, f in (('rb3-730', 'rb3_730es_u'), ('rb3-1200', 'rb3_1200e_u'), ('rb5-850', 'rb5_850e_u'), ('rb6-1700', 'rb6_1700e_u'),
                   ('rb10-1300', 'rb10_1300e_u'), ('rb16-900', 'rb16_900e_u'), ('rb20-1800', 'rb20_1800e_u'),
                   ('rb20-1900', 'rb20_1900es_u'), ('rb30-1400', 'rb30_1400es_u'))
      for v in [g.upper()]],
    # Yaskawa Motoman (official ROS 2 support packages). The COLLADA meshes carry Yaskawa's colours (light grey covers,
    # dark blue parts); the xacros paint every link plain blue, so the mesh colours are kept, as RViz shows them.
    dict(gri='yaskawa-motoman-hc10dtp', cat='cobot', src=YASKAWA + 'motoman_hc10_support/urdf/hc10dtp_b00.xacro',
         variant='HC10DTP (Yaskawa model file "hc10dtp_b00")', author='Yaskawa (motoman_ros2_support_packages)', origin='maker',
         declared_license=YASKAWA_LICENCE, opts={'mesh_colours': True},
         ref_pages=['https://www.motoman.com/en-us/products/robots/collaborative/hc-series/hc10dtp']),
    # Yaskawa industrial arms with an exactly named file in the same repository (1 Dec 2026). The GRI listings'
    # reach was Yaskawa's vertical reach and has been corrected to the horizontal reach (curated files).
    *[dict(gri=f'yaskawa-motoman-{m.replace("_", "-")}', cat='industrial-arm', src=YASKAWA + f'{pkg}/urdf/{m}.xacro',
           variant=f'{name} (Yaskawa model file "{m}")', author='Yaskawa (motoman_ros2_support_packages)', origin='maker',
           declared_license=YASKAWA_LICENCE, opts={'mesh_colours': True},
           ref_pages=[f'https://www.motoman.com/en-us/products/robots/{page}'],
           **({'claims': YASKAWA_CLAIMS[m]} if m in YASKAWA_CLAIMS else {}))
      for m, pkg, name, page in (
          ('gp4', 'motoman_gp4_support', 'GP4', 'industrial/assembly-handling/gp-series/gp4'),
          ('gp7', 'motoman_gp7_support', 'GP7', 'industrial/assembly-handling/gp-series/gp7'),
          ('gp8', 'motoman_gp8_support', 'GP8', 'industrial/assembly-handling/gp-series/gp8'),
          ('gp8l', 'motoman_gp8l_support', 'GP8L', 'industrial/assembly-handling/gp-series/gp8l'),
          ('gp12', 'motoman_gp12_support', 'GP12', 'industrial/assembly-handling/gp-series/gp12'),
          ('gp20hl', 'motoman_gp20hl_support', 'GP20HL', 'industrial/assembly-handling/gp-series/gp20hl'),
          ('gp25', 'motoman_gp25_support', 'GP25', 'industrial/assembly-handling/gp-series/gp25'),
          ('gp25_12', 'motoman_gp25_support', 'GP25-12', 'industrial/assembly-handling/gp-series/gp25-12'),
          ('gp35l', 'motoman_gp35l_support', 'GP35L', 'industrial/assembly-handling/gp-series/gp35l'),
          ('gp50', 'motoman_gp50_support', 'GP50', 'industrial/assembly-handling/gp-series/gp50'),
          ('gp70l', 'motoman_gp70l_support', 'GP70L', 'industrial/assembly-handling/gp-series/gp70l'),
          ('gp88', 'motoman_gp88_support', 'GP88', 'industrial/assembly-handling/gp-series/gp88'),
          ('gp110', 'motoman_gp110_support', 'GP110', 'industrial/assembly-handling/gp-series/gp110'),
          ('gp165r', 'motoman_gp165r_support', 'GP165R', 'industrial/assembly-handling/gp-series/gp165r'),
          ('gp180', 'motoman_gp180_support', 'GP180', 'industrial/assembly-handling/gp-series/gp180'),
          ('gp180_120', 'motoman_gp180_support', 'GP180-120', 'industrial/assembly-handling/gp-series/gp180-120'),
          ('gp200r', 'motoman_gp200r_support', 'GP200R', 'industrial/assembly-handling/gp-series/gp200r'),
          ('gp215', 'motoman_gp215_support', 'GP215', 'industrial/assembly-handling/gp-series/gp215'),
          ('gp225', 'motoman_gp225_support', 'GP225', 'industrial/assembly-handling/gp-series/gp225'),
          ('gp250', 'motoman_gp250_support', 'GP250', 'industrial/assembly-handling/gp-series/gp250'),
          ('ar2010', 'motoman_ar2010_support', 'AR2010', 'industrial/welding-cutting/ar-series/ar2010'),
          ('motomini', 'motoman_motomini_support', 'MotoMINI', 'industrial-robots/assembly-handling/motomini-series/motomini'),
          ('mpx1950', 'motoman_mpx1950_support', 'MPX1950', 'industrial/painting-dispensing/mpx-series/mpx1950'),
          ('hc30pl', 'motoman_hc20_support', 'HC30PL', 'collaborative/hc-series/hc30pl'))],
    # Astribot (official descriptions, Apache-2.0; manifest.json of release v2.1.2: "license_clearance": "approved").
    # Meshes are Git LFS objects: run `git lfs pull --include "astribot_s1/**"` in the cached clone.
    dict(gri='astribot-s1', cat='humanoid', src=ASTRIBOT + 'astribot_s1/model/mjcf/robot/s1.xml',
         variant='Astribot S1 (Astribot model file s1.xml, release v2.1.2)', author='Astribot (astribot_descriptions)', origin='maker',
         # The wheeled chassis is the base, not the torso (independent visual review, 30 Nov 2026).
         opts=dict(parts={r'^(chassis_base|wheel_\w+)$': 'base'}),
         ref_pages=['https://www.astribot.com/']),
    # Robotiq (robotiq/robotiq-ros, BSD-3-Clause). Default stroke 50 mm = the standard Hand-E. Both notices ship:
    # the repository's (Robotiq 2026) and the grippers/ package's (PickNik Robotics 2022); the independent evidence
    # review of 30 Nov 2026 found the first one missing.
    dict(gri='robotiq-hand-e', cat='dexterous-hand', src=ROBOTIQ + 'grippers/robotiq_description/urdf/robotiq_hand_e_gripper.urdf.xacro',
         variant='Hand-E, 50 mm stroke (Robotiq model file "robotiq_hand_e_gripper")', author='Robotiq (robotiq-ros)', origin='maker',
         license_file=['LICENSE', 'grippers/LICENSE'], opts=dict(upright=True), ref_pages=['https://robotiq.com/products/adaptive-grippers']),
    # Hello Robot (stretch4_urdf, Clear BSD). Model SE4, batch "francis", tool "eoa_wrist_dw4_tool_sg4": the only
    # supported options listed in the README.
    dict(gri='hello-robot-stretch-4', cat='mobile-manipulator', src=STRETCH4 + 'stretch4_urdf/SE4.xacro',
         variant='Stretch 4 with the SG4 gripper (Hello Robot model SE4, batch "francis")', author='Hello Robot (stretch4_urdf)',
         origin='maker', license_file='LICENSE.md', refs=['.gitbook/assets/stretch4_robot_model.png'],
         ref_pages=['https://docs.hello-robot.com/stretch4-hardware-guide/stretch-4-hardware-guide'],
         opts=dict(xacro_args={'batch': 'francis', 'tool': 'eoa_wrist_dw4_tool_sg4', 'pkg_path': '{repo}/stretch4_urdf'})),
    # RobotEra (roboterax/models, BSD-3-Clause): 55 joints incl. two 12-DoF XHAND1 hands, as in the listing.
    # Pose: the README's "fully upright" leg angles (hip pitch 30, knee -60, ankle pitch 30 degrees).
    dict(gri='robotera-star1', cat='humanoid', src=ROBOTERA + 'star1/urdf/l3_with_hand_fixedpin_xml.urdf',
         variant='STAR1 with XHAND1 hands, upright pose (RobotEra model file "l3_with_hand_fixedpin_xml")',
         author='RobotEra (roboterax/models)', origin='maker', refs=['images/upright.png'],
         opts=dict(cfg={f'{s}_{j}': v for s in ('left', 'right')
                        for j, v in (('hip_pitch_joint', 0.5236), ('knee_joint', -1.0472), ('ankle_pitch_joint', 0.5236))})),
    # Staubli TX2-60 / TX2-90 standard arms (the listings show the standard reach: 670 mm, 1000 mm).
    *[dict(gri=f'staubli-tx2-{n}', cat='industrial-arm', src=STAUBLI + f'staubli_tx2_{n}_support/urdf/tx2_{n}.xacro',
           variant=f'TX2-{n} (ROS-Industrial model file "tx2_{n}")', author=f'ROS-Industrial (staubli_tx2_{n}_support)',
           origin='community', opts=dict(packages=STAUBLI_RES),
           ref_pages=[f'https://www.staubli.com/global/en/robotics/products/industrial-robots/6-axis/tx2-{n}.html'],
           # staubli.com answers 403 to the reference collector and GRI has no TX2-60 photo: the TX2-90 listing photo
           # shows the same TX2 generation (independent visual review, 30 Nov 2026, could not place the generation).
           ref_images=[dict(url=TX2_90_PHOTO, page='https://www.staubli.com/global/en/robotics/products/industrial-robots/6-axis/tx2.html',
                            note='Staubli TX2-90, the larger sibling of the same TX2 generation; the TX2-60 has the same link design at a smaller size')]
           if n == '60' else [])
      for n in ('60', '90')],
    # ABB: GRI lists the families; each model is one documented version, named in the variant and the limitation.
    *[dict(gri=g, cat='industrial-arm', src=ABB + f'abb_{fam.lower().replace(" ", "")}_support/urdf/{f}.xacro',
           variant=f'{v} (ROS-Industrial model file "{f}")', author=f'ROS-Industrial (abb_{fam.lower().replace(" ", "")}_support)',
           origin='community', declared_license=ABB_LICENCE, limits=(ABB_FAMILY(fam, v),))
      # IRB 2600 is not used: its link_6 visual (meshes/irb2600_12_165/visual/link_6.stl, shared by both IRB 2600
      # files) is a 0.63 m disk, not the tool flange (independent visual review, 30 Nov 2026; see upstream-proposals.md).
      for g, fam, f, v in (('abb-irb-4600', 'IRB 4600', 'irb4600_60_205', 'IRB 4600-60/2.05'),
                           ('abb-irb-6700', 'IRB 6700', 'irb6700_235_265', 'IRB 6700-235/2.65'))],
    # IRB 2600 family representative: live listing explicitly combines family maxima (20 kg / 1.85 m).
    # Unmerged ROS-Industrial PR229 corrects link_6 by 0.1; ABB 3HAC035959-001 Rev AG p61 specifies Ø63 mm.
    dict(gri='abb-irb-2600', cat='industrial-arm',
         src='git:https://github.com/gonzalocasas/abb@157c1bd0e678017814e4929538450fd6be5535ad:abb_irb2600_support/urdf/irb2600_12_185.xacro',
         variant='IRB 2600-12/1.85 (12 kg, 1.85 m; explicit family representative)',
         author='ROS-Industrial community; Gonzalo Casas (PR229 flange-scale correction)', origin='community',
         license='Apache-2.0',
         license_file=['abb_irb2600_support/LICENSE', 'abb_resources/LICENSE',
                       'abb_irb2600_support/package.xml', 'abb_resources/package.xml'],
         limits=(
             dict(en='This family listing combines maxima from different variants. This model specifically shows the standard IRB 2600-12/1.85: 12 kg payload and 1.85 m reach, not a 20 kg / 1.85 m robot, Type C, IRB 2600ID or FoundryPlus2.',
                  zh='此系列页面汇总不同型号的最大参数。本模型仅展示标准IRB 2600-12/1.85：负载12公斤、臂展1.85米，并非20公斤/1.85米型号，也不是Type C、IRB 2600ID或FoundryPlus2版本。'),
             dict(en='Community description from an unmerged ROS-Industrial contribution, not an ABB-approved model. The corrected tool flange is 63 mm in diameter. Exterior link geometry only; no controller, tooling or internal mechanisms.',
                  zh='模型来自尚未合并的ROS-Industrial社区贡献，不代表ABB认可。修正后的工具法兰直径为63毫米。仅包含连杆外形，不含控制器、工具或内部机构。'),
             dict(en='Joint motion shows standard floor-mounted ranges only; wall/tilt mounting restrictions and extended multi-turn options are not modelled. Source effort values are placeholders, not torque ratings.',
                  zh='关节运动仅展示标准落地安装范围；未模拟壁挂/倾斜安装限制或扩展多圈选项。源文件力矩值是占位值，不代表额定扭矩。')),
         ref_pages=['https://www.abb.com/global/en/areas/robotics/products/robots/articulated-robots/medium-robots/irb-2600',
                    'https://github.com/ros-industrial/abb/pull/229'],
         pdf='https://search.abb.com/library/Download.aspx?DocumentID=3HAC035959-001',
         claims=['ABB 3HAC035959-001 Rev AG: p17 identifies IRB2600-12/1.85 dimensions (900 mm lower arm, 1582 mm zero-pose top height); p16 shared dimensions 445/150/115/795/85 mm; p61 tool flange diameter 63 mm; p64 standard joint ranges; p65 working-envelope radius 1853 mm (nominal reach 1.85 m).',
                 'Live DB listing and source3343 explicitly identify a family with 20 kg and 1850 mm maxima. The generic ABB articulated-robots header photo is not exact-model identity evidence. Local original PDF, listing snapshot and source closure are in review/abb-irb-2600/sources/.']),
    # GoFa: the listing's figures (5 kg, 950 mm) are those of the CRB 15000-5/0.95; the support package carries
    # its own Apache-2.0 LICENSE.
    dict(gri='abb-robotics-gofa-crb-15000', cat='cobot', src=ABB + 'abb_crb15000_support/urdf/crb15000_5_95.xacro',
         variant='GoFa CRB 15000-5/0.95 (ROS-Industrial model file "crb15000_5_95")', author='ROS-Industrial (abb_crb15000_support)',
         origin='community', license_file='abb_crb15000_support/LICENSE',
         limits=(dict(en='ABB builds GoFa in several payload and reach versions; this model shows the CRB 15000-5/0.95, whose figures this listing gives.',
                      zh='ABB的GoFa有多种负载和臂展版本；此模型展示的是CRB 15000-5/0.95，即本页参数对应的版本。'),),
         ref_pages=['https://new.abb.com/products/robotics/robots/collaborative-robots/crb-15000']),
    # DENSO WAVE (denso_robot_ros2, maintainer fa-support@denso-wave.com): the description package.xml declares
    # Apache-2.0; the root LICENSE reproduces MIT, Apache-2.0 and BSD texts. GRI lists the HSR series (480, 550 and
    # 650 mm reach); DENSO publishes the 650 mm HSR065A1-N32.
    dict(gri='denso-robotics-hsr-series', cat='industrial-arm', src=DENSO + 'denso_robot_descriptions/urdf/denso_robot.urdf.xacro',
         variant='HSR065A1-N32, 650 mm reach (DENSO model files "hsr065a1_n32")', author='DENSO WAVE (denso_robot_ros2)',
         origin='maker', license='Apache-2.0',
         # SCARA: J1 and J2 are the two arm links, J3 the spline shaft (J4.dae is empty: the shaft rotation has no own mesh)
         opts=dict(xacro_args={'model': 'hsr065a1_n32'}, parts={r'^J[12]$': 'arm'}),
         limits=(dict(en='DENSO builds the HSR in 480, 550 and 650 mm reach versions; this model shows the 650 mm HSR065A1-N32.',
                      zh='电装HSR有480、550和650毫米三种臂展版本；此模型展示的是650毫米的HSR065A1-N32。'),),
         ref_pages=['https://www.densorobotics.com/products/hsr-series/']),
    dict(gri='denso-robotics-vsa-series', cat='industrial-arm',
         src=DENSO + 'denso_robot_descriptions/urdf/denso_robot.urdf.xacro',
         variant='VSA Series representative: VS060A3-AV6-NNN-NNN A (VS-060), 605 mm arm length',
         author='DENSO WAVE INCORPORATED', origin='maker', license='Apache-2.0',
         license_file='LICENSE',
         opts=dict(xacro_args={'model': 'vs060'}, mesh_colours=True,
                   parts={r'^base_link$': 'base', r'^J[123]$': 'arm',
                          r'^J[45]$': 'wrist', r'^J6$': 'flange'}),
         ref_pages=[
             'https://www.densorobotics.com/products/5-6-axis/vsa-series/',
             'https://www.denso-wave.com/en/robot/product/five-six/vs050-060.html',
             'https://www.denso-wave.com/fsys/en/robot/product/five-six/vs050-060/en_VS-060.pdf'],
         ref_images=[dict(
             url='https://www.denso-wave.com/imageupd/21002/38393_contents4.JPG',
             page='https://www.denso-wave.com/en/robot/product/five-six/vs050-060.html',
             note='Official VS-050/060 family photograph; use the VS-060 dimensional drawing '
                  'and the pinned VS060A3 model identifier to distinguish the 605 mm variant.')],
         claims=[
             'The published listing is VSA Series, not a reach-specific SKU. Its current specs '
             'identify six articulated axes and optional IP67 protection; no reach or payload '
             'is imposed by this model. The maker VSA page explicitly includes VS-060.',
             'The pinned model macro identifies VS060A3-AV6-NNN-NNN A. Its 305 mm first arm '
             'and 300 mm second-arm joint-center span match the maker VS-060 specification '
             'of 605 mm. Package zero-pose height is not working reach.',
             'The Xacro resolves five included macros and seven complete DAE meshes: base_link '
             'and J1 through J6. Each DAE identifies DENSO WAVE as author and has no external '
             'image dependencies. Mesh colours and source transforms are retained.',
              'All seven DAEs use an empty <unit/>. COLLADA 1.4.1 specifies meter default="1.0": '
              'https://www.khronos.org/files/collada_schema_1_4_1.xsd . The importer now respects '
              'that default without editing the source files. The earlier failed-loader diagnostic '
              'in sources/technical-checks.json is historical; sources/build-check.json records '
              'the successful seven-body, six-joint build.',
             'denso_robot_descriptions/package.xml explicitly declares Apache2.0 for the '
             'description package, maintained and authored by DENSO WAVE INCORPORATED. '
             'The entire maker root LICENSE, containing MIT, Apache-2.0 and BSD texts, '
             'is shipped byte-for-byte; no separate mesh exception was found.',
             'Source joint transforms, visual transforms and limits are unchanged. The existing '
             'manifest serializer rounds joint data to four decimals; no scale override, '
             'replacement joint limit, reconstructed part or non-maker geometry is used.'],
         limits=(dict(
             en='Shows the VS-060 (VS060A3-AV6-NNN-NNN A), 605 mm representative of the VSA '
                'Series, not every reach or protection option. The bare arm has no end effector, '
                'external controller or installation cabling; optional equipment is not inferred.',
             zh='展示VSA系列中605毫米臂长的VS-060（VS060A3-AV6-NNN-NNN A）代表型号，'
                '并非所有臂长或防护版本。裸臂不含末端工具、外置控制器或安装线缆，'
                '不推定任何选配设备。'),)),
    dict(gri='denso-robotics-cobotta', cat='cobot', src=DENSO + 'denso_robot_descriptions/urdf/denso_robot.urdf.xacro',
         variant='COBOTTA (DENSO model files "cobotta")', author='DENSO WAVE (denso_robot_ros2)',
         origin='maker', license='Apache-2.0', opts=dict(xacro_args={'model': 'cobotta'}),
         ref_pages=['https://www.densorobotics.com/products/cobotta/']),
    # PAL Robotics (pal_sea_arm, Apache-2.0): the series-elastic arm of TIAGo Pro, built as PAL's standalone arm
    # ("pal-sea-arm-standalone") with PAL's default spherical wrist and tool changer setting, without gripper or force sensor.
    # With the tool changer on, PAL's arm file only adds an empty tool frame 17 mm above link 7; the tool changer mesh in the
    # repository is not attached by any of its files (independent evidence review, 30 Nov 2026, corrected our first wording).
    dict(gri='pal-robotics-tiago-pro-arm', cat='cobot', src=PAL_SEA + 'pal_sea_arm_description/robots/pal_sea_arm.urdf.xacro',
         variant='TIAGo Pro Arm, spherical wrist, without end effector (PAL model "pal_sea_arm", standalone version)',
         author='PAL Robotics (pal_sea_arm)', origin='maker',
         opts=dict(packages=PAL_UTILS, xacro_args={'arm_type': 'pal-sea-arm-standalone', 'wrist_model': 'spherical-wrist',
                                                    'end_effector': 'no-end-effector', 'ft_sensor': 'no-ft-sensor'}),
         ref_pages=['https://pal-robotics.com/robot/arm/'],
         limits=(dict(en="PAL's arm description marks where the quick tool changer sits but does not draw it, so the flange is shown without it.",
                      zh='PAL的机械臂描述文件只标出快换装置的位置而未绘制其外形，因此法兰处不显示快换装置。'),),
         claims=['https://raw.githubusercontent.com/pal-robotics/pal_sea_arm/47558dd9cb16b7783a83b8d57acbefb4811facbd/'
                 'pal_sea_arm_description/urdf/arm/arm.urdf.xacro (section TOOL): with tool_changer (default True in '
                 'robots/pal_sea_arm.urdf.xacro) the tool link is an empty link without visual geometry, placed by '
                 'origin_joint_tool_changer (xyz 0 0 0.017 in urdf/arm/arm_properties/pal-sea-arm-standalone/arm.properties.xacro); '
                 'no file of the repository attaches meshes/pal_sea_arm_standalone/tool_changer_link.stl.',
                 'PAL Robotics page https://pal-robotics.com/robot/arm/ (TIAGo Pro Arm) lists "Total DoF 7" and '
                 '"Joint 1, 3, 5: ±∞ Joint 2, 4: -139.8°, +63.03° Joint 6: -98.0°, +172.0"; the same limits are in '
                 'https://raw.githubusercontent.com/pal-robotics/pal_sea_arm/47558dd9cb16b7783a83b8d57acbefb4811facbd/'
                 'pal_sea_arm_description/urdf/arm/arm_limits/pal-sea-arm-standalone/arm.limits.xacro (joints 2 and 4) and '
                 '.../pal-sea-arm-standalone/spherical-wrist.limits.xacro (joint 6: 172 / -98), and joints 1, 3 and 5 '
                 'are continuous in the model.']),
    dict(gri='pal-robotics-tiago-omni-base', cat='amr',
         src='git:https://github.com/pal-robotics/omni_base_robot@70fa272c16daf2147b5827948fb90bc6e30f9478:'
             'omni_base_description/robots/omni_base.urdf.xacro',
         variant='TIAGo OMNI Base — four mecanum wheels, two SICK TIM571 laser sensors',
         author='PAL Robotics', origin='maker',
          opts=dict(packages=PAL_UTILS, parts={r'^wheel_(front|rear)_(left|right)_link$': 'wheel',
                                             r'^base_(front|rear)_laser_link$': 'sensor'},
                   xacro_args={'front_laser_model': 'sick-571', 'rear_laser_model': 'sick-571',
                               'add_on_module': 'no-add-on', 'camera_model': 'no-camera'}),
         ref_pages=['https://pal-robotics.com/robot/tiago-omni-base',
                    'https://pal-robotics.com/wp-content/uploads/2024/05/TIAGo-OMNI-Base-Datasheet-2023.pdf'],
         claims=['PAL identifies TIAGo OMNI Base as a four-mecanum-wheel platform, approximately 720 × 500 × 310 mm. '
                 'The maker model instantiates four wheel/suspension units with 488 mm wheel-pair separation, '
                 'matching the dimensioned datasheet. Default sensors and no-add-on/no-camera configuration are retained.',
                 'pal_urdf_utils@f5871001173e140b48d7a41debf04cc76babf1d2/urdf/laser/sick_tim571_laser.urdf.xacro '
                 'intentionally references meshes/laser/sick_tim551.stl for the TIM571 shell.'],
         limits=(dict(en='The maker’s TIM571 laser descriptions reuse TIM551 shell geometry. No camera or raised '
                         'add-on module is fitted. The source does not identify a hardware revision or serial-number range.',
                      zh='制造商的TIM571激光雷达描述复用了TIM551外壳几何。未安装相机或增高附加模块。'
                         '源文件未注明硬件修订版本或序列号范围。'),
                 dict(en='The unscaled source assembly measures about 716 × 497 × 330 mm, versus the advertised '
                         '720 × 500 × 310 mm. The source geometry is retained without dimensional correction.',
                      zh='未缩放的源装配约为716×497×330毫米，而宣传尺寸为720×500×310毫米。'
                         '保留源几何，未进行尺寸修正。'))),
    dict(gri='robotnik-rb-vogui', cat='amr',
         src='git:https://github.com/RobotnikAutomation/robotnik_description@48b4d3cbe9c9db56cca7b6b1976890547c431d95:'
             'robots/rbvogui/rbvogui.urdf.xacro',
          variant='RB-VOGUI — original 530 mm-high base, four-wheel steering, S300 scanners',
         author='Robotnik Automation S.L.', origin='maker',
          opts=dict(parts={r'^(front|back)_(left|right)_(base_)?wheel$': 'wheel',
                           r'^(front|rear)_(laser_base|rgbd_camera)_link$': 'sensor',
                           r'^imu_base_link$': 'sensor'}, packages={'robotnik_sensors':
                            'git:https://github.com/RobotnikAutomation/robotnik_sensors@'
                            '0b86070f82b588cae5dd3abfe36fb6e478b7807e:robotnik_sensors'},
                   xacro_args={'gazebo_ignition': 'false', 'prefix': '', 'namespace': 'robot'}),
          ref_pages=['https://robotnik.eu/products/mobile-robots/rb-vogui',
                     'https://robotnik.eu/wp-content/uploads/2021/06/Robotnik-RB-VOGUI-Datasheet-210628-EN-1.pdf',
                    'https://robotnik.eu/wp-content/uploads/2024/07/Robotnik_Datasheet_RB-VOGUI_2024_EN.pdf'],
         claims=['Robotnik separately names RB-VOGUI, RB-VOGUI+ and RB-VOGUI-XL. This entry uses the rbvogui file, '
                 'not the plus or XL variants. Its 736 mm wheelbase matches the manufacturer RB-VOGUI drawing. '
                 'The original assembly includes battery, lights, docking contact, VectorNav IMU, two SICK S300 '
                  'scanners and two Intel D435 cameras; no manipulator is added.',
                  'Robotnik’s 2021 datasheet (JB.04.21) documents the 1040 × 650 × 530 mm RB-VOGUI base, '
                  '150 kg payload, 235 mm wheels and approximately 735 mm wheelbase. The source chassis is '
                  '1040 × 650 mm and reaches 530 mm above ground, with approximately 235 mm wheels and '
                  '736 mm wheelbase. Protruding S300 scanners extend the overall source bounds to 1161 × 761 mm. '
                  'This supports the original base configuration, not the taller Outdoor Scan configuration '
                  'in the July 2024 datasheet. The generic GRI listing does not specify a hardware revision.'],
         limits=(dict(en='Shows the maker’s pinned RB-VOGUI simulation assembly, not RB-VOGUI+ or XL. Published '
                         'datasheets differ across revisions; the source does not establish a serial-number range.',
                      zh='展示制造商发布的固定版本RB-VOGUI仿真装配，不代表RB-VOGUI+或XL。'
                         '不同修订版的数据表存在差异，源文件未注明序列号范围。'),
                 dict(en='Source image textures are reduced to average mesh colours during conversion; printed '
                         'markings and texture-only camera or scanner surface details are not reproduced.',
                      zh='转换时源图像纹理被简化为网格平均颜色；印刷标记以及仅由纹理表现的相机或扫描仪表面细节未被保留。'),
                  dict(en='Shows the original 530 mm-high base configuration documented in Robotnik’s 2021 datasheet. '
                          'The S300 scanners extend the model’s overall footprint beyond the nominal chassis dimensions. '
                          'It does not represent the taller Outdoor Scan configuration in the July 2024 datasheet.',
                       zh='展示Robotnik 2021年数据表记载的530毫米高底盘配置。S300扫描仪使模型整体占地尺寸'
                          '超出标称底盘尺寸，不代表2024年7月数据表中更高的Outdoor Scan配置。'))),
    # ESTUN's own description package (maintainer and author at estun.com, Apache-2.0); meshes are Git LFS:
    # git lfs pull --include "meshes/<model>/visual/**". Only the two types GRI lists by exact name.
    # The GRI listings have no photo; ESTUN's product pages (cookie redirect) give the references.
    *[dict(gri=f'estun-{m.lower()}', cat='industrial-arm', src=ESTUN + f'robot/{m}.urdf.xacro',
           variant=f'{m} (ESTUN model file "{m}")', author='ESTUN (estun_description)', origin='maker',
           ref_pages=[f'https://www.estun.com/zxfzxl/{page}.html'])
      for m, page in (('iER12-1510', 346), ('iER20-1760', 347))],
    # Comau's ROS 2 driver: root licence MIT ("Copyright (c) 2025 Comau"), every description package.xml declares
    # BSD-2-Clause (maintainers at comau.com); both notices ship. Only the types GRI lists by exact name.
    # nj4-170-29 uses the meshes of the AURA arm without its soft skin (folder nj4-170-aura).
    *[dict(gri=f'comau-{g}', cat='industrial-arm', src=COMAU + f'{d}_description/robots/{d}_robot.urdf.xacro',
           variant=f'{name} (Comau model file "{d}")', author='Comau (COMAU-ROS2-DRIVER)', origin='maker',
           license='MIT', license_file='LICENSE',
           declared_license=dict(spdx='BSD-2-Clause', where=[
               f'comau_ros2_client/comau_description/{d}_description/package.xml of Comau/COMAU-ROS2-DRIVER declares '
               '<license>BSD-2-Clause</license> (maintainers andrea.perica@comau.com and giulia.nicastro@external.comau.com, '
               'Comau Robotics S.p.A.)']), ref_pages=[COMAU_PAGE + f'{g}/'],
           claims=[f"Comau's robot-team page ({COMAU_PAGE}) has one product page per type; for this model it is "
                   f"{COMAU_PAGE}{g}/ ({name}). The source file name '{d}' is the short form of that type. Measured on the "
                   f"source joint origins, the wrist-centre horizontal reach is {COMAU_REACH[g][0]} mm, against "
                   f"{COMAU_REACH[g][1]} mm maximum horizontal reach in Comau's specifications."],
           limits=(((NJ_PARTS,) + ((NJ_GREY,) if d in ('nj4-170-29', 'nj220') else ())
                    + ((NJ_AURA,) if d == 'nj4-170-29' else ())) if g.startswith('nj') else ()),
           **COMAU_FIX.get(d, {}))
      for g, d, name in (('nj4-110-2-2', 'nj4-110', 'NJ4 110-2.2'), ('nj4-170-2-9', 'nj4-170-29', 'NJ4 170-2.9'),
                         ('nj-60-2-2', 'nj60', 'NJ 60-2.2'), ('nj-220-2-7', 'nj220', 'NJ 220-2.7'),
                         ('nj-165-3-0', 'nj-165-30', 'NJ 165-3.0'), ('nj-130-2-6', 'nj130-26', 'NJ 130-2.6'),
                         ('racer-3-0-63', 'racer3_0_63', 'Racer 3-0.63'), ('racer-5-0-80', 'racer5-0-80', 'Racer 5-0.80'),
                         ('racer-7-1-4', 'racer7-14', 'Racer 7-1.4'))],
    # Comau MyCo cobots (MyCo-ROS2, root licence MIT "Copyright (c) 2026 Comau"; the description package.xml is an
    # unedited template, so the root licence is the one that applies).
    *[dict(gri=f'comau-myco-{g}', cat='cobot', src=MYCO + f'urdf/MyCo-{f}.urdf.xacro',
           variant=f'MyCo {f} (Comau model file "MyCo-{f}")', author='Comau (MyCo-ROS2)', origin='maker',
           license_file='LICENSE',
           claims=['The licence file at the root of Comau/MyCo-ROS2 (commit 069d868) is the MIT licence, "Copyright (c) 2026 Comau". '
                   'myco_description/package.xml is an unedited ROS package template (license "TODO: License declaration", '
                   'maintainer cjw@todo.todo); the other packages of the repository name andrea.perica@comau.com as maintainer: '
                   'https://raw.githubusercontent.com/Comau/MyCo-ROS2/069d868d02f2e96db58206113fe7069661a048b1/myco_description/package.xml',
                   f"Comau's MyCo family page ({COMAU_PAGE}myco-cobots/) uses the picture {MYCO_FAMILY} (uploaded November 2026), "
                   "whose arms have straighter links than the MyCo in Comau's 2025 pictures and in these model files.",
                    *MYCO_REACH.get(g, [])],
           ref_images=[dict(url='https://www.comau.com/wp-content/uploads/2025/06/Comau_MyCo_Robots-1024x1024.png',
                            page=COMAU_PAGE + 'myco-cobots/',
                            note="Comau's 2025 picture of the MyCo family (several payload sizes side by side)")],
           ref_pages=[COMAU_PAGE + f'{page}/'], limits=(MYCO_LOOK,))
      for g, f, page in (('3-0-59', '3-0.59', 'myco_3_590'), ('3-5-0-95', '3.5-0.95', 'myco-3-950'),
                         ('5-0-80', '5-0.80', 'myco-5-800'), ('8-1-30', '8-1.30', 'myco-8-1300'),
                         ('10-1-00', '10-1.00', 'myco-10-1000'), ('15-1-30', '15-1.30', 'myco-15-1300'))],
    # OnRobot's own ROS 2 packages (BSD-3-Clause, "Copyright (c) 2026, OnRobot A/S"; maintainer devsupport@onrobot.com),
    # the detailed "realmesh" versions of the grippers.
    *[dict(gri=f'onrobot-{g}', cat='dexterous-hand', src=ONROBOT + f'onrobot_{p}/urdf/realmesh_onrobot_{p}.urdf.xacro',
           variant=f'{name} (OnRobot model file "realmesh_onrobot_{p}")', author='OnRobot (onrobot-ros2)', origin='maker',
           opts={'upright': True})
      for g, p, name in (('rg2-flexible-electric-gripper', 'rg2', 'RG2'), ('rg6-flexible-electric-gripper', 'rg6', 'RG6'),
                         ('2fg7-compact-parallel-gripper', '2fg7', '2FG7'), ('2fg14-high-payload-parallel-gripper', '2fg14', '2FG14'),
                         ('3fg15-three-finger-gripper', '3fg15', '3FG15'), ('3fg25-heavy-duty-gripper', '3fg25', '3FG25'))],
]

# --- Extra assemblies of one robot: geometry for documented configurator options (model_assets) ---
G1 = UROS + 'g1_description/'
CATALOG += [
    dict(gri='unitree-g1', asset='unitree-g1-23dof', cat='humanoid', src=G1 + 'g1_23dof_rev_1_0.urdf', variant='G1 23-DoF (rev 1.0)',
         author='Unitree Robotics (unitree_ros)', origin='maker', options=[], limits=G1_VISOR,
         # the wrist-roll forearm and the rubber hand are one mesh; Unitree's separate left_rubber_hand.STL is 0.132 m
         # long and the combined mesh 0.253 m, and the detailed hand geometry starts 0.12 m from the wrist-roll joint
         opts={'split': [dict(body=f'{s}_wrist_roll_rubber_hand', name='rubber hand', part='hand', beyond=0.12,
                              why='forearm cover and rubber hand exported as one mesh') for s in ('left', 'right')],
               'parts': {r'^(left|right)_wrist_roll_rubber_hand$': 'arm'}}),
    dict(gri='unitree-g1', asset='unitree-g1-29dof', cat='humanoid', src=G1 + 'g1_29dof_rev_1_0.urdf', variant='G1 29-DoF (rev 1.0)',
         author='Unitree Robotics (unitree_ros)', origin='maker', options=['waist-3dof', 'wrist-2dof'], limits=G1_VISOR),
    # AgiBot's README: 'X2 Ultra(new version) also provides end-effector variants: X2-Ultra_omnihand.urdf
    # (dexterous hand) and X2-Ultra_omnipicker.urdf (gripper)'; the X2 page lists both as optional end effectors.
    *[dict(gri='agibot-x2-ultra', asset=f'agibot-x2-ultra-{k}', cat='humanoid', src=AGIBOT + f'X2_URDF-v1.4.0/X2-Ultra_{k}.urdf',
           variant=v, author='AgiBot (agibot_x2_urdf)', origin='maker', options=[o],
           refs=['X2_URDF-v1.4.0/visual/x2_ultra_new_version.png'], ref_pages=['https://www.agibot.com/products/X2'],
           opts={'cfg': X2_ARMS, **({'parts': {r'^[LR]_(omnipicker_base_link|hand_(narrow|wide).*)$': 'gripper'}} if k == 'omnipicker' else {})})
      for k, o, v in (('omnihand', 'dexterous-hands', 'X2 Ultra (New Version) with OmniHand dexterous hands (AgiBot model file X2-Ultra_omnihand)'),
                      ('omnipicker', 'omnipicker', 'X2 Ultra (New Version) with OmniPicker grippers (AgiBot model file X2-Ultra_omnipicker)'))],
]
# Not used: g1_29dof_lock_waist*.urdf keep the 3-axis waist hardware with roll/pitch locked, so they are not the
# 1-DoF waist of the standard G1 (independent config review, 30 Nov 2026). No Unitree file combines Dex3-1 hands
# with the 1-DoF waist or the 5-DoF arm; those selections show the closest assembly and the caption says so.

# (candidate, GRI slug) pairs that the inventory name-matches but that are a different product
# (identity decisions; the coverage monitor does not file jobs for them again).
_ATLAS = 'hydraulic Atlas (DRC / v4); GRI lists the electric Atlas'
_ANYMAL = 'ANYmal B/C/D are earlier models; GRI lists the explosion-proof ANYmal X'
_TIAGO = 'TIAGo / TIAGo++ (built separately as pal-robotics-tiago); GRI lists the TIAGo Pro arm here'
REJECTED = {
    ('rd:atlas_drc_description', 'boston-dynamics-atlas'): _ATLAS,
    ('rd:atlas_v4_description', 'boston-dynamics-atlas'): _ATLAS,
    ('rd:fr3_description', 'fairino-fr3'): 'Franka Research 3, not the FAIRINO FR3',
    ('rd:fr3_mj_description', 'fairino-fr3'): 'Franka Research 3, not the FAIRINO FR3',
    ('menagerie:realsense_d435i', 'intel-realsense-d435'): 'sensor model; folder licence not established',
    ('rd:reachy_description', 'pollen-robotics-reachy-mini'): 'the larger Reachy robot, not Reachy Mini',
    **{(f'rd:anymal_{v}{s}_description', 'anybotics-anymal-x'): _ANYMAL for v in 'bcd' for s in ('', '_mj')},
    **{(c, 'pal-robotics-tiago-pro-arm'): _TIAGO for c in ('rd:tiago++_mj_description', 'rd:tiago_description',
                                                            'rd:tiago_official_description', 'menagerie:pal_tiago_dual')},
}


CATALOG.append(dict(
    gri='botyard-intelligence-gaoshan-s1', cat='dexterous-hand',
    src='git:https://github.com/global-robot-index/robot-models@302f4f65094180aa1dfdc653d49ece92843b6837:'
        'review/botyard-intelligence-gaoshan-s1/sources/prepared/s1_dexhand_right.urdf',
    variant='Gaoshan S1 - right forearm and hand',
    author='Botyard Intelligence', origin='maker', license='Apache-2.0', fidelity=3,
    source_label='Botyard Intelligence, Gaoshan S1 hand URDF supplied by the maker',
    declared_license=dict(spdx='Apache-2.0', holder='Botyard Intelligence (no copyright year stated)', where=[
        'Email from sales@botyard.ai to Global Robot Index, 24 Dec 2026 12:58 HKT, answering whether the URDF may be '
        'converted into an interactive 3D view, credited to Botyard and free to view and download: '
        '"Yes, the urdf files can be converted, we can follow Apache 2.0 license."',
        "The maker supplied the URDF and its 24 STL mesh files together in one package (s1_dexhand_urdf.zip) for this conversion; the URDF cannot be shown without them."]),
    opts=dict(parts={r'^(fabase|falink1|pmbase)$': 'forearm', r'^palm$': 'palm', r'^th': 'thumb', r'^ff': 'finger ff',
                     r'^mf': 'finger mf', r'^rf': 'finger rf', r'^lf': 'finger lf'},
              part_colours={r'^(fabase|falink1|pmbase)$': (0.62, 0.63, 0.66, 1.0)}),
    limits=[dict(en="The maker's file contains the right forearm and hand of the Gaoshan S1. Finger parts are named after the maker's links (ff, mf, rf, lf); on this model lf is next to the thumb. Four finger joints follow another joint (coupled), so 22 joints move but 18 are driven. The forearm is shown in one grey colour. The two connecting rods at the wrist that the product photo shows are not in the maker's file.",
                 zh='厂商文件包含高山S1的右前臂和右手。手指部件按厂商的连杆名称命名（ff、mf、rf、lf），在本模型中lf靠近拇指。四个手指关节随另一关节联动，因此共22个关节运动、18个为主动驱动。前臂以单一灰色显示。产品照片中腕部的两根连接杆不在厂商的文件中。')],
))


# KUKA's AGILUS files use nearly black materials for the base and output plate.
# Keep all visual links; use the finish of the matching product photograph on these two.
for _ag, _file, _type, _axes in (
    ('kr-4-r600', 'kr4_r600', 'KR 4 R600', '0 + 290 + hypot(310, 20) = 600.64'),
    ('kr-10-r1100-3', 'kr10_r1100_3', 'KR 10 R1100-3', '25 + 560 + hypot(515, 35) = 1101.19'),
    ('kr-13-r900-3', 'kr13_r900_3', 'KR 13 R900-3', '25 + 460 + hypot(415, 35) = 901.47'),
    ('kr-16-r1100-3', 'kr16_r1100_3', 'KR 16 R1100-3', '100 + 500 + hypot(500, 50) = 1102.49'),
):
    _limits = [dict(en='The base and tool flange use flat grey finishes. Small fasteners, connector details and markings are simplified.',
                    zh='底座和工具法兰采用灰色显示。小型紧固件、接口细节及标识经过简化。')]
    _diff = []
    if _ag == 'kr-4-r600':
        _limits.append(dict(en='The side opening and connectors under the wrist cover visible in some photos are not shown in this model.',
                            zh='本模型未展示部分照片中可见的腕部侧孔及外罩下方的接口。'))
        _diff.append(dict(part='connectors', kind='c', note='The KR 4 R600 visual meshes simplify the wrist ports. The omission is disclosed.'))
    CATALOG.append(dict(
        gri='kuka-' + _ag, cat='industrial-arm', variant=_type, author='KUKA (kuka_robot_descriptions)', origin='maker',
        src=KUKA + f'kuka_agilus_support/urdf/{_file}.urdf.xacro',
        opts=dict(cfg='ros2_control', colours_linear=True, part_colours={
            r'^base_link$': (.56, .57, .59, 1), r'^link_6$': (.40, .41, .43, 1)}),
        claims=[f'{_file}_macro.xacro: with joints at zero, take the radial offset of J2, the J2–J3 spacing '
                f'and the distance from J3 to the wrist centre (J4/J5 intersection) in the XZ plane. '
                f'This gives {_axes} mm. The flange extends past that centre. The displayed pose is bent.'],
        limits=_limits, photo_resolution=_diff,
    ))


CATALOG.append(dict(
    gri='hiwonder-nexarm', cat='education', variant='NexArm – standalone arm with parallel gripper',
    src='git:https://github.com/google-deepmind/mujoco_menagerie@0b8773ab17a2472e819ac366cd9f73d4df352435:hiwonder_nexarm/scene.xml',
    author='Hiwonder / Google DeepMind', origin='lab',
    opts=dict(motion=r'(?!)', yaw_deg=-90, colours_linear=True,
              parts={r'^base_link$': 'base', r'^link[123]$': 'arm', r'^link[45]$': 'wrist',
                     r'^(gripper|left_jaw|right_jaw)_link$': 'gripper'}),
    ref_images=[dict(url='https://docs.hiwonder.com/projects/NexArm/en/esp32-version/assets/image22.vwQWnowc.webp',
                     page='https://docs.hiwonder.com/projects/NexArm/en/esp32-version/docs/1_Getting_Started_NexArm.html',
                     note='NexArm ESP32 manual, product overview. The K230 and bracket are installed separately in section 1.2.3.2.')],
    claims=[
        'hiwonder_nexarm/README.md links the exact /products/nexarm page and describes conversion from Hiwonder/NexArm '
        'ff58207c0092644a5ffcf0223c53261ab9b46816. The folder LICENSE matches Hiwonder’s MIT file. The optional camera is omitted.',
        'Compare the standalone base (111.35 mm square), not the larger ROS kit platform. Both maker URDF and '
        'MJCF at native scale: base to shoulder 110.449 mm, shoulder to elbow 228.021, elbow to wrist 144.986 '
        'in the arm plane, wrist to roll 49.833 and axial distance to fingertip 80.902. Sum 614.19 mm, '
        'a link-length check against the 614 mm follower dimension, not reach or the bounding box of the bent pose.',
    ],
    limits=[dict(en='The view shows the arm and gripper in a fixed pose. It uses a simplified research model based on Hiwonder’s files. The optional camera, wiring, separate leader arm and kit accessories are not shown.',
                 zh='本视图以固定姿势展示机械臂和夹爪，采用基于幻尔文件的简化研究模型。未展示选配相机、线缆、独立主臂及套件配件。')],
))


CATALOG.append(dict(
    gri='robotera-xhand1', cat='dexterous-hand', variant='XHAND1 – left hand (MH2.25)',
    src='git:https://github.com/roboterax/xhand1@bbe9d1a9c5d291b6f37230707119ab635d08e7d4:'
        'downloads/XHAND1_URDF_MH2.25_20261118_MIT.zip!xhand_left/urdf/xhand_left.urdf',
    author='RobotEra / Beijing Xingdongjiyuan Co. Ltd.', origin='maker',
    opts=dict(motion=r'(?!)', yaw_deg=-90, colours_linear=True,
              cfg={'left_hand_thumb_bend_joint': .14, 'left_hand_thumb_rota_joint1': .96,
                   'left_hand_thumb_rota_joint2': .65},
              part_colours={r'_sensor_link$': [.23, .23, .25, 1]},
              parts={r'_thumb_': 'thumb', r'_(index|mid|pinky|ring)': 'fingers',
                     r'^left_hand_(link|ee_link|back_link)$': 'palm'}),
    ref_images=[
        dict(url='https://roboterax.github.io/xhand1/documents/images/product-manual-en/ZyzDbHmW6o29STxjppLct7jZnvg.png',
             page='https://roboterax.github.io/xhand1/pages/product-manual-en.html',
             note='XHAND1 maker drawing: 206.38 mm including wrist, 93.81 mm across palm, 47 mm deep. Ø50 mm mounting base.'),
        dict(pdf='https://roboterax.github.io/xhand1/downloads/XHAND1_datasheet_en.pdf', pdf_page=1, pdf_full_page=True,
             page='https://roboterax.github.io/xhand1/downloads.html',
             note='XHAND1 palm, back, wrist and fingertips in different poses. The maker separately lists the MIT URDF as MH2.25.'),
    ],
    claims=[
        'https://roboterax.github.io/xhand1/downloads.html#urdf--simulation names this specific archive and '
        'grants MIT for both ROS 1 packages and their STL files. The SDK is separate. This is XHAND1, not Lite or Pro.',
        'Left hand: 12 revolute joints (thumb and index 3 each, other fingers 2 each). The thumb is posed within '
        'URDF limits at 0.14, 0.96 and 0.65 rad; other actuators are at zero.',
        'Unscaled physical meshes: middle finger to mounting plane 206.46 mm vs drawing 206.38; tactile surface '
        'to 16 mm palm datum 190.32 vs nominal hand length 190.36 (datasheet rounds to 191). Palm width and '
        'thickness 93.87 and 47.05, base diameter 50 mm. Thumb spread and fixed coordinate markers are not palm dimensions.',
        'An axial projection of the original left_hand_link.STL (21,888 faces) shows the mounting ring and six '
        'round features, with an open slot instead of the rectangular electrical connector in the drawing. '
        'No separate connector mesh is supplied.',
    ],
    photo_resolution=[dict(part='electrical connector and mounting face', kind='c',
                           note='The original wrist mesh leaves the rectangular connector slot empty. The six round '
                                'features are recessed. The connector omission and mounting face are disclosed.')],
    limits=[dict(en='RobotEra’s left hand is shown in a fixed pose with the thumb extended. The wrist mount is included, but the maker’s model leaves the rectangular electrical connector out and simplifies the mounting face. Small cylinders at the fingertips are reference markers. The dark fingertip pads, screws and finish are simplified.',
                 zh='展示星动纪元左手的固定姿态，拇指伸出。原厂模型含腕部安装座，但未包含矩形电气连接器，安装端面也经过简化。指尖处的小圆柱是参考标记。深色指垫、螺钉及表面细节经过简化。')],
))


CATALOG.append(dict(
    gri='robotera-xhand-1-pro', cat='dexterous-hand', variant='XHAND1 Pro – right hand (URDF V1.1)',
    src='git:https://github.com/roboterax/xhand1pro@ab3c785889c0d9a33c9360c7290b325fe3a3e28e:'
        'downloads/XHAND1Pro_URDF.zip!xhand_right/urdf/xhand_right.urdf',
    author='RobotEra / Beijing Xingdongjiyuan Co. Ltd.', origin='maker',
    opts=dict(motion=r'(?!)', yaw_deg=145, colours_linear=True,
              parts={r'_thumb_': 'thumb', r'_(index|mid|pinky|ring)': 'fingers',
                     r'^right_hand_(link|ee_|light_|dorsum_|palm_|ltspalm_|plam_)': 'palm'}),
    ref_images=[
        dict(pdf='https://roboterax.github.io/xhand1pro/downloads/XHAND1Pro_datasheet_en.pdf',
             page='https://roboterax.github.io/xhand1pro/downloads.html', pdf_page=1, pdf_full_page=True,
             note='XHAND1 Pro maker datasheet: palm and back, joint layout, dimensions and active DoF. '
                  'The cutaway illustration is explicitly not a reference for the internal structure.'),
        dict(pdf='https://roboterax.github.io/xhand1pro/downloads/XHAND1Pro_datasheet_en.pdf',
             page='https://roboterax.github.io/xhand1pro/downloads.html', pdf_page=0, pdf_full_page=True,
             note='RobotEra XHAND1 Pro cover: compare the casing and pads; the pose differs.'),
    ],
    claims=[
        'The manufacturer labels the archive V1.1 on https://roboterax.github.io/xhand1pro/downloads.html. '
        'The root and both ROS packages have MIT texts, and all 150 STL sidecars say MIT. '
        'Right-hand URDF, 21 revolute joints (4 per digit plus palm folding), all at native zero within limits. '
        'This is the original Pro, not Pro-U or XHAND1.',
        'As explained at https://roboterax.github.io/xhand1pro/pages/flange-drawings-en.html the wrist interface '
        'is shared with XHAND1. Length with mount 225.99 mm; subtracting the 16 mm interface gives 209.99 mm. '
        'Palm spans 101.88 mm excluding thumb. The upper palm is about 44 mm thick (44.26 at Z=80 mm); '
        'the wrist and lower palm are thicker. Nominal 210 × 102 × 44 is not the box of this spread pose.',
        'URDF mass values are simulation parameters (several values repeat across all five different digits). '
        'They sum to 1.263 kg, not the 0.884 kg product spec. Only native visual geometry is used; no masses, '
        'dynamics, joint motion or sensor readings are published in this view.',
    ],
    limits=[dict(en='RobotEra’s right hand is shown in a fixed, open pose. The wrist mount, lower palm and extended thumb project beyond the nominal hand dimensions. Small marks in the source model indicate reference frames. The ports, pads and finish are simplified. The view does not simulate weight or touch.',
                 zh='展示星动纪元右手张开的固定姿态。腕部安装座、手掌下部及伸出的拇指超出标称手部尺寸。原厂模型中的小标记表示参考坐标系。接口、触垫及表面处理经过简化。此视图不模拟重量或触觉。')],
))


CATALOG.append(dict(
    gri='eco62', cat='industrial-arm', variant='ECO62 Standard (ECO62-B) – six-axis arm',
    src='git:https://github.com/RealManRobot/rm_models@cff49bb40f5ed0728505c03bff0e521a0dc21acd:'
        'ECO62/robot_model/ECO62-B_robot_model.STEP',
    author='RealMan Robotics', origin='maker', license='Apache-2.0', license_file='LICENSE',
    declared_license=dict(spdx='Apache-2.0', holder='2024 realman-robotics', where=[
        'https://github.com/RealManRobot/rm_models/blob/cff49bb40f5ed0728505c03bff0e521a0dc21acd/LICENSE: '
        '"Copyright 2024 realman-robotics" and "Licensed under the Apache License, Version 2.0".']),
    opts=dict(up='y', step=dict(keep=r'^NAUO', tol=(.05, .2)),
              colour=[.84, .85, .87, 1],
              part_colours={r'^NAUO(5|8|10)$': [.93, .38, .16, 1], r'^NAUO(6|12|14)$': [.23, .24, .26, 1]},
              parts={r'^NAUO(3|16)$': 'base', r'^NAUO([4-9]|10)$': 'arm', r'^NAUO1[1-5]$': 'wrist'}),
    ref_pages=['https://develop.realman-robotics.com/en/robot/download/model/',
               'https://develop.realman-robotics.com/en/robot/robotParameter/ECO62OntologyParameters/'],
    ref_images=[
        dict(url='https://www.realman-robotics.cn/prop/products-images/机械臂/ECO系列/ECO62/ECO62-标准版/20240918-结构渲染.bip.599.png',
             page='https://www.realman-robotics.cn/cn/products/eco62.html',
             note='ECO62 standard version. Product sheet: 514.5 mm high and 425 mm reach.'),
        dict(pdf='https://raw.githubusercontent.com/RealManRobot/rm_models/cff49bb40f5ed0728505c03bff0e521a0dc21acd/'
                 'ECO62/dimension/ECO62_Full_Arm_Dimension_Specification.pdf', pdf_page=0, pdf_full_page=True,
             page='https://github.com/RealManRobot/rm_models/tree/cff49bb40f5ed0728505c03bff0e521a0dc21acd/ECO62',
             note='ECO62 full-arm drawing V1.0.0 with connector panel, antenna and axis dimensions.'),
    ],
    claims=[
        'The maker download page links this ECO62 folder. Its only STEP is ECO62-B; the maker D-H table '
        'explicitly identifies B as the standard end effector. This STEP is separate from the ROS package.',
        'All 14 STEP solids retained at native scale. 513.90 mm tall vs 514.5 in the product table. '
        'Standard six-axis D-H offsets and drawing: 70 + 148 + 136 + 71 = 425 mm work radius; '
        'the drawing splits the middle two dimensions into 148.1 and 135.9. The last flange is transverse.',
        'The part fields are lookup keys, not fitted equipment. ECO62 has no force_sensing specification '
        'in the database or on either language page. No force sensor or simulated sensing is claimed.',
    ],
    photo_resolution=[
        dict(part='Connector', kind='c', note='The original NAUO16 panel lacks detailed socket inserts.'),
        dict(part='Antenna', kind='c', note='The antenna is integral to the single-colour control panel solid NAUO16.'),
        dict(part='Covers', kind='c', note='The original NAUO8 and 10 cover solids have plain faces without the small fastener heads in the product image.'),
    ],
    limits=[dict(en='Fixed upright pose from RealMan’s ECO62-B drawing package. The orange covers omit the small fasteners. The connectors and antenna are simplified and shown in one colour. Cover and end cap colours are approximate.',
                 zh='采用睿尔曼 ECO62-B 工程文件中的固定直立姿态。橙色盖板未显示小紧固件，接口和天线简化为单色。盖板和端盖的颜色为近似值。')],
))


CATALOG.append(dict(
    gri='sharpa-wave-w01', cat='dexterous-hand', variant='Wave W01 – right hand, standalone',
    src='git:https://github.com/sharpa-robotics/sharpa-urdf-usd-xml@8007f8aba499373bf6cae0e5c2d8fd10148cae36:'
        'wave_01/sharpa_wave_high_fidelity/right_sharpa_wave_high_fidelity/right_sharpa_wave.xml',
    author='Sharpa Group', origin='maker', license='Apache-2.0', license_file=['LICENSE.txt', 'NOTICE.txt'],
    declared_license=dict(spdx='Apache-2.0', holder='2025 Sharpa Group', where=[
        'https://github.com/sharpa-robotics/sharpa-urdf-usd-xml/blob/8007f8aba499373bf6cae0e5c2d8fd10148cae36/LICENSE.txt: '
        '"Copyright 2025 Sharpa Group" and "Licensed under the Apache License, Version 2.0".']),
    opts=dict(motion=r'(?!)', yaw_deg=-90, colour=[.61, .63, .68, 1],
              part_colours={r'_DP$': [.37, .38, .43, 1]},
              parts={r'^right_hand_': 'palm', r'_thumb_': 'thumb', r'_(index|middle|ring|pinky)_': 'fingers'}),
    ref_images=[dict(url='https://www.sharpa.com/cdn/shop/files/Codex_2026_8_17_17_57_19.jpg?v=1787034361&width=1200',
                     page='https://www.sharpa.com/pages/w01', note='Wave W01 hardware specifications. The W01 product-title icon immediately precedes this image in the comparison table. Silver finish and recessed palm in a bent pose.'),
                dict(url='https://www.sharpa.com/cdn/shop/files/preview_images/057a74e11ed94ede9a8d1323c5be8116.thumbnail.0000000000_2000x.jpg?v=1769418805',
                     page='https://www.sharpa.com/pages/w01', note='Extended digits in the maker’s demonstration. The external wrist and arm are separate.')],
    claims=[
        'The manufacturer account https://github.com/sharpa-robotics links this hardware repository, sharpa.com '
        'and support@sharpa.com. Source is the high-fidelity W01 MJCF and its own visual OBJ files, not D01, '
        'W02 or any ROS package. The root Apache licence and NOTICE apply to this standalone directory.',
        '22 hinge joints and 22 actuators; native zero pose within the individual limits. No motion exported. '
        'Splayed thumb extends overall width to 177.27 mm; other four fingers and palm span 89.78 × 49.88 mm '
        'vs nominal 90 × 50 mm. Visible length 204.50 vs nominal 208 mm. Separate elastomer hulls are collision '
        'elements, not visual meshes. Simulation masses total 1.246 kg vs 1.3 kg product weight; no dynamics shown.',
        'Measurement method: load right_sharpa_wave.xml at qpos0. Concatenate the world vertices of all '
        'visual group 1 OBJ meshes except bodies named right_thumb_*. Max minus min in X/Y/Z in mm is '
        '49.878/89.781/204.497. With the thumb, it is 58.666/177.267/204.497. No geometry is resized.',
        'All five group 1 right_hand_C_MC palm meshes are present. At y=20 mm their visible X surface '
        'falls from 19.95 mm at z=70 to 12.31 mm at z=40 beside the thumb, consistent with the W01 '
        'hardware table. The flat insert image named sharpa-nav-product-fallback.png is shared across '
        'the D01, W01, W02 and AE01 links in the site menu. It does not identify a W01 configuration.',
    ],
    photo_resolution=[
        dict(part='Wrist', kind='c', note='The standalone MJCF stops at the rim. The external adapter in the demo is not in this file.'),
        dict(part='Mounting', kind='c', note='Only the original palm rim is present; no projecting mounting adapter.'),
        dict(part='Fingertip', kind='c', note='The elastomer outer pads are collision hulls, not visible meshes in this version.'),
        dict(part='Palm', kind='c', note='The W01 source has a sculpted recess by the thumb, no separate flat palm cover. The W01 hardware table shows this contour.'),
    ],
    limits=[dict(en='Right hand with thumb spread beyond the nominal palm width. The palm curves inward near the thumb and has no flat cover. The wrist ends at the rim, without the mounting adapter or arm. The maker’s simulation shows simplified fingertips without separate outer rubber pads. A neutral grey finish replaces simulation colours. Markings and ports are approximate. This fixed view does not simulate touch or weight.',
                 zh='仅展示右手，伸出的拇指超出标称掌宽。掌面靠近拇指处向内凹陷，没有平面盖板。腕部止于安装边缘，不含转接件和机械臂。原厂仿真模型的指尖经过简化，未单独显示外层橡胶指垫。采用中性灰代替仿真配色，标识和接口为近似效果。固定视图不模拟触觉或重量。')],
))


def _standard_bots(name, commit, sha, photo, diameter, dimensions):
    """Each product has its own maker-published, separately licensed SimReady package."""
    dataset = f'standardbots/simready-{name}'
    folder = f'standardbots_{name}'
    source = f'https://huggingface.co/datasets/{dataset}'
    return dict(
        gri=f'standard-bots-{name}', cat='industrial-arm', variant=f'{name.title()} – six-axis arm',
        src=f'simready:{dataset}@{commit}:{folder}/{name}/{folder}.usd!{sha}',
        origin='maker', author='Standard Bots', source_label='Standard Bots SimReady',
        license='CC-BY-4.0',
        declared_license=dict(spdx='CC-BY-4.0', where=[
            f'Standard Bots {name.title()} (SimReady), by Standard Bots: {source}/tree/{commit}.',
            f'{source}/blob/{commit}/README.md: "license: cc-by-4.0".',
            f'{source}/blob/{commit}/{folder}/com.nvidia.simready.packaging.json: "license": "cc-by-4.0".',
            'https://creativecommons.org/licenses/by/4.0/ — Global Robot Index converted the visible USD '
            'meshes to a simplified GLB with a static pose and part groups. Materials are approximate.',
        ]),
        opts=dict(motion=r'(?!)', colours_linear=True, neutral_floor=.29, yaw_deg=-55 if name == 'core' else 35,
                  parts={r'^base_link$': 'base', r'^wrist_': 'wrist', r'^(shoulder|upper_arm|forearm)_': 'arm'}),
        ref_images=[dict(
            url=f'https://cdn.prod.website-files.com/6a79c2eee1f5842051c44586/{photo}_standard-bots_products_{name}-specs.avif',
            page=f'https://standardbots.com/products/{name}',
            note=f'Standard Bots {name.title()} product specifications image, folded pose.'),
            dict(url=f'{source}/resolve/{commit}/{folder}/{name}/preview/{name}_wrist_detail.png',
                 page=f'{source}/tree/{commit}/{folder}/{name}/preview',
                 note='Wrist close-up from this exact release of the maker’s own USD package.')],
        claims=[
            f'The verified Standard Bots organisation https://huggingface.co/standardbots publishes this '
            f'{name.title()} package. The pinned manifest authenticates its bill of materials. All files checked.',
            f'Six revolute joints. Default USD pose, all seven visible links. Native stage metres, Z up. '
            f'The base contact is {diameter} mm in diameter (within 0.02 mm) at the lowest plane. {dimensions}',
        ],
        photo_resolution=[
            dict(part='Connector', kind='c', note='The native wrist preview and visual meshes have simplified socket fittings.'),
            dict(part='Port', kind='c', note='Fine pin and thread detail is not in the maker’s simulation geometry.'),
            dict(part='Flange', kind='c', note='Tool flange fasteners and illumination are simplified in the static view.'),
        ] + ([dict(part='Base', kind='c', note='The simulation base has a smooth flared foot without the recesses in the product photo.')] if name == 'core' else []),
        limits=[dict(
            en='The arm is upright in the maker’s simulation file and folded in the product photo. '
               'Static view without tooling, external cables or controller. Dark finishes are lightened. '
               'Wrist connectors, ports, flange fasteners, lights and markings are simplified.'
               + (' The base omits the mounting recesses.' if name == 'core' else ''),
            zh='机械臂采用原厂仿真文件中的直立姿态，产品照片中则为弯曲姿态。'
               '固定视图不含工具、外接电缆或控制柜。深色表面已调亮，腕部接头、端口、法兰紧固件、指示灯及标识经过简化。'
               + ('底座未显示安装凹槽。' if name == 'core' else ''))],
    )


CATALOG.extend([
    _standard_bots('core', '456dc1397e969780ec5a40c6c21f3c764d9e3906',
                   'fd1cc5801b7c67c7f98f7c69ac3e7b0149974cd6d16535de1a260f195b09d506',
                   '6ad0b567440668f84e7258bd', 200,
                   'Shoulder to second wrist joint along Z: 1461.9 − 172 = 1289.9 mm versus nominal 1.3 m.'),
    _standard_bots('thor', '36e597c735e486bc77af93ec7e48e3be5541cd2a',
                   'bdc6b9d6e9f87fe8207e94eb60e444a059ce69d1f5cb3c3f45370f5576985e38',
                   '6ad0b56f0262bdde5d71484f', 296,
                   'Shoulder to second wrist joint along Z: 2194.5 − 194.5 = 2000 mm.'),
    _standard_bots('spark', 'a64078b146c8d34f3edbd401fe9fbd8547f15778',
                   '21bc96f41ccf4b7d6a9612de3b680ad53590fdc36e7e0c647660a2f0d45e29b1',
                   '6ad0b55e078b5dc65b686368', 150,
                   'Shoulder to second wrist joint along Z: 1062.5 − 113.25 = 949.25 mm. The current product '
                   'page gives 950 mm; the preliminary April 2026 PDF said 0.9 m. Check the mounting diameter '
                   'against the confirmed 150 mm specification, not an assumed reach.'),
])


CATALOG.append(dict(
    gri='dexmate-vega-1-u', cat='humanoid', variant='Vega 1 U – stand, wrist sensors and F5D6 hands',
    src='git:https://github.com/dexmate-ai/dexmate-urdf@ffcc62500fea1e2e7600411b4ec9f3b420bb780a:'
        'robots/humanoid/vega_1u/vega_1u_f5d6.urdf',
    author='Dexmate Inc.', origin='maker', license='Apache-2.0', license_file='LICENSE',
    declared_license=dict(spdx='Apache-2.0', holder='2025 Dexmate Inc.', where=[
        'https://github.com/dexmate-ai/dexmate-urdf/blob/ffcc62500fea1e2e7600411b4ec9f3b420bb780a/LICENSE: '
        '"Copyright 2025 Dexmate Inc." and "Licensed under the Apache License, Version 2.0".']),
    opts=dict(motion=r'(?!)', yaw_deg=-85, neutral_floor=.24,
              cfg={'Lift': .13, 'L_arm_j1': 1.18, 'R_arm_j1': -1.18, 'L_arm_j4': -.92, 'R_arm_j4': -.92},
              parts={r'^(base|lift)_link$': 'base', r'^torso_flip_': 'torso', r'^head_': 'head',
                     r'^[LR]_arm_': 'arm', r'^[LR]_(hand|th|[fmrl]f)_': 'hand'}),
    ref_images=[dict(
        url='https://cdn.sanity.io/images/b8xzly2c/production/f047e3620201bd2325ae6a7f4acdce1dd0b07f73-941x941.png?auto=format&fit=max&w=3840&q=75',
        page='https://www.dexmate.ai/product/vega-1-u', note='Vega 1 U, frontal photograph on the stand with five-finger hands.'),
        dict(page='https://www.dexmate.ai/product/vega-1-u',
             pdf='https://cdn.sanity.io/files/b8xzly2c/production/2f1ad2008f5ad390e6b3bbab080f6166ff33366a.pdf',
             pdf_page=0, pdf_full_page=True, note='Vega 1 U specifications: upper body, stand, mounting and compatible tools.')],
    claims=[
        'Dexmate’s own Apache-licensed URDF collection explicitly lists vega_1u_f5d6.urdf as the upper body '
        'with F5D6 hands. This is not the full Vega or the 1 Pro. The _no_ft versions are separate.',
        '48 visuals on 46 visible links (two visuals per hand base). 7 joints per arm and 3 head joints = 17. '
        'Lift and torso_flip describe stand '
        'adjustments; the two accessory hands have their own joints. No extra torso or mobile base drives. '
        'Native metres. Stand footprint 601 × 778 mm, camera top 1509 mm above the floor in this pose. '
        'The URDF masses include hardware and simulation parameters and do not measure the bare unit.',
    ],
    photo_resolution=[
        dict(part='Hands', kind='c', note='The white finger covers in the listing photograph are absent from '
             'the F5D6 option. The two F5D6 bases and all ten dark digits come from vega_1u_f5d6.urdf.'),
        dict(part='Camera', kind='c', note='The head has a dark visor without detailed stereo lens surfaces.'),
    ],
    limits=[dict(
        en='Upper body shown on its adjustable wheeled stand, with the optional wrist sensors and F5D6 hands. '
           'The hands have dark fingers and different joint covers from the white hands in the photo. '
           'The stand is not a powered mobile base. Its adjustments and the accessory fingers are outside '
           'the 17 head and arm axes. Static view. Dark finishes are lightened; camera lenses, logos, '
           'leads and controls are simplified. No external power cable or stand remote. The listed unit weight excludes the stand.',
        zh='展示安装于带轮可调支架上的上半身，配有可选腕部传感器和 F5D6 手。与照片中的白色手相比，'
           '此配置采用深色手指，关节外壳也有所不同。支架不是动力移动底盘，'
           '支架调节和选配手指不计入头部及双臂的 17 个自由度。静态展示，深色表面已提亮，镜头、标识、'
           '线缆及控制件有所简化，不含外接电源线和支架遥控器。标称主机重量不含支架。')],
))

CATALOG.append(dict(
    gri='carnegie-mellon-university-leap-hand', cat='dexterous-hand', variant='LEAP Hand – original four-digit design',
    src='git:https://github.com/leap-hand/LEAP_Hand_Sim@150bc3d4b61fd6619193ba5a8ef209f3609ced89:assets/leap_hand/robot.urdf',
    author='LEAP Hand team / Ananye Agarwal', origin='lab', license='MIT', license_file='LICENSE.txt',
    opts=dict(motion=r'(?!)', upright=True, yaw_deg=-65, colour=[.45, .46, .49, 1],
              parts={r'^palm': 'palm', r'^(thumb|pip_4)': 'thumb', r'^(mcp_joint|pip|dip|fingertip)': 'fingers'}),
    ref_images=[dict(page='https://v1.leaphand.com/', pdf='https://arxiv.org/pdf/2309.06440',
                     pdf_page=0, pdf_full_page=True, note='CMU project paper, Figure 1(a): the original LEAP Hand, three fingers and a thumb.'),
                dict(page='https://v1.leaphand.com/assembly', url='https://v1.leaphand.com/static/assm_img/Thumb_7.jpg',
                     note='Thumb assembly only. The white pad attaches to the distal servo.'),
                dict(page='https://v1.leaphand.com/assembly', url='https://v1.leaphand.com/static/assm_img/PIP_6.jpg',
                     note='Single finger assembly, with the tip, servo blocks and spacers.')],
    claims=[
        'The original LEAP Hand project links LEAP_Hand_Sim and the CMU paper at https://v1.leaphand.com/. '
        'The assembly table assigns Dynamixel IDs 0–3, 4–7 and 8–11 to the three fingers, 12–15 to the thumb. '
        'The URDF matches those four branches and labels, including pip_4 as the first thumb link.',
        'Neutral native pose, 17 visible links including the palm. Adjacent finger pivots are 45.45 mm apart. '
        'Simulation inertias sum to 746 g, not the physical 595 g quoted by the project. No dynamics shown.',
    ],
    photo_resolution=[
        dict(part='Connector', kind='c', note='The simulation does not show separate exposed connector contacts.'),
        dict(part='Port', kind='c', note='Fine details of the cable sockets are absent.'),
        dict(part='Bracket', kind='c', note='The servo brackets are simplified in the project STL files.'),
        dict(part='Fastener', kind='c', note='The simulation omits some individual screws and thread detail.'),
    ],
    limits=[dict(
        en='Original research hand with three fingers and a thumb, shown open without an arm, test mount '
           'or external wiring. The simulation simplifies screws, connector contacts, cable ports, brackets and fingertip pads. '
           'A single grey finish replaces the simulation colours, including on the light tips. '
           'This static view does not model weight or grasp strength.',
        zh='初代科研手，三根手指和拇指张开，不含机械臂、试验支架和外部布线。仿真文件简化了螺钉、'
           '接插件触点、接线口、支架和指垫。采用统一灰色代替仿真配色，浅色指尖也以灰色显示。静态展示不模拟重量或抓握力。')],
))


CATALOG.append(dict(
    gri='new-york-university-ruka-v2', cat='dexterous-hand', variant='RUKA-v2 – hand with parallel wrist',
    src='git:https://github.com/ruka-hand-v2/RUKA-v2@f19818821c90f985be30ce3ea7b35e5c5db6b7ce:assets/robot.urdf',
    author='RUKA-v2 research team', origin='lab', license='MIT', license_file='LICENSE',
    opts=dict(motion=r'(?!)', yaw_deg=5, colour=[.53, .55, .58, 1],
              cfg=dict(base_pitch=-.0511063, base_yaw=.132284, wrist_yaw=.092773),
              parts={r'^(base_new|inner|outer)$': 'wrist', r'^backhand$': 'palm',
                     r'^thumb': 'thumb', r'^(knu|mcp|pip|finger|pinky)': 'fingers'}),
    ref_images=[
        dict(url='https://ruka-hand-v2.github.io/static/images/hardware_overview.jpeg', page='https://ruka-hand-v2.github.io/',
             note='RUKA-v2 project, hand and wrist overview. The central hand faces the palm side.'),
        dict(url='https://ruka-hand-v2.github.io/static/images/wrist.jpeg', page='https://ruka-hand-v2.github.io/',
             note='Parallel yokes, rotational axes and their shared centre. The palm is removed in this illustration.')],
    claims=[
        'The NYU project page links this MIT repository and https://arxiv.org/abs/2603.26660. '
        'Source is assets/robot.urdf in RUKA-v2, not the archived assets_v1. The five fixed tip frames are empty.',
        '18 finger coordinates: 4 index + 3 middle + 4 ring + 4 little + 3 thumb, including independent '
        'index, ring and little finger splay. The hardware figure in the paper says 18 as does this file. '
        'The project web caption says 16, and a policy input described in the paper uses 16 values. '
        'Paper §2.2 and Fig. 3: two independent wrist motions. The URDF breaks the closed mechanism into '
        'base_new → outer → backhand and base_new → inner. base_yaw ends on the second yoke, not another '
        'serial palm joint. The three URDF wrist axis lines intersect at (−2.383, −32.986, 42.423) mm '
        'within 0.001 mm. With both yokes level, base_yaw and wrist_yaw are antiparallel. Native base 125 × 106 mm.',
        'The URDF limits differ from Table 2, e.g. 110° vs 120° at the proximal interphalangeal joints and '
        '138° vs 170° at the thumb base. All coordinates in this static view are within file limits. No motion exported.',
    ],
    photo_resolution=[
        dict(part='Wrist', kind='c', note='The research URDF simplifies the mechanism and omits the external drive hardware.'),
        dict(part='Tendon', kind='c', note='No separate tendon or cable routing is modeled in the visual links.'),
    ],
    limits=[dict(
        en='The paper’s hardware diagram and this file give 18 finger and thumb joints, while the project '
           'page says 16. The two wrist yokes share a pivot and provide two additional movements. '
           'The file simplifies the wrist hardware and pads and omits tendons, separate fasteners, '
           'external drives, electronics and the arm. Grey display finish. Several simulation joint limits '
           'are narrower than the travel reported in the paper, including at the thumb base. Motion is not shown.',
        zh='论文硬件图和此文件显示手指（含拇指）有 18 个关节，项目网页标注为 16 个。'
           '两个腕部框架共用转动中心，另提供两个运动自由度。原始文件简化了腕部零件和指垫，'
           '未显示肌腱、独立紧固件、外置驱动器、电子设备及机械臂。采用灰色展示。仿真文件中拇指根部等'
           '关节的行程小于论文报告的活动范围，不展示运动。')],
))


CATALOG.append(dict(
    gri='mir-mobile-industrial-robots-mir250', cat='amr', variant='MiR250 – DFKI community model',
    src='git:https://github.com/DFKI-NI/mir_robot@0f32785392019e19dc8919e573f63ab3c85b5c0c:mir_description/urdf/mir.urdf.xacro',
    author='Martin Günther (DFKI GmbH) and contributors', origin='community', license='BSD-3-Clause', license_file='LICENSE',
    opts=dict(motion=r'(?!)', xacro_args=dict(mir_type='mir_250'), colour=[.48, .49, .52, 1],
              parts={r'laser': 'sensor', r'wheel|caster': 'wheel', r'base_link': 'base'}),
    ref_images=[dict(
        url='https://a.storyblok.com/f/230581/2000x1248/71f728b230/mir250-transparent.png',
        page='https://mobile-industrial-robots.com/products/robots/mir250',
        note='MiR250 without shelf or load, showing the deck, wheels and opposite corner cut-outs.')],
    claims=[
        'The DFKI-NI ROS project README explicitly documents mir_type:=mir_250. The xacro uses mir_250_base.stl, '
        'two drive wheels, four swivelling caster assemblies and two scanner meshes. Not the default mir_100.',
        'Measured native unscaled 800.33 × 580.33 mm against the maker’s 800 × 580 mm. '
        'Tires on Z0, chassis top at 303 mm; simulated scanner geometry reaches 307.12 mm vs nominal 300 mm. '
        'Scanner positions are approximate, not for navigation. The URDF inertias total 106.64 kg, not the '
        'maker’s 94 kg. Static visual mesh only; inertia and motion data not exported.',
    ],
    photo_resolution=[
        dict(part='Scanner', kind='c', note='Generic scanner shapes at approximate corner positions project 4 mm above the chassis in the community file.'),
        dict(part='Top deck', kind='c', note='The reference deck is flush. Generic scanner tops in the community model stand 4 mm proud at two opposite corners, as disclosed.'),
        dict(part='Light', kind='c', note='Signal lenses and illuminated strips are not separately rendered.'),
        dict(part='Wheel', kind='c', note='The community mesh has plain tyres, rims and caster forks.'),
        dict(part='Caster', kind='c', note='The caster bracket geometry has less detail than the manufacturer photo.'),
        dict(part='Port', kind='c', note='The panel features are shallow and the individual connector contacts are not resolved.'),
        dict(part='Connector', kind='c', note='The connector housings are simplified in the deck mesh.'),
    ],
    limits=[dict(
        en='Static community model of the unloaded MiR250, without a top module. Corner scanners are approximate '
           'and project slightly above the deck. The model is about 307 mm high versus 300 mm specified. '
           'Wheels, caster brackets, lights, buttons, connectors and panel details are simplified and shown in grey. '
           'Its simulation mass differs from the robot’s '
           'published weight. This is not a navigation, clearance or load-planning model.',
        zh='社区制作的空载 MiR250 静态模型，未安装顶部模块。角部扫描仪为近似外形，略高于顶板。'
           '模型高度约 307 毫米，厂家标称 300 毫米。车轮、脚轮支架、灯具、按钮、接口及面板细节有所简化，统一以灰色显示。'
           '仿真质量与公布的实机重量不同。'
           '不可用于导航、净空或负载规划。')],
))

CATALOG.append(dict(
    gri='new-york-university-ruka', cat='dexterous-hand', variant='RUKA – original five-finger hand',
    src='git:https://github.com/ruka-hand/RUKA@fe4f60805e7415bbeda8e7d49ef6fc094d653c41:assets/xml/hand_assembly.xml',
    author='RUKA research team (NYU)', origin='lab', license='MIT', license_file='LICENSE',
    review_source_tree=True,
    opts=dict(upright=True, yaw_deg=210, motion=r'(?!)', colour=[.55, .57, .59, 1],
              parts={r'^Palm': 'palm', r'^Thumb': 'thumb', r'^(Index|Middle|Ring|Pinky)': 'fingers'}),
    ref_images=[
        dict(page='https://arxiv.org/abs/2504.13165', pdf='https://arxiv.org/pdf/2504.13165',
             pdf_page=3, pdf_full_page=True, note='RUKA paper, Fig. 3: hand, joint layout and tendon routing.'),
        dict(url='https://ruka-hand.github.io/static/images/strength_test.png', page='https://ruka-hand.github.io/',
             note='Physical RUKA in three strength tests, with pads, external drive and test equipment.')],
    claims=[
        'The original NYU project at https://ruka-hand.github.io/ links ruka-hand/RUKA and paper 2504.13165. '
        'Source hand_assembly.xml uses 16 visual meshes: palm and three segments on each digit. '
        'The native open pose spans 180.3 × 81.7 × 217.4 mm including the spread thumb. '
        'Every finger segment has mesh vertices within 0.4 mm of its parent. No scale adjustment.',
        '15 finger hinges (3 per digit). The simulation gives each a separate control. The actual 11 motors '
        'drive the three thumb axes and two groups per other finger because PIP and DIP are coupled (Fig. 3). '
        'Palm_Joint is an unactuated 0.01 mm simulation slide. It is not a wrist. '
        'File travel: MCP 2.44222 rad, both distal finger hinges 2.09, thumb 3.314/1.57/2.09, '
        'consistent with the paper’s 140°, 120°, 190°/90°/120°. No physical actuation or inertia inferred.',
    ],
    photo_resolution=[
        dict(part='Tendon', kind='c', note='The simulation uses separate controls and has no rendered tendon routing or springs.'),
        dict(part='Fingertip', kind='c', note='The hand file simplifies contact surfaces and omits separate coloured pads.'),
        dict(part='Finger pads', kind='c', note='The physical pads have distinct coloured surfaces; the hand mesh represents them as integral grey contact areas.'),
        dict(part='Wrist', kind='c', note='This file contains the hand only. The external actuator housing and arm are not included.'),
        dict(part='External motor housing', kind='c', note='The external motor assembly belongs to the test rig and is not present in the hand file.'),
    ],
    limits=[dict(
        en='The original RUKA hand, shown open in grey. The physical hand uses 11 motors for 15 finger joints. '
           'The simulation controls these joints separately. It simplifies the finger pads and mounting details '
           'and leaves out tendons, springs, separate fasteners, the external motor housing and the arm. '
           'No motion or grasp strength is simulated here.',
        zh='初代 RUKA 手，灰色张开展示。实物以 11 台电机驱动 15 个手指关节，仿真文件则分别控制这些关节。'
           '文件简化了指垫与安装细节，未包含肌腱、弹簧、独立紧固件、外置电机箱和机械臂。此处不模拟运动或抓力。')],
))

CATALOG.append(dict(
    gri='seed-robotics-rh8d', cat='dexterous-hand', variant='RH8D – right hand with wrist, forearm and optional fingertip sensors',
    src='git:https://github.com/seedrobotics/RH8D_description@2f3e3d3c8c9d5a2d313ea39f0bcf763e92bdd7c0:urdf/rh8d_right.urdf',
    author='Seed Robotics and Nicolas Frick (NICOL)', origin='maker', license='MIT', license_file='LICENSE',
    review_source_tree=True,
    opts=dict(yaw_deg=35, motion=r'(?!)', colour=[.48, .50, .53, 1],
              parts={r'^r_forearm': 'arm', r'^r_palm_axis': 'wrist', r'^r_palm': 'palm',
                     r'^r_thumb': 'thumb', r'^r_(index|middle|ring|little)': 'fingers'}),
    ref_images=[dict(
        url='https://images.squarespace-cdn.com/content/v1/5db846da1bb60d0407fed0ac/1622569749748-CM8RJ7VQL408RQMRCGNI/RH8D_Mechanics.png',
        page='https://www.seedrobotics.com/rh8d-adult-robot-hand',
        note='RH8D illustrated mechanics: the three wrist axes, finger coupling and right-hand orientation.'),
        dict(page='https://www.seedrobotics.com/rh8d-adult-robot-hand',
             pdf='https://storage.seedrobotics.com/marketing_materials/2021brochures/SeedRobotics2021_RH8DAdultSizeDexterousRobotHand_web.pdf',
             pdf_page=2, pdf_full_page=True, note='RH8D brochure, palm and actuator layout.')],
    claims=[
        'https://kb.seedrobotics.com/doku.php?id=start links the seedrobotics GitHub account. '
        'The RH8D_description ROS package maintained at seedrobotics.com identifies Nicolas Frick’s '
        'MIT-licensed NICOL description as the geometry source. Both the repository LICENSE (Seed Robotics '
        'and Nicolas Frick) and package.xml say MIT. Only those public simulation assets are used. '
        'No customer-only manufacturing CAD is used.',
        '19 revolute joints: three at the wrist, four on the thumb and three on each finger. '
        '11 mimic followers leave eight independently controlled axes: three wrist, two thumb, '
        'index, middle and combined ring/little. The RH8D mechanics diagram corroborates the coupling.',
        'Native neutral pose 147.76 × 99.66 × 340.31 mm including the forearm and outstretched thumb. '
        'Simulation inertias sum to 1.259 kg, including repeated masses for different phalanges. '
        'This is not the rated 620 g and is not exported.',
    ],
    photo_resolution=[
        dict(part='Fingertip', kind='c', note='The simulator has simplified tips; pad colours and sensor details vary from the photo.'),
        dict(part='Sensor', kind='c', note='Sensor meshes at the fingertips depict optional equipment in the ROS model, not standard equipment or sensing behaviour.'),
        dict(part='Joint', kind='c', note='Small joint details and exposed fasteners are simplified in the simulation.'),
        dict(part='Forearm', kind='c', note='The standalone simulation file simplifies fasteners and connectors on the forearm.'),
        dict(part='Wiring', kind='c', note='Internal actuation and cable routing are not represented in the surface meshes.'),
    ],
    limits=[dict(
        en='Right hand with wrist and forearm, shown in grey from Seed Robotics’ ROS simulation. '
           'The fingertip sensors shown are optional. Their housings, pads, joints, fasteners and connectors are simplified. Internal drives and '
           'wiring are not shown. The simulation mass differs from the specified 620 g. This static view '
           'does not reproduce mass, tendon coupling or sensor operation.',
        zh='采用 Seed Robotics 的 ROS 仿真文件，灰色静态展示右手、手腕和前臂。所示指尖传感器为选配件。传感器外壳、指垫、关节、紧固件及接口有所简化，'
           '未显示内部驱动机构和线缆。仿真质量与标称的 620 克不同。此处不模拟质量、腱传动耦合或传感器功能。')],
))

CATALOG.append(dict(
    gri='the-robot-studio-robot-nano-hand', cat='dexterous-hand', variant='Robot Nano Hand – hand assembly 03e',
    src='git:https://github.com/TheRobotStudio/robot-nano-hand@baace3d99f564c6b74bbcf2c29998a6f803a5c85:STEP/Complete_Hand_06_Final_Print_03e.STEP',
    author='The Robot Studio (TRS)', origin='maker', license='MIT', license_file='LICENSE',
    review_source_tree=True,
    opts=dict(up='y', yaw_deg=190, step=dict(keep=r'^NAUO', tol=(.035, .18)),
              colour=[.74, .75, .76, 1], part_colours={r'^NAUO([79]|1[0235689]|20)$': [.28, .29, .31, 1]},
              parts={r'^NAUO(3[6-9]|4[01])$': 'thumb', r'^NAUO(4[2-9]|5[0-9]|6[0-5]|3[1-4])$': 'fingers',
                     r'^NAUO': 'palm'}),
    ref_images=[dict(
        url='https://i.vimeocdn.com/video/1284118252-b5b3920e15e55e8e23d34c06bdbaa10b25ed20a7eda5fb2fa_1280x720?region=us',
        page='https://www.therobotstudio.com/#robotnanohand',
        note='Cover image of the Robot Nano Hand demonstration embedded by The Robot Studio. The hand is on the right, on a separate stand.')],
    claims=[
        'The Robot Studio embeds https://vimeo.com/638657958 in the Robot Nano Hand section. Co-developer '
        'Silicon Highway credits Rob Knight of The Robot Studio in its description. TheRobotStudio/robot-nano-hand '
        'contains one complete STEP, a 2023 AP203 millimetre assembly. Use that assembly alone, without mixing '
        'the different print revisions or stand parts in the STL directory.',
        'Source coordinates in mm: Y -107.39 to +113.64 from palm base to longest finger, X -18.54 to +88.11, '
        'Z -122.29 to +19.43 including the forward thumb. All 60 terminal solids: two palm pieces, ten SCS0009 '
        'servos, winches and horns, four finger pivots, four six-piece finger groups and thumb assembly. '
        'Dimensions describe only this pose. No actuator performance, joint count or working tendon path inferred.'],
    photo_resolution=[
        dict(part='Stand', kind='c', note='Desktop stand and controller are separate equipment outside the complete hand STEP.'),
        dict(part='Thumb', kind='c', note='In the STEP the thumb points forward, whereas the demonstration shows the same hand with the thumb spread.'),
        dict(part='Wiring', kind='c', note='Servo wiring is not drawn in the STEP file.'),
        dict(part='Tendon', kind='c', note='No routed tendons in the assembly; the winches, horns and linkages are present.')],
    limits=[dict(
        en='The hand assembly alone, from The Robot Studio’s STEP file. The four fingers are extended and the thumb '
           'projects forward. The demonstration stand, computer, camera, wiring and tendons are not included. '
           'Finishes are illustrative. This static view does not simulate movement or gesture recognition.',
        zh='仅展示 The Robot Studio 的 STEP 手部总成。四指伸展，拇指向掌前突出。不包含演示台架、计算机、'
           '相机、线缆和肌腱。配色为示意。此静态视图不模拟运动或手势识别。')],
))

CATALOG.append(dict(
    gri='brainco-revo-3', cat='dexterous-hand', variant='Revo 3 U21 – 21-axis Basic right hand (UBR1)',
    src='git:https://github.com/BrainCoTech/brainco-description@e85cf1f7bb593551fca5152f4241b59edcda6b59:revo3_system/urdf/revo3_right.urdf',
    author='BrainCo', origin='maker', license='Apache-2.0', license_file='LICENSE',
    opts=dict(motion=r'(?!)', yaw_deg=90,
              parts={r'thumb': 'thumb', r'right_(?:index|middle|ring|little|pinky)': 'fingers', r'.': 'palm'},
              part_colours={r'_led_link$': [.23, .27, .38, 1]}),
    ref_images=[
        dict(page='https://brainco.tech/docs/revolimb-hand/en/revo3/parameters.html',
             url='https://brainco.tech/docs/revolimb-hand/images/revo3_dimensions.png',
             note='Revo 3 dimensions, dorsal view. Wrist interface extends 15 mm below the 216 mm hand.'),
        dict(page='https://brainco.tech/docs/revolimb-hand/en/revo3/parameters.html',
             url='https://brainco.tech/docs/revolimb-hand/images/revo3_rendering.png',
             note='Revo 3 hand in a flexed pose, from the product manual.')],
    claims=[
        'BrainCo labels the unsuffixed Revo 3 URDFs as non-tactile. In the later '
        'https://github.com/BrainCoTech/brainco-description/tree/17aefcdbb56efc03c78ac5a4a56f19f3ec71c466/revo3_system '
        'the equivalent 21-axis right Basic URDF is revo3_21dof/urdf/BC_Revo3_URDF_UBR1_V0W0_V100.urdf. '
        'All 57 visual mesh Git blobs, visual elements, joint definitions and inertias match the pinned right-hand file. '
        'The manual lists U21 Base: no tactile sensing. Four joints per finger plus five in the thumb. '
        'The 13-axis, ML and MX variants are separate files.',
        'At zero within the native joint limits the highest point is 230.63 mm above the wrist end. Subtract the '
        '15 mm interface on the drawing to obtain 215.63 mm, versus 216 nominal. Width excluding the spread thumb '
        'is 107.89 mm (108 nominal). The palm varies in thickness, about 50 mm near the wrist, 52.20 mm maximum. '
        'The open thumb takes the overall width to 203.31 mm.'],
    photo_resolution=[
        dict(part='Thumb', kind='c', note='The right thumb is extended in the source zero pose, as in the dimension drawing.'),
        dict(part='Status light', kind='c', note='The circular LED lens is a plain disc with no light or dot pattern.'),
        dict(part='Wrist', kind='c', note='The mounting rim is shown with simplified fasteners and no external cable.')],
    limits=[dict(
        en='The 21-axis Basic right hand, with the thumb spread and the 15 mm wrist interface included. '
           'The circular indicator is unlit. The finish, wrist fasteners and small details are simplified. '
           'The covers do not imply tactile sensing. This static view does not show grip force, motion or payload.',
        zh='21 轴基础版右手，拇指展开，含 15 毫米腕部接口。圆形指示灯未点亮，表面、腕部紧固件和细节有所简化。'
           '外覆件不代表具备触觉感知能力。此静态视图不展示握力、动作或负载能力。')],
))

CATALOG.append(dict(
    gri='pal-robotics-tiago-pro', cat='mobile-manipulator',
    variant='TIAGo Pro – dual arms with PAL Pro grippers, omnidirectional base',
    src='git:https://github.com/pal-robotics/tiago_pro_robot@9a1fb8e48e7da22fe932c2dc1f8fc2528571c094:tiago_pro_description/robots/tiago_pro.urdf.xacro',
    author='PAL Robotics', origin='maker', license='Apache-2.0', license_file='LICENSE',
    opts=dict(packages={
        **PAL_UTILS, 'pal_sea_arm_description': PAL_SEA + 'pal_sea_arm_description',
        'tiago_pro_head_description': 'git:https://github.com/pal-robotics/tiago_pro_head_robot@fe6c976eb7a5ece1b449ca2afb268f9bfcb48e11:tiago_pro_head_description',
        'omni_base_description': 'git:https://github.com/pal-robotics/omni_base_robot@b52da1405031e39b99c2df6fb5f68c7b6b33a6ed:omni_base_description',
        'pal_pro_gripper_description': 'git:https://github.com/pal-robotics/pal_pro_gripper@5c27e306a582090e45238fe22e7a479b0daade77:pal_pro_gripper_description',
        'realsense2_description': 'git:https://github.com/realsenseai/realsense-ros@960306819f45006ca3f903aa046bed32c509679a:realsense2_description'},
        xacro_args=dict(camera_model='realsense-d435'), include_macro_notices=['realsense2_description'],
        omit_material_include='$(find pal_urdf_utils)/urdf/materials.urdf.xacro',
        motion=r'(?!)', yaw_deg=-55, colour=[.74, .76, .77, 1],
        part_colours={r'^arm_|^gripper_': [.34, .35, .38, 1], r'^wheel_|^suspension_|^base_.*laser': [.28, .29, .31, 1],
                      r'^head_screen|^head_front_camera': [.25, .27, .30, 1], r'^torso_fixed_column': [.41, .42, .45, 1]},
        cfg=dict(torso_lift_joint=.195, gripper_left_finger_joint=.07, gripper_right_finger_joint=.07,
                 arm_left_1_joint=.36, arm_left_2_joint=-1.45, arm_left_3_joint=.2, arm_left_4_joint=-1.68,
                 arm_right_1_joint=-.36, arm_right_2_joint=-1.45, arm_right_3_joint=-.2, arm_right_4_joint=-1.68),
        parts={r'^wheel_|^suspension_': 'wheel', r'^base_.*laser': 'sensor', r'^base_': 'base',
               r'^torso_': 'torso', r'^arm_': 'arm', r'^gripper_': 'gripper', r'^head_': 'head'}),
    ref_images=[
        dict(page='https://docs.pal-robotics.com/edge/hardware/tiagopro/hardware-overview.html',
             url='https://docs.pal-robotics.com/edge/_images/tiagopro-profiles.png',
             note='PAL hardware overview: side profile of TIAGo Pro, two PAL Pro grippers and mecanum base.'),
        dict(page='https://pal-robotics.com/robot/tiago-pro/',
             url='https://pal-robotics.com/wp-content/uploads/2025/01/TechSpecs_TIAGoPro-ENG-scaled.webp',
             note='Physical platform, 120–155 cm tall, 50 × 72 cm footprint and 23 DoF including grippers.'),
        dict(page='https://tiago-pro-documentation.pal-robotics.com/tiago_pro/arms.html',
             url='https://tiago-pro-documentation.pal-robotics.com/figures/tiago_pro/tiago_pro_arms.png',
             note='Seven axes per arm, side and top views of spherical-wrist arm.')],
    claims=[
        'TIAGo Pro Xacro with two tiago-pro arms and PAL Pro grippers. No teleoperation arms. '
        'The 23 axes count 14 arm joints, two independent gripper commands, two neck joints, one torso lift and four wheels. '
        'The gripper bases use base_link_tc.stl. They contact the seventh links at both wrists in this pose.',
        'Measured 716.29 × 497.21 mm base versus 72 × 50 cm. Height 1193.4 mm lowered, 1543.4 mm raised by the '
        '350 mm torso slide. Displayed with 195 mm extension. '
        'J1 to the tool frame in the neutral pose measures 918.58 mm. PAL quotes 92 cm vertical reach for the robot '
        'on https://pal-robotics.com/robot/tiago-pro/ and 96 cm arm reach in its hardware overview. Neither is inferred '
        'from this bent pose. ROS inertia entries total 62.45 kg; not equivalent to a published product weight.',
        'The Head table at https://docs.pal-robotics.com/edge/hardware/tiagopro/hardware-overview.html specifies '
        'Intel RealSense D435. Select the matching native camera_model:=realsense-d435 option. Its PAL cover '
        'mesh and the camera box from the Apache-2.0 RealSense ROS macro are retained. '
        'No camera CAD file is imported. The PAL utilities supply generic scanner visuals.',
        'The separate materials.urdf.xacro palette has a noncommercial notice; the importer excludes that '
        'include before expansion and applies independent greys. No force-torque plugins enabled. All 53 unique '
        'included files in this expansion were checked separately. No link or joint definition changed. '
        'The projecting rear tray is a connected 240 × 300 × 6 mm shell in the native torso_lift_link.stl. '
        'The review packet contains xacro-audit.txt (input files, pins, licence checks and tray bounds), '
        'entry-without-palette.xacro (top-level source after excluding the palette), expanded-robot.urdf, '
        'torso-source.png (projections before conversion) and torso-source.stl (unaltered native Git blob '
        '21821521551556c6205e2c35bb73483413a1cb21, tiago_pro_description/meshes/torso/torso_lift_link.stl).'],
    photo_resolution=[
        dict(part='Camera', kind='c', note='The source represents the camera with a box, with no individual lenses.'),
        dict(part='Display', kind='c', note='The simulated head has a plain screen, without animated eyes.'),
        dict(part='Head and face', kind='c', note='The head has a plain screen, no face graphics, and a camera box without individual lens detail.'),
        dict(part='Wheel', kind='c', note='The wheel assemblies use surface meshes without individual roller motion.'),
        dict(part='Torso', kind='c', note='The lift column is smooth; the concertina cover and separate controls are simplified.'),
        dict(part='Body covers', kind='c', note='Chest, shoulder and lift cover seams are simplified in the PAL visual meshes.'),
        dict(part='Chest and shoulder covers', kind='c', note='PAL supplies continuous outer shells with fewer seams than the physical panels.'),
        dict(part='Connectors and ports', kind='c', note='The base has simplified connector shapes and lacks the two-tone panel finish.'),
        dict(part='Tray', kind='c', note='The platform behind the shoulders is the notebook tray in the PAL torso mesh.'),
        dict(part='Lift', kind='c', note='The ROS model represents the extensible bellows as a plain column.'),
        dict(part='Gripper', kind='c', note='The PAL Pro grippers have simplified mounts, joint hardware and fingertip surfaces.'),
        dict(part='Scanner', kind='c', note='Generic scanner shapes do not depict specific sensor internals or functions.')],
    limits=[dict(
        en='Static PAL ROS model in illustrative greys, torso raised 195 mm and arms bent. The rear tray is included. '
           'The screen is blank. The D435 camera, scanners, chest and shoulder covers, lift bellows, gripper mounts, ports, '
           'rollers and fasteners are simplified. '
           'The model’s inertial values differ from the product’s weight. This view does not indicate working reach, '
           'clearance, payload or sensing performance.',
        zh='PAL 的 ROS 静态模型，以灰色示意，躯干升高 195 毫米，双臂弯曲，含后置托盘。屏幕未显示图像。D435 相机、扫描仪、胸部及肩部外壳、'
           '升降波纹罩、夹爪安装座、接口、滚轮和紧固件有所简化。仿真惯性参数与产品重量不同。此图不表示工作范围、净空、负载或感知性能。')],
))

CATALOG.append(dict(
    gri='hiwonder-rosorin-pro', cat='education', variant='ROSOrin Pro – Mecanum base with arm and parallel gripper',
    src='git:https://github.com/Hiwonder/ROSOrin-Pro@c155130387f187982d606b6debc2a03d39451b76:ROS2/src_ros2/src/simulations/rosorin_description/urdf/pro/rosorinpro.xacro',
    author='Hiwonder', origin='maker', license='MIT', license_file='LICENSE',
    opts=dict(xacro_env_properties=dict(MACHINE_TYPE='ROSOrin_Mecanum_Pro', LIDAR_TYPE='SCLIDAR'),
              motion=r'(?!)', yaw_deg=-90, colour=[.68, .72, .76, 1],
              part_colours={r'^(lidar_frame|camera_link)$': [.34, .37, .40, 1],
                            r'^(?:gripper|[lr](_in|_out)?)_link$': [.37, .40, .43, 1]},
              parts={r'^(?:camera|lidar)': 'sensor', r'^base_link$': 'base', r'^link[1-5]$': 'arm',
                     r'^(?:gripper|[lr](_in|_out)?)_link$': 'gripper'}),
    claims=[
        'Hiwonder ROSOrin-Pro, orin-nano branch, ROS2 pro/rosorinpro.xacro. The two top-level environment properties '
        'select the Mecanum Pro base and SCLIDAR; expanded links and joints compared equal to the native Xacro expansion. '
        'The lidar mesh is common to the scanner choices. The same visual assets appear on the orin-nx branch. '
        'The single base_link mesh contains the wheels, roller assemblies, chassis and display. The review packet includes '
        'native-base.stl and native-base.png (unmodified base and side/top projections), native-geometry.xml and '
        'converted-input.xml (links and joints with paths normalized), and source-check.txt with all 16 original '
        'mesh Git hashes, part groups and native versus final triangle counts. No new geometry is added.',
        'Zero pose: 284.257 × 211.947 × 544.648 mm, versus the Ultimate Kit specification of 284 × 212 × 544 mm. '
        'Six independent servo positions: joint1–joint5 plus r_joint in the gripper, five further joints mimic r_joint. '
        'The depth camera attaches to link4 via camera_link0. No chassis motion or electronics are inferred.'],
    photo_resolution=[
        dict(part='Arm', kind='c', note='The unbent zero pose is taller than the folded pose in the photograph.'),
        dict(part='Gripper', kind='c', note='Hiwonder models the two-finger linkage with simplified pads and fasteners.'),
        dict(part='Scanner housing and arm pedestal', kind='c', note='The shared simulation housing and support posts simplify the exposed assembly beneath the arm.'),
        dict(part='Lidar', kind='c', note='The manufacturer uses one generic scanner mesh for multiple choices.'),
        dict(part='Depth camera', kind='c', note='The camera case is simplified, with no functional optical detail.'),
        dict(part='Wheels', kind='c', note='The roller wheels are integrated in the chassis mesh and do not turn.'),
        dict(part='Display', kind='c', note='The screen, chassis markings and small fittings are simplified.'),
        dict(part='Connectors and ports', kind='c', note='Small connectors, port details and fasteners are simplified on Hiwonder’s original meshes.'),
        dict(part='Wiring', kind='c', note='The simulation meshes omit external wiring.')],
    limits=[dict(
        en='The Mecanum Pro with the arm upright, rather than folded as in the photo. The four wheels and display '
           'are part of one chassis mesh. The scanner housing is generic. The arm pedestal, depth camera, gripper, screen, '
           'ports, connectors, fasteners and surfaces are simplified, with no wiring or markings. The colours are illustrative. '
           'This static view does not identify the installed electronics or simulate driving, grasping or sensing.',
        zh='麦克纳姆轮 Pro 版，机械臂竖直伸展，照片中则为弯曲姿态。四个车轮和显示屏与底盘为一体模型。'
           '雷达外壳为通用示意。机械臂基座、深度相机、夹爪、屏幕、端口、连接器、紧固件和表面有所简化，不含布线和标识。配色为示意。'
           '此静态视图不能用于判断电子元件型号，也不模拟行驶、抓取或感知。')],
))

CATALOG.append(dict(
    gri='waveshare-electronics-roarm-m1', cat='education', variant='RoArm-M1 with gripper',
    src='roszip:https://files.waveshare.com/upload/f/fb/Roarm_ws.zip@1482f379f5eb2529d70ef5033d59cc1122482f61fca0d9bdb4e42a95c338964a!roarm_ws/src/roarm/urdf/roarm.urdf',
    author='Waveshare', origin='maker', source_label='Waveshare RoArm-M1 ROS 2',
    declared_license=dict(spdx='MIT', where=[
        'Waveshare RoArm-M1 ROS2 Package, roarm_ws/src/roarm/package.xml: '
        '<description>The URDF model of RoArm-M1</description> and <license>MIT</license>.']),
    opts=dict(cfg={'L1_to_L2': .65, 'L2_to_L3': -1.5, 'L3_to_L4': -.9}, motion=r'(?!)',
              yaw_deg=-90, colour=[.59, .62, .66, 1],
              part_colours={r'^(?:base|l5_)': [.45, .48, .52, 1]},
              parts={r'^base': 'base', r'^l[123]_': 'arm', r'^l4_': 'wrist', r'^l5_': 'gripper'}),
    ref_images=[
        dict(page='https://www.waveshare.com/roarm-m1.htm',
             url='https://www.waveshare.com/media/catalog/product/cache/1/image/560x560/9df78eab33525d08d6e5fb8d27136e95/r/o/roarm-m1-1.jpg',
             note='RoArm-M1 on its cross-shaped base, fingers together.'),
        dict(page='https://www.waveshare.com/roarm-m1.htm',
             url='https://www.waveshare.com/img/devkit/accBoard/RoArm-M1/RoArm-M1-details-size.jpg',
             note='RoArm-M1 dimension drawing with fingers spread.')],
    claims=[
        'The ROS2 Package on https://www.waveshare.com/wiki/RoArm-M1 contains the roarm model and its eleven STL files. '
        'The archive SHA-256 is the source revision. Only src/roarm is used, not the separate controller. '
        'Five independent joints including clamping. Five more joints follow the gripper driver.',
        'Original metres: 163.25 mm wide mounting foot, shoulder offset 41.051 mm. The two link lengths are '
        'hypot(119.401,119.401) = 168.859 mm and hypot(90.485,90.455) = 127.944 mm. The open linkage spans 161.4 mm. '
        'The source shoulder height of 115.4 mm is 0.34 mm below the drawing. All axes retain the maker placement.'],
    photo_resolution=[
        dict(part='Gripper', kind='c', note='Both fingers are open as in the dimension drawing, not closed as in the photo.'),
        dict(part='Base electronics', kind='c', note='The original base mesh shows a bracket without the full external electronics.'),
        dict(part='Arm', kind='c', note='A static bent pose uses the original shoulder, elbow and wrist joint coordinates.'),
        dict(part='Wiring', kind='c', note='The ROS model omits trailing wires.'),
        dict(part='Connectors and ports', kind='c', note='Small fittings on the board and servos are simplified.')],
    limits=[dict(
        en='The gripper is open as in the dimension drawing. The arm is shown in a fixed pose. The ROS model shows '
           'the bracket beside the base without its external electronics or loose wiring. Ports and fasteners are simplified. Colours are illustrative.',
        zh='夹爪按尺寸图张开，机械臂姿态固定。ROS 模型显示底座侧面的支架，未显示其外接电子元件和布线。端口和紧固件有所简化。颜色为示意。')],
))

CATALOG.append(dict(
    gri='waveshare-electronics-roarm-m2-s', cat='education', variant='RoArm-M2-S with gripper (EM0)',
    src='roszip:https://files.waveshare.com/wiki/RoArm-M2-S/Roarm_ws_em0.zip@1acef1b5f7a90fd2b341c5ac718f5b9cc3dcfcac3859f4fac35ca0ac197a67d2!roarm_ws_em0/src/roarm/urdf/roarm.urdf',
    author='Waveshare', origin='maker', source_label='Waveshare RoArm-M2-S ROS 2',
    declared_license=dict(spdx='MIT', where=[
        'Waveshare RoArm-M2-S gripper ROS2 package, roarm_ws_em0/src/roarm/package.xml: <license>MIT</license>. '
        'The description still reads “The URDF model of RoArm-M1”; the M2-S download and geometry are identified below.',
        'https://www.waveshare.com/wiki/RoArm-M2-S links Roarm_ws_em0.zip as the gripper model; '
        'its four-axis URDF and 236.82 mm link distinguish it from the five-axis M1.']),
    opts=dict(cfg={'L2_to_L3': 1.5707963267948966}, motion=r'(?!)', yaw_deg=0, colour=[.57, .60, .64, 1],
              part_colours={r'^(?:base|l4_)': [.43, .46, .50, 1]},
              parts={r'^base': 'base', r'^l[123]_': 'arm', r'^l4_': 'gripper'}),
    ref_images=[
        dict(page='https://www.waveshare.com/roarm-m2-s.htm',
             url='https://www.waveshare.com/media/catalog/product/cache/1/image/800x800/9df78eab33525d08d6e5fb8d27136e95/r/o/roarm-m2-s-1.jpg',
             note='RoArm-M2-S with standard gripper.'),
        dict(page='https://www.waveshare.com/roarm-m2-s.htm',
             url='https://www.waveshare.com/img/devkit/accBoard/RoArm-M2-S/RoArm-M2-S-details-size.jpg',
             note='RoArm-M2 dimensions. The lower view shows the gripper, the upper view the other tool.')],
    claims=[
        'https://www.waveshare.com/wiki/RoArm-M2-S links this exact ZIP under “RoArm-M2-S gripper ROS2 package”. '
        'The package.xml description and a launch comment say M1. The actual M1 has eleven bodies, five independent '
        'axes, 168.86 and 127.94 mm links and a cross foot. This EM0 archive has five bodies, four joints, a stacked '
        'electronics base and a fixed jaw on L3 with a moving jaw on L4. Only src/roarm geometry is used.',
        'At 90 degrees elbow: 123.06 mm from foot to shoulder; elbow offset 30 mm and rise 236.82 mm. '
        'Elbow to jaw pivot 215.99 mm and fixed tip projects 67.85 mm beyond it: 283.84 mm as on the gripper drawing. '
        'The SHA-256 pins the source ZIP. The EM1 wrist tool and the Pro variant are not used.'],
    photo_resolution=[
        dict(part='Arm', kind='c', note='The arm follows the right-angle pose in the lower dimension drawing.'),
        dict(part='Gripper', kind='c', note='The fixed jaw is part of the forearm; the moving finger is separate.'),
        dict(part='Table clamp', kind='c', note='The maker package shows the stacked base without the table clamp.'),
        dict(part='Base and mounting clamp', kind='c', note='The stacked base ends at the foot plate. The separate clamp in the drawing is absent as disclosed.'),
        dict(part='Wiring', kind='c', note='Loose wiring is absent from the original file.'),
        dict(part='Connectors and ports', kind='c', note='Board connectors and small fittings are simplified.')],
    limits=[dict(
        en='Waveshare links this four-axis file as its M2-S gripper model. The package description and a launch comment '
           'say M1, but the links and jaw match the M2-S drawing. One jaw is part of the forearm. The table clamp and '
           'loose wiring are absent. Electronics, ports and fasteners are simplified. Static pose, illustrative colours.',
        zh='微雪将此四轴文件列为 M2-S 夹爪模型。软件包描述和启动文件注释写作 M1，连杆与夹爪尺寸则与 M2-S 图纸吻合。'
           '一侧夹爪与前臂一体，不含桌夹和外接布线。电子元件、端口和紧固件有所简化。姿态固定，颜色为示意。')],
))

CATALOG.append(dict(
    gri='dexforce-w1-pro', cat='humanoid', variant='W1 Pro – mobile base and bare wrists, v030 simulation',
    src='roszip:https://huggingface.co/datasets/DexForceAI/embodichain_data/resolve/'
        '8b36610f881853d498b299ad18f50922c2a10f53/dexforce_w1/v030/w1.zip@'
        '5ee5109781efde2c1b57e9d5a544f4eec4dcfd2f591832bd4cb4edf873a51286!w1/robot.urdf',
    author='DexForce Technology Co., Ltd.', origin='maker', source_label='DexForce W1 v030, EmbodiChain',
    dataset_card_sha256='89d16513d1d2fb3886ac9b37df2772772844383f3ff4f5769c672669fabc2eb3',
    declared_license=dict(spdx='Apache-2.0', where=[
        'DexForceAI/embodichain_data: "license: apache-2.0" at '
        'https://huggingface.co/datasets/DexForceAI/embodichain_data/raw/8b36610f881853d498b299ad18f50922c2a10f53/README.md . '
        'Only the maker’s own dexforce_w1/v030/w1.zip bare body is used. No tools or third-party datasets.']),
    opts=dict(motion=r'(?!)', yaw_deg=-90, neutral_floor=.23,
              cfg={'LEFT_J2': -1.34, 'RIGHT_J2': 1.34, 'LEFT_J4': -.72, 'RIGHT_J4': .72},
              parts={r'^chassis': 'base', r'^(ankle|knee|buttock|waist)': 'torso',
                     r'^head': 'head', r'^(shoulder|elbow)': 'arm', r'^wrist': 'wrist'}),
    ref_images=[
        dict(page='https://github.com/DexForce/EmbodiChain/tree/7ae55b9d63338d3ec687f2ae5947bdf00b0c6b9f/docs/source/_static/robots',
             url='https://raw.githubusercontent.com/DexForce/EmbodiChain/7ae55b9d63338d3ec687f2ae5947bdf00b0c6b9f/docs/source/_static/robots/dexforcew1_v030.jpg',
             note='Maker’s v030 bare body, mobile base and exposed wrist interfaces.'),
        dict(page='https://www.dexforce.com/en/solutions/retail',
             pdf='https://static.dexforce.com/download-center/1789901585101-67947882-007a-4f7e-b6a1-399824beb01e.pdf',
             pdf_page=6, pdf_full_page=True, note='W1 handbook p7: Pro on wheels above, stationary Core below. Optional hands shown.')],
    claims=[
        'The v030 README and manifest in the dataset still list an earlier ZIP checksum. The exact current '
        'SHA-256 is published in https://raw.githubusercontent.com/DexForce/EmbodiChain/7ae55b9d63338d3ec687f2ae5947bdf00b0c6b9f/docs/source/_static/robots/dexforcew1_render.json '
        'with the v030 reference image and material changes. Compare the ZIP with the pinned dataset LFS entry. '
        'The body is 20 axes, not a model of the detachable hands or separate wheel drives.',
        'W1 handbook pp7–9: only Pro has the wheeled chassis. At zero in the URDF the two lower links measure '
        '340 mm each, hip to shoulders 385, shoulder spacing 402, arm projections 260 and 302; visual tip span '
        '1662.8 mm. Height 1635.72, chassis 682.64 long and yellow cover 550 wide, bumper width 558.94 mm. '
        'Wheels and castors are integral to chassis_base_link. The 34 DoF figure includes two drives and two '
        'optional six-axis hands. No joint motion or payload simulation is offered.'],
    photo_resolution=[
        dict(part='Hands', kind='c', note='The bare-body release stops at the wrist flanges. Hands are detachable accessories in the handbook.'),
        dict(part='Wrist flanges', kind='c', note='The maker’s bare-arm file ends in two dark tool mounts without fitted grippers.'),
        dict(part='Wheels', kind='c', note='Wheel and castor geometry is integral to the fixed chassis in this simulation model.'),
        dict(part='Connectors', kind='c', note='The connector internals are absent from the maker’s bare body.'),
        dict(part='Ports', kind='c', note='The base-front sensor recess is a simple dark opening.'),
        dict(part='Sensors', kind='c', note='The recessed front sensor and its mounting hardware have simplified surfaces.'),
        dict(part='Head', kind='c', note='The source keeps the side discs and screen but omits the distinct paired front lenses seen in the photo.'),
        dict(part='Vents', kind='c', note='The source retains the chest housing but simplifies the grille.'),
        dict(part='Exterior covers', kind='c', note='The simulation covers keep the housing outlines without a full grille pattern or all markings and fasteners.'),
        dict(part='Lenses', kind='c', note='The head optics are simplified shapes behind the dark fascia.')],
    limits=[dict(
        en='DexForce’s v030 mobile body ends at the wrist mounts. The hands in the photo are optional. '
           'The file has 20 body joints. The 34-axis specification also counts two drive wheels and two six-axis hands. '
           'Wheels are fixed to the base here. Its bumper spans 559 mm around a 550 mm cover. '
           'The head lenses, front sensor, ports, vents, fasteners, markings and finishes are simplified. Static pose.',
        zh='跨维 v030 移动机身模型展示至腕部安装面，照片中的灵巧手为选配件。文件含 20 个机身关节，'
           '整机 34 自由度还计入两个驱动轮及两只六自由度灵巧手。此处车轮与底盘为一体，'
           '外壳宽 550 毫米，含防撞条约 559 毫米。头部镜头、前置传感器、接口、通风孔、紧固件、标识和表面材质均有简化，姿态固定。')],
))

CATALOG.append(dict(
    gri='elephant-mycobot-280-uno', cat='education', variant='myCobot 280 UNO R4 – Arduino ROS 2 model on its mounting plate',
    src='git:https://github.com/elephantrobotics/mycobot_ros2@03e6f94e522c84ee8a07e8c08c0860b976169717:'
        'mycobot_description/urdf/mycobot_280_arduino/mycobot_280_arduino.urdf',
    author='Elephant Robotics', origin='maker', source_label='Elephant Robotics mycobot_ros2 / mycobot_description',
    license_file='mycobot_description/LICENSE',
    opts=dict(motion=r'(?!)', yaw_deg=90, colour=[.77, .80, .82, 1],
              parts={r'^g_base$': 'base', r'^joint1$': 'base', r'^joint2$': 'shoulder',
                     r'^joint[34]$': 'arm', r'^joint[56]': 'wrist'}),
    ref_images=[
        dict(page='https://docs.elephantrobotics.com/docs/mycobot_280UNO-R4-cn/1-ProductInformation/2.ProductParameter/2-ProductParameters.html',
             url='https://docs.elephantrobotics.com/docs/mycobot_280UNO-R4-cn/resource/1-ProductInformation/2.ProductParameter/280arduino.png',
             note='UNO R4 manual, §2: physical arm on the plate. Boards beside the arm are examples, not parts of the assembly.'),
        dict(page='https://docs.elephantrobotics.com/docs/mycobot_280UNO-R4-cn/1-ProductInformation/2.ProductParameter/2-ProductParameters.html',
             url='https://docs.elephantrobotics.com/docs/mycobot_280UNO-R4-cn/resource/1-ProductInformation/2.ProductParameter/worksize.png',
             note='UNO R4 arm-plane drawing: r=280 mm; compare the joint centres without the support plate.'),
        dict(page='https://docs.elephantrobotics.com/docs/mycobot_280UNO-R4-cn/3-FunctionsAndApplications/6.developmentGuide/ROS/12.2-ROS2/12.2.4-rivzIntroductionAndUse/',
             url='https://docs.elephantrobotics.com/docs/mycobot_280UNO-R4-cn/resource/3-FunctionsAndApplications/6.developmentGuide/ROS/12.2-ROS2/rviz2/280ar.png',
             note='UNO R4 manual, ROS 2 RViz: the result of ros2 launch mycobot_280_arduino test.launch.py.')],
    claims=[
        'For the UNO R4 the maker explicitly instructs ros2 launch mycobot_280_arduino test.launch.py in its RViz chapter. '
        'https://docs.elephantrobotics.com/docs/mycobot_280UNO-R4-cn/3-FunctionsAndApplications/6.developmentGuide/ROS/12.2-ROS2/12.2.4-rivzIntroductionAndUse/ . '
        'The pinned launcher names this exact URDF, despite its internal robot name "firefighter": '
        'https://github.com/elephantrobotics/mycobot_ros2/blob/03e6f94e522c84ee8a07e8c08c0860b976169717/mycobot_280/mycobot_280_arduino/launch/test.launch.py .',
        'https://docs.elephantrobotics.com/docs/mycobot_280UNO-R4-cn/3-FunctionsAndApplications/8.SupportingResources/8.2-ProductDrawings/ '
        'also explicitly calls its Arduino-labelled drawing myCobot 280 UNO R4. Only the BSD-2-Clause ROS package supplies geometry.',
        'Six revolute joints. At zero pose the three arm-plane offsets between J2 and J5 are 110.4, 96 and 73.18 mm '
        '(279.58 mm vs 280 mm working radius); transverse offset 64.621 mm. Plate 110 × 150 × 32 mm. '
        'The published envelope is not the height of the upright assembly. Joint limits are not displayed.'],
    photo_resolution=[
        dict(part=part, kind='c', note='The simulation shows a closed controller cover with simplified ports and a plain wrist display end, without external wiring.')
        for part in ('Base', 'Controller', 'Cover', 'Connectors', 'Ports', 'Board', 'Wiring', 'Cable', 'Wrist', 'Display', 'Fasteners', 'Markings')],
    limits=[dict(
        en='UNO R4 on the mounting plate from Elephant Robotics’ Arduino simulation, not the UNO Q. '
           'The controller cover is closed, the panel and wrist display are blank, and small fittings are simplified. External cables and separate accessories are not shown. '
           'The static view does not represent joint limits or the working envelope.',
        zh='这是小象机器人 Arduino 仿真文件中的 UNO R4 及安装板，并非 UNO Q。控制盒盖合上，面板和腕部显示屏留白，小型紧固件简化，未展示外接线缆，'
           '未展示另配附件。固定姿态不代表关节限位或工作范围。')],
))

CATALOG.append(dict(
    gri='agilex-robotics-nero', cat='industrial-arm', variant='NERO seven-axis arm with AgileX parallel gripper',
    src='git:https://github.com/agilexrobotics/agx_arm_urdf@680fa925cd00db7e2628563d2edc5540963045de:'
        'nero/urdf/nero_with_gripper_description.xacro',
    author='AgileX Robotics (MIT copyright: aalicecc)', origin='maker', source_label='AgileX Robotics / agx_arm_urdf – NERO',
    license_file='LICENSE', review_source_tree=True,
    opts=dict(xacro_mount='agx_arm_description/agx_arm_urdf', mesh_colours=True, neutral_floor=.27, motion=r'(?!)',
              cfg={'joint2': .73, 'joint4': 1.49, 'joint7': -.65, 'gripper': .018}, yaw_deg=75,
              parts={'^base_link$': 'base', '^link1$': 'shoulder', '^link[234]$': 'arm',
                     '^link[567]$|flange': 'wrist', '^gripper': 'gripper'}),
    ref_images=[
        dict(page='https://www.agilex.ai/products/nero-7-dof-humanoid-robot-arm',
             url='https://www.agilex.ai/raw/images/page-manage_69314a20866efa631c9812fa_1766369173408-476705878.jpg',
             note='AgileX NERO product gallery: standalone arm with a bare tool end. The GRI photo shows the gripper option used in this model.'),
        dict(page='https://www.agilex.ai/products/nero-7-dof-humanoid-robot-arm',
             url='https://www.agilex.ai/raw/images/page-manage_69314a20866efa631c9812fa_1766462331939-767912070.jpg',
             note='NERO dimension diagram: overall straight body length, not the working radius. The 86 mm base, yokes and wrist exclude the accessory gripper.')],
    claims=[
        'The NERO product page links the agilexrobotics GitHub organization. README_EN.md calls out this exact NERO gripper Xacro, '
        'and gives its standalone package layout agx_arm_description/agx_arm_urdf. Root MIT licence, no separate mesh licence or NOTICE. '
        'Original DAE visuals only, including the accessory from the same source; no Revo hands or PiPER parts.',
        'Seven revolute axes, plus a separate gripper drive with two mimic slides. The control link has no geometry by design. '
        'At zero the J2, J4 and J6 centres are 138, 448 and 718.01 mm above the mounting plane. '
        'J2–J4 310 + J4–J6 270.01 = 580.01 mm against 580 rated. Base 86 mm high; four Ø5.4 mounting holes on a 70 × 70 mm pattern offset 5 mm from the first axis. '
        'The manufacturer also pictures a bare actuator end and other tools. The simulated limits and inertia differ from the product table; neither is a visitor specification. '
        'See sources/geometry.json for the comparison of the decoded GLB with the original rigid link transforms and mounting pattern.'],
    photo_resolution=[dict(part=p, kind='c', note='Fine markings, status lights, sockets, bolts and finishes are simplified on the maker simulation.')
                      for p in ('Markings', 'Logo', 'Lighting', 'Ports', 'Connector', 'Cables', 'Fasteners', 'Gripper pads')],
    limits=[dict(en='Seven-axis NERO with the optional AgileX parallel gripper slightly open. The 580 mm reach is measured to the wrist, not the fingertips. '
                    'This fixed pose does not show travel limits or load capacity. Markings, finishes, finger pads, lights, ports and fasteners are simplified. External cables are omitted.',
                 zh='七轴 NERO 配选装的松灵平行夹爪，夹爪微张。580 毫米臂展按腕部计算，不含指尖。固定姿态不表示关节限位或负载能力。'
                    '标识、表面处理、指垫、指示灯、接口与紧固件有所简化，未展示外接线缆。')],
))

CATALOG.append(dict(
    gri='agilex-robotics-piper-x', cat='cobot', variant='PiPER X with spherical wrist and AgileX parallel gripper',
    src='git:https://github.com/agilexrobotics/agx_arm_urdf@680fa925cd00db7e2628563d2edc5540963045de:'
        'piper_x/urdf/piper_x_with_gripper_description.xacro',
    author='AgileX Robotics (MIT copyright: aalicecc)', origin='maker', source_label='AgileX Robotics / agx_arm_urdf – PiPER X',
    license_file='LICENSE', review_source_tree=True,
    opts=dict(xacro_mount='agx_arm_description/agx_arm_urdf', mesh_colours=True, neutral_floor=.27, motion=r'(?!)',
              cfg={'joint2': .88, 'joint3': -1.25, 'joint4': .84, 'joint5': .12, 'gripper': .018}, yaw_deg=-75,
              parts={'^base_link$': 'base', '^link1$': 'shoulder', '^link[23]$': 'arm',
                     '^link[456]$|flange': 'wrist', '^gripper': 'gripper'}),
    ref_images=[
        dict(page='https://www.agilex.ai/products/piper-x-6-dof-robotic-arm-spherical-wrist',
             url='https://www.agilex.ai/raw/images/page-manage_6979dfa6866efa631c991cff_1769652274694-111021929.jpg',
             note='AgileX PiPER X on a mobile platform in a different pose, with the spherical wrist. The platform is not part of the arm.'),
        dict(page='https://www.agilex.ai/products/piper-x-6-dof-robotic-arm-spherical-wrist',
             url='https://www.agilex.ai/raw/images/page-manage_6979dfa6866efa631c991cff_1769596174618-862183754.jpg',
             note='AgileX PiPER X dimension drawing: shoulder axis 123 mm high, upper arm 285.03 mm, reach 669.59 mm to the end fitting, without the accessory.')],
    claims=[
        'The AgileX product page identifies the official GitHub organization. Its repository README_EN.md distinguishes piper_x from piper, piper_h and piper_l, '
        'and specifies the ROS submodule layout. MIT on the model repository with no separate mesh licence or NOTICE. '
        'Only piper_x and the accessory agx_gripper provide visual geometry. The listing photo shows the same type of gripper.',
        'Six revolute axes plus one accessory with two mimic slides; the gripper drive frame has no visual by design. Shoulder centre 123 mm above base, '
        'J2–J3 285.03 mm. Native J3–J4 273.64, J4–J5 74.66 and J5–J6 35 mm. The diagram uses a different split of the wrist. '
        'The lengths sum to 668.33 mm before the end fitting vs 669 nominal; the drawing labels 669.59 mm. No rescaling. '
        'See sources/geometry.json for the four 70 mm mounting pitches, remeasured on the decoded GLB, and a rigid fit of each original link to its final posed vertices. '
        'The simulation and specification table differ on joint stops and mass. These data are not used to demonstrate motion or loads.'],
    photo_resolution=[dict(part=p, kind='c', note='Small labels, connectors, screw heads, lights, finger pads and surface colours are simplified as disclosed.')
                      for p in ('Markings', 'Logo', 'Lighting', 'Ports', 'Connector', 'Cables', 'Fasteners', 'Gripper pads')],
    limits=[dict(en='Six-axis PiPER X with a spherical wrist and the optional AgileX parallel gripper. The 669 mm nominal reach excludes the gripper. '
                    'This fixed pose does not show travel limits or load capacity. Markings, surface colours, finger pads, ports, lights and fasteners are simplified. External cables are omitted.',
                 zh='六轴 PiPER X 采用球形腕部，配选装的松灵平行夹爪。标称臂展 669 毫米不含夹爪。固定姿态不表示关节限位或负载能力。'
                    '标识、表面颜色、指垫、接口、指示灯与紧固件有所简化，未展示外接线缆。')],
))

CATALOG.append(dict(
    gri='elephant-myagv-pro', cat='amr', variant='myAGV Pro – Mecanum wheels and top LiDAR',
    src='git:https://github.com/elephantrobotics/agv_pro_ros2@ac17d2253e6d734e5c4e3ea077e58310b5d83792:'
        'agv_pro_description/urdf/agv_pro.urdf',
    author='Elephant Robotics', origin='maker', source_label='Elephant Robotics agv_pro_description',
    license='BSD-3-Clause', license_file='LICENSE',
    opts=dict(expand_xacro=True, motion=r'(?!)', yaw_deg=-84, colour=[.54, .56, .59, 1],
              part_colours={r'wheel|laser': [.29, .31, .33, 1]},
              parts={r'base_link': 'base', r'wheel': 'wheel', r'laser': 'sensor'}),
    ref_images=[
        dict(page='https://docs.elephantrobotics.com/docs/myAGV_Pro_en/2-ProductFeature/2.3-StructuralDrawing.html',
             url='https://docs.elephantrobotics.com/docs/myAGV_Pro_en/resources/2-ProductFeature/2.3/StructuralDrawing.png',
             note='Structural drawing, including the small round unit above rail height; 530.7 × 359.8 × 244.2 to the rails.'),
        dict(page='https://www.elephantrobotics.com/en/myagv-pro/',
             url='https://static.elephantrobotics.com/wp-content/uploads/2025/07/%E9%BA%A6%E8%BD%AE%E6%A0%87%E5%87%86%E8%A7%86%E8%A7%89-%E5%AF%BC%E8%88%AA%E7%89%88-en.png',
             note='Mecanum wheels, sensor and charging options; the example shows a different LiDAR and charging panel.'),
    ],
    claims=[
        'Elephant Robotics links agv_pro_ros2 in its myAGV Pro manual, '
        'https://docs.elephantrobotics.com/docs/myAGV_Pro_en/6-SDKDevelopment/6.2-ApplicationBaseROS2/6.2.1-ROS2_Introduction.html . '
        'Only the agv_pro_description package supplies visuals. The empty namespace expands to unchanged vertices for all six STL files. '
        'The URDF has four wheel joints, a fixed laser and empty IMU and camera frames.',
        'Variant evidence: the four wheel_*_link.stl files have diagonally inclined rollers of opposite handedness, '
        'and laser_link.stl is a round unit above the deck. The native STL files and their separate projections '
        '(sources/native-meshes.png) accompany the evidence packet. sources/measured.json records their Git blob IDs '
        'and the extents of the decoded GLB vertices matched back to each mesh in the original reference frame.',
        'Native tire contact to rail: 244.24 mm, laser top: 258.14 mm. Overall 530.68 × 359.80 mm, '
        'wheel centres 343.09 mm apart longitudinally, rails 400 mm long; compare manual 530.7 × 359.8, '
        '343.1 and 400 mm. The 245 mm nominal height is to the rails. Simulation masses total 20.32 kg vs '
        '40 kg product; no mass, motion or navigation data exported.'],
    photo_resolution=[
        dict(part=part, kind='c', note='Maker ROS variant: round LiDAR, no arm or separate camera module or charging accessory; '
             'lights, controls, connector contacts and roller finishes simplified.')
        for part in ('Lighting', 'LED', 'Camera', 'LiDAR', 'Ports', 'Connector', 'Controls', 'Wheel', 'Charging', 'Buttons')],
    limits=[dict(
        en='Elephant Robotics’ static simulation with Mecanum wheels and a round LiDAR. The rails are about 244 mm high; '
           'the sensor raises the total to 258 mm. Camera and charging options vary. No arm or separate camera module is shown. '
           'Colours, lights, controls and ports are simplified. Simulation masses differ from the product.',
        zh='小象机器人静态仿真模型，配麦克纳姆轮和圆形激光雷达。导轨高约 244 毫米，含雷达总高约 258 毫米。'
           '相机与充电配置可选，图中不含机械臂或独立相机模块。配色、灯带、按键和接口已简化，仿真质量参数与实机不同。')],
))

CATALOG.append(dict(
    gri='hiwonder-jethexa', cat='education', variant='JetHexa Advanced – Jetson Nano (ROS 1), G4 LiDAR and depth camera',
    src='git:https://github.com/Hiwonder/JetHexa@a5f6dea5f4d06ef2b0fabeef4f53c41a273b83c0:'
        'jethexa_description/urdf/jethexa.urdf.xacro',
    author='Hiwonder', origin='maker', source_label='Hiwonder JetHexa – jetson_nano',
    license='MIT', license_file='LICENSE',
    # Solve the six foot frame positions of DEFAULT_POSE_M for the maker's
    # actual joint centres (the two middle hips differ by a few microns).
    opts=dict(motion=r'(?!)', yaw_deg=-62,
              cfg={f'{joint}_joint_{side}': q for side, angles in {
                  'RR': (.171201423, .370428712, -.414642063),
                  'RM': (0.0, .371446208, -.432914166),
                  'RF': (-.171201423, .370428712, -.414642063),
                  'LR': (-.171201423, .370428712, -.414642063),
                  'LM': (0.0, .371444427, -.432872126),
                  'LF': (.171201423, .370428712, -.414642063),
              }.items() for joint, q in zip(('coxa', 'femur', 'tibia'), angles)},
              parts={r'body_link': 'body', r'coxa|femur|tibia': 'leg', r'camera|lidar': 'sensor'}),
    ref_images=[
        dict(page='https://www.hiwonder.com/products/jethexa',
             url='https://www.hiwonder.com/cdn/shop/files/JetHexa_G4_dfb14f27-48cd-4e09-a216-df29582935a2.jpg?v=1704765851',
             note='JetHexa Advanced with EAI G4 LiDAR. The handheld controller, power supply and other separate kit items are not attached.'),
        dict(page='https://docs.hiwonder.com/projects/JetHexa/en/JetsonNanoRos1/docs/1_Basic_Lesson.html',
             url='https://docs.hiwonder.com/projects/JetHexa/en/JetsonNanoRos1/assets/image2.CH-mdKNV.webp',
             note='Jetson Nano ROS 1 manual: the Advanced Kit below has a depth camera and LiDAR; the Standard Kit above does not.'),
        dict(page='https://docs.hiwonder.com/projects/JetHexa/en/JetsonNanoRos1/docs/1_Basic_Lesson.html',
             url='https://docs.hiwonder.com/projects/JetHexa/en/JetsonNanoRos1/assets/image2.DN6GAVeX.webp',
             note='Physical Advanced Kit: head, antenna pair, servos and legs at rest. The manual contrasts two orientations.'),
    ],
    claims=[
        'The maker README identifies Jetson Nano and links the JetHexa product. The JetsonNanoRos1 manual shows the two kits. '
        'Only jethexa_description assets are rendered. The root MIT licence names Hiwonder; the package.xml licence field is a TODO '
        'placeholder. The separate third_party drivers are not used. The Advanced assembly references g4.stl and dabai.stl.',
        'In jethexa_controller/jethexa_controller/src/jethexa_controller/build_in_pose.py, DEFAULT_POSE_M gives foot positions '
        'in mm relative to the body: (±163.6, ±150.805, −95) and (0, ±193.535, −95). These are six specific targets, '
        'not the other example posture from the motion lessons. Check the original build_in_pose.py, the Xacro and measured '
        'joint frames in sources/. Segment offsets 45.05032, 77.03, 123 mm, three controlled joints per leg. '
        'Two unused pan/tilt frames have no geometry. The depth camera and laser are fixed to the body. '
        'The six targets define the pose independently of the gallery. The native, unrotated exterior in this stance '
        'measures 368.39 × 424.12 × 232.54 mm. The GLB is yawed for display; see the per-link final mesh checks '
        'and the unrotated extents in sources/geometry.json. Neither box is a manufacturer size specification.',
        'The GRI entry includes Jetson Nano with ROS Melodic. Its 430 × 400 × 226 mm and newer camera specifications '
        'come from the 2027 Orin series, not measurements of this configuration. No scaling to that box.'],
    photo_resolution=[dict(part=part, kind='c', note='Original Hiwonder simulation: simplified sensor covers and optics, '
                           'electronics, display, leg and joint details. No loose cables, decals or external kit accessories.')
                      for part in ('Camera', 'LiDAR', 'Lens', 'Servo', 'Wiring', 'Cables', 'Display', 'Labels', 'Ports',
                                   'Legs', 'Fasteners', 'Depth camera', 'Side connector', 'Electronics')],
    limits=[dict(
        en='Static exterior of the Jetson Nano ROS 1 Advanced kit with G4 LiDAR and a depth camera. '
           'The real robot has 18 leg joints (three per leg); the viewer holds them in the maker’s middle stance. '
           'The listed 430 × 400 × 226 mm and COIN-D6 or RPLIDAR C1 options refer to the 2027 kit. '
           'Leg spread and height vary with stance. Sensor covers, servos and fasteners are simplified. '
           'Individual camera lenses, the side connector bank, wiring, display content and loose accessories are omitted.',
        zh='这是 Jetson Nano ROS 1 高级版的静态外观，配 G4 激光雷达和深度相机。'
           '实机六条腿共 18 个关节（每腿 3 个），模型固定在厂家设定的中位站姿，不演示关节运动。'
           '参数表中的 430 × 400 × 226 毫米和 COIN-D6 或 RPLIDAR C1 选项对应 2027 款。'
           '展开范围和高度随站姿变化。传感器外壳、舵机和紧固件已简化，未显示独立镜头、侧面接口组、线缆、屏幕内容和独立配件。')],
))

CATALOG.append(dict(
    gri='hiwonder-armpi-ultra', cat='education', variant='ArmPi Ultra – arm with depth camera and gripper',
    src='git:https://github.com/Hiwonder/ArmPi-Ultra@25e62ae59d6b2aaa7626e698b885b1be344464fe:'
        'simulations/armpi_ultra_description/urdf/armpi_ultra.xacro',
    author='Hiwonder', origin='maker', source_label='Hiwonder ArmPi Ultra – ROS 2', license='MIT', license_file='LICENSE',
    opts=dict(motion=r'(?!)', yaw_deg=7, cfg=dict(joint2=.40, joint3=-1.20, joint4=-1.10, r_joint=.95),
              colour=[.57, .60, .66, 1], part_colours={r'^link[1-4]$': [.27, .61, .84, 1]},
              parts={r'base_link': 'base', r'camera': 'sensor', r'gripper|^[rl]_': 'gripper', r'^link': 'arm'}),
    ref_images=[
        dict(page='https://wiki.hiwonder.com/projects/ArmPi-Ultra/en/latest/docs/1.ArmPi_Ultra_User_Manual.html',
             url='https://wiki.hiwonder.com/projects/ArmPi-Ultra/en/latest/assets/1.BkOA2_cJ.webp',
             note='ArmPi Ultra with the wide depth camera at the wrist. A separate monocular camera is pictured later in the manual.'),
    ],
    claims=[
        'Hiwonder’s ROS 2 display.launch.py selects armpi_ultra.xacro, not the separate standalone CAD-export URDF. '
        'All fourteen visual links are retained. Five arm axes and one gripper drive; five other gripper joints follow r_joint. '
        'The root MIT licence names Hiwonder, the package licence field is a TODO placeholder. No external components.',
        'With the arm straight and r_joint at 0.95 radians the maker geometry measures 288.45 × 177.07 × 449.58 mm '
        'versus the published 288 × 177 × 450 mm. This same jaw opening is used in the bent pose. '
        'The pose and unscaled link-by-link checks on the final GLB are in sources/geometry.json. '
        'The native base STL and its orthographic projections in sources/ show that the open space beneath the '
        'board cover is present in the original geometry. The circuit boards and their ports are not included.'],
    photo_resolution=[dict(part=x, kind='c', note='Original camera and gripper housings, simplified lenses, linkage details, '
                           'black servos and fasteners; display colours by link, circuit boards, side ports and wiring absent.')
                      for x in ('Base', 'Arm', 'Gripper', 'Camera', 'Depth camera', 'Jaws', 'Wiring', 'Ports',
                                'Claw', 'Lens', 'Servos', 'Fasteners', 'Electronics', 'Cables', 'Circuit board')],
    limits=[dict(
        en='ArmPi Ultra with the wide depth camera. The five arm axes and one gripper drive are held still. '
           'The listed 450 mm height refers to an upright arm; this one is bent. Blue and grey distinguish the main parts. '
           'The base cover is shown without the circuit boards and ports beneath it. The camera face has no individual lenses. '
           'Servo housings, finger links and fasteners are simplified. Loose cables are omitted.',
        zh='这是配宽幅深度相机的 ArmPi Ultra。机械臂五轴和夹爪的一个驱动均静态展示。标称高度 450 毫米对应直立姿态，'
           '此处机械臂弯曲。蓝灰两色用于区分主要部件。底座保留外罩，未显示罩内电路板和接口，也未单独显示镜头和线缆。'
           '舵机外壳、夹爪连杆和紧固件已简化。')],
))

CATALOG.append(dict(
    gri='hiwonder-clawpi', cat='education', variant='ClawPi – Mecanum chassis with LiDAR and front claw',
    src='git:https://github.com/Hiwonder/ClawPi@fcc6053c1955e01686718bfc4b7daeafa50f6756:'
        'src/simulations/clawpi_description/urdf/clawpi.xacro',
    author='Hiwonder', origin='maker', source_label='Hiwonder ClawPi – ROS 2', license='MIT', license_file='LICENSE',
    opts=dict(motion=r'(?!)', yaw_deg=7, colour=[.61, .64, .68, 1],
              parts={r'base_link': 'base', r'lidar': 'sensor', r'claw': 'gripper'}),
    ref_images=[
        dict(page='https://wiki.hiwonder.com/projects/ClawPi/en/latest/docs/1.%20ClawPi%20User%20Manual.html',
             url='https://wiki.hiwonder.com/projects/ClawPi/en/latest/assets/image03.ChA7AGmU.webp',
             note='Fully equipped ClawPi with front claw and upper laser scanner, third kit pictured in the user manual.'),
    ],
    claims=[
        'The official ClawPi ROS 2 package includes mecanum.xacro from clawpi.xacro. The Git LFS pointers for '
        'base_link, lidar_link and claw_link match the downloaded STL sizes and SHA-256 values. See sources/lfs.json '
        'and the original pointer files. Only this package is used. Its licence field is a TODO template; the root '
        'MIT licence credits Hiwonder. The manual and product photo show the configuration with both accessories.',
        'The single base_link.STL omits the exposed board stack, side ports and screen graphics. See '
        'sources/native-base.stl and its unmodified silhouette projections in sources/native-base.png. '
        'No other file in this package supplies those missing electronics. They are explicitly identified as absent.',
        'Three fixed visual links. In the native frame the full assembly is 313.85 × 169.94 × 170.31 mm vs '
        '313.5 × 170 × 170 mm. The viewer turns the whole car. Measured span and final GLB vertex checks in sources/geometry.json.'],
    photo_resolution=[dict(part=x, kind='c', note='The original static ROS model combines wheels and equipment into '
                           'the chassis. Plain grey finish, simplified optics and rollers. The exposed board stack, '
                           'side ports, screen graphics and loose wiring are absent from the native base mesh.')
                      for x in ('Camera', 'Wheels', 'Electronics', 'Chassis', 'Screen', 'Display', 'Claw', 'LiDAR',
                                'Sensor', 'Cables', 'Circuit board', 'Fasteners', 'Wiring', 'Rollers', 'Ports',
                                'Board stack', 'Exposed board stack', 'Side ports', 'Connectors')],
    limits=[dict(
        en='ClawPi with the front claw and LiDAR fitted. The grey model separates the claw and scanner from the chassis. '
           'The wheels and camera stay with the body. The real camera can pan and tilt; this view is static. '
           'The maker model omits the exposed circuit board stack and side ports visible below the scanner, '
           'the screen graphics and the wiring. Rollers, optics and fasteners are simplified.',
        zh='这是安装前夹爪和激光雷达的 ClawPi。灰色模型将夹爪、雷达与底盘分开，车轮和相机随车身显示。'
           '实机相机可水平和俯仰转动，此处仅静态展示。厂商模型未包含雷达下方外露的多层电路板和侧面接口，也未显示屏幕内容和线缆。'
           '滚子、光学件和紧固件已简化。')],
))

CATALOG.append(dict(
    gri='hiwonder-jetarm', cat='education', variant='JetArm – Jetson Nano ROS 1, GEMINI camera and rear display',
    src='git:https://github.com/Hiwonder/JetArm-ROS@6919badf82bca464c8fa5ae0994dadcf4a999993:'
        'src/jetarm_6dof_simulate/jetarm_6dof_description/urdf/jetarm_6dof_robot.urdf.xacro',
    author='Hiwonder', origin='maker', source_label='Hiwonder JetArm – Jetson Nano ROS 1',
    license='MIT', license_file='LICENSE',
    opts=dict(motion=r'(?!)', cfg=dict(joint2=.43, joint3=-1.26, joint4=-1.09, r_joint=.74), yaw_deg=7,
              xacro_args={'camera_type': 'GEMINI'}, neutral_floor=.28,
              parts={r'base_link': 'base', r'^link[1-5]': 'arm', r'^gripper|^[rl]_': 'gripper'}),
    ref_images=[
        dict(page='https://www.hiwonder.com/products/jetarm',
             url='https://cdn.shopify.com/s/files/1/0084/2799/5187/files/JetArm_0695412e-1290-443a-bf82-7737a7257552.png?v=1782201912',
             note='JetArm product page lead image: green links with four suction feet, camera and rear display.'),
        dict(page='https://wiki.hiwonder.com/projects/JetArm/en/jetarm-orin-nano/docs/1.Getting_Ready.html',
             url='https://wiki.hiwonder.com/projects/JetArm/en/jetarm-orin-nano/assets/image33.nhpUsjAC.webp',
             note='Hiwonder JetArm setup with the optional seven-inch display and four suction feet.'),
        dict(page='https://wiki.hiwonder.com/projects/JetArm/en/jetarm-orin-nano/docs/7.ROS1_Robot_Arm_URDF_Modeling_Simulation.html',
             url='https://wiki.hiwonder.com/projects/JetArm/en/jetarm-orin-nano/assets/image34.DQa_Yl3c.webp',
             note='JetArm ROS 1 simulation demonstrating joint settings; the display is not fitted in this example.'),
    ],
    claims=[
        'The maker’s Jetson_nano_ros1 branch and description.launch select jetarm_6dof_robot.urdf.xacro. '
        'GEMINI is an explicit Xacro camera type, not the alternative USB_CAM. The mesh does not prove a Plus revision. '
        'The root MIT licence names Hiwonder; the package licence field is a TODO placeholder.',
        'Both the pinned README Product Page link and the listing point to /products/jetarm, not /products/jetarm-pro. '
        'The product page explicitly lists Jetson Nano and ROS 1, six 35KG bus servos and optional seven-inch display. '
        'The 33 STL files in the Nano, Orin and Orin NX ROS 1 packages have identical Git blobs. The product Q&A '
        'gives an approximate lift of 200 g; the README says up to 450 g. Neither defines a test pose, '
        'and the product parameter table has no payload class. Do not use this exterior view as a load rating. '
        'See sources/jetarm-maker-page.json for the dated maker text and sources/jetarm-branches.json for the file mapping.',
        'All 13 visual links retained, six drives including the claw, five gripper followers. The arm segment offsets '
        'are 129.418, 129.418 and 59.453 mm. The four suction cups set the unscaled fore-aft span at 322.52 mm, '
        '16.48 mm shorter than the listed 339 mm. Cause unknown. Width and upright height are 165.46 and 532.73 mm '
        'versus 165 and 532. Neither the base nor any other component was rescaled. Doorway and installation clearance '
        'cannot be inferred. See sources/geometry.json for poses and vertex matching against the final GLB.'],
    photo_resolution=[dict(part=x, kind='c', note='Rear screen is part of the base; camera is part of link4. '
                           'Source mesh omits exposed circuit boards, screen graphics, side ports, loose wires and optical details.')
                      for x in ('Base', 'Display', 'Screen', 'Servo', 'Arm', 'Gripper', 'Depth camera', 'Camera',
                                'Lens', 'Screws', 'Cables', 'Wiring', 'Ports', 'Circuit board', 'Electronics', 'Fasteners')],
    limits=[dict(
        en='JetArm in the Jetson Nano ROS 1 configuration, with the rear display. The five arm axes and claw drive are still. '
           'In the maker model the feet span 322.5 mm front to back, shorter than the listed 339 mm. Upright height is '
           '532.7 mm; the arm is bent here. The camera housing is part of the forearm. Its GEMINI label does not confirm '
           'the Plus revision. Board details, side ports, screen graphics, wiring, camera vents and individual lenses are omitted. '
           'Hiwonder’s product Q&A says about 200 g of lift; its repository says up to 450 g. The conditions are unspecified. '
           'This static view cannot confirm payload or installation clearances.',
        zh='这是配后置屏幕的 JetArm（Jetson Nano ROS 1 版本），机械臂五轴和夹爪驱动均静态展示。'
           '厂商模型中吸盘前后跨度为 322.5 毫米，小于标称的 339 毫米。直立高度为 532.7 毫米，此处机械臂弯曲。'
           '相机外壳与前臂一体显示。模型标注 GEMINI，无法确认是否为 Plus 版。未显示电路板细节、侧面接口、'
           '屏幕内容、线缆、相机散热孔和独立镜头。厂商产品问答称约可举起 200 克，代码仓库称最高 450 克，'
           '均未说明测试条件。此静态视图无法确认负载或安装间隙。')],
))

CATALOG.append(dict(
    gri='hiwonder-rospider', cat='education', variant='ROSpider with arm, parallel gripper and depth camera',
    src='git:https://github.com/Hiwonder/ROSpider@0df62456a4b9d780077ccf8d1a7fb6b177e92e7b:'
        'src/simulations/rospider_description/urdf/rospider.xacro',
    author='Hiwonder', origin='maker', source_label='Hiwonder ROSpider – Jetson Nano ROS 2',
    license='MIT', license_file='LICENSE',
    opts=dict(motion=r'(?!)', cfg=dict(joint2=.43, joint3=-1.26, joint4=-1.09, r_joint=.27), yaw_deg=5,
              repeated_components=dict(csv='rospider_description.csv',
                                       sha256='76484b1119460373a39949112641426ff8e4db9f7af96f2f1807632c36c6d21f',
                                       pairs=[('tibla_'+s, 'end_'+s) for s in ('LF', 'LM', 'LR', 'RF', 'RM', 'RR')]),
              component_colour=dict(body='base_link', faces=374,
                                    bounds_m=[[.117227, -.018825, .123635], [.119227, .018831, .144808]],
                                    rgba=[.14, .16, .17, 1],
                                    why='Dark insert behind the front OLED window, as in the maker photo. No graphics added.'),
              colour=[.64, .67, .72, 1], part_colours={r'^gripper|^[rl]_': [.35, .38, .42, 1]},
              parts={r'^(coxa|femur|tibla)_': 'leg', r'base_link|^imu|^lidar': 'body',
                     r'^link[1-5]': 'arm', r'camera|depth_cam': 'sensor', r'^gripper|^[rl]_': 'gripper'}),
    ref_images=[
        dict(page='https://wiki.hiwonder.com/projects/ROSpider/en/jetson-orin-nano-version/docs/1_ROSpider_User_Manual.html',
             url='https://wiki.hiwonder.com/projects/ROSpider/en/jetson-orin-nano-version/assets/image198.DRhHBNZp.webp',
             note='ROSpider installation guide, arm, gripper and depth camera fitted. The guide covers several controller choices.'),
        dict(page='https://wiki.hiwonder.com/projects/ROSpider/en/jetson-orin-nano-version/docs/1_ROSpider_User_Manual.html',
             url='https://wiki.hiwonder.com/projects/ROSpider/en/jetson-orin-nano-version/assets/image196.Rd524oox.webp',
             note='Depth camera fixed to the forearm bracket.'),
    ],
    claims=[
        'Hiwonder Jetson_Nano_ROS2 branch, display.launch.py selects rospider.xacro. MIT in the root, '
        'TODO placeholder in the package file. The 18 body joints are three per leg; the arm adds five and '
        'one gripper drive with five followers. All are static. No overall dimension or sensor part number inferred.',
        'The SW Components column of the pinned export identifies the same single native tibla component on each '
        'tibla and fixed end frame. Every corresponding triangle corner agrees within 0.003 mm in world coordinates. '
        'Render each original tibla once, retain the fixed frames. See sources/rospider_description.csv and '
        'sources/geometry.json for the six pairs, ground contacts and vertex checks on all 35 visual links.',
        'The front display is not a separate link. The original base_link.STL has a 374-triangle insert, '
        '37.66 × 21.17 × 2 mm, behind the window in the 1196-triangle front plate. The mounting holes align. '
        'Only its finish is darkened. See sources/front-panel.png for the two original shells. The physical OLED '
        'is documented in Hiwonder ROSpider, Motion Control Course §2.10. No screen text or imagery added.',
        'The upper rear housing is integrated in base_link.STL. The maker name lidar_link on a front block '
        'does not establish a sensor model or placement. The viewer groups it with the body. See original '
        'base_link.STL, lidar_link.STL and imu_link.STL under sources; the exposed processor boards are absent.'],
    photo_resolution=[dict(part='Front display', kind='c',
                           note='The original OLED insert is present behind the bezel, but has no display content. '
                                'The unlit screen is disclosed; no text or graphics are added.')] + [
                      dict(part=x, kind='c', note='Factory mesh omits the exposed computer stack, side ports and wiring. '
                           'The upper housing belongs to the body, not a standalone sensor. Simplified surface and camera details.')
                      for x in ('Legs', 'Feet', 'Arm', 'Gripper', 'Camera', 'Depth camera', 'Optics', 'Body',
                                'LiDAR', 'Scanner', 'Servos', 'Screws', 'Board stack', 'Exposed circuit boards',
                                'Electronics', 'Ports', 'Connectors', 'Wiring', 'Cables', 'Fasteners')],
    limits=[dict(
        en='ROSpider with the arm and depth camera. The 18 leg joints, five arm axes and one gripper drive are shown still. '
           'Each lower leg appears once even though the source repeats it at the foot frame. The rear scanner housing is '
           'part of the body. The front display is shown blank. The exposed computer boards, side ports and wiring are missing. The camera, servos and fasteners '
           'are simplified. Grey shades distinguish parts; the exact sensor versions cannot be identified from this view.',
        zh='这是带机械臂和深度相机的 ROSpider。六条腿共 18 个关节，另有机械臂五轴和夹爪一个驱动，均静态展示。'
           '源文件在足端坐标系中重复引用小腿，此处每条小腿只显示一次。后部雷达外壳与机身一体显示。'
           '前部显示屏为空白。未显示外露的主控板、侧面接口和线缆。相机、舵机和紧固件已简化。灰度用于区分部件，无法据此判定传感器具体版本。')],
))

# Entries of the class "built from the maker's public CAD file" live outside this public repository
# (untracked file, see docs/maker-cad.md); without it the catalog is unchanged.
try:
    from catalog_private import PRIVATE
    CATALOG.extend(PRIVATE)
except ImportError:
    pass
