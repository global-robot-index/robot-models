TITLE: gemini_335_336.urdf.xacro: left-IR visual origin xyz="-25 0 0" (and 336 depth offset) / 左 IR 视觉原点 -25 疑似错误
REPO: orbbec/OrbbecSDK_ROS2

--- BODY (English) ---
Hello Orbbec team,

I'm Julien Gadea from Global Robot Index (https://globalrobotindex.com), an independent robot directory. Where the licence allows it, we convert a maker's own model into a free, browser-viewable 3D model, shown with attribution to Orbbec and the original licence text, and published openly at https://github.com/global-robot-index/robot-models. This is not a request for endorsement.

We would like to show the Gemini 335 and 336 from `orbbec_description/urdf/gemini_335_336.urdf.xacro` at commit ffba347cadc96d0457a91af59fc06cdf86052728 (Apache-2.0).

Lines 75-87 place the left-IR visual at `xyz="-25 0 0"` (25 metres), while its collision origin is zero. The left-IR, right-IR and depth meshes are byte-identical, and the left-IR joint is identity relative to the depth frame, so the visual looks like it should sit at the origin. The error is also present in the other branches and the ROS1 package we checked. For the Gemini 336 we also see a 30 mm vs 30.7 mm depth offset difference.

Our one question: is `-25 0 0` an error, and what origin should the left-IR visual have? We will not rescale or move anything without your confirmation. A fix in the repository would let us publish both models with attribution to Orbbec.

Thank you,
Julien Gadea
Global Robot Index
https://globalrobotindex.com
--- 中文 ---
你好，奥比中光团队：

我是 Global Robot Index（https://globalrobotindex.com，独立机器人目录）的 Julien Gadea。在许可允许的前提下，我们会把厂商自己的模型转换为可在浏览器中查看的免费 3D 模型，并注明 奥比中光（Orbbec） 的署名和原始许可证，公开发布于 https://github.com/global-robot-index/robot-models。我们并非请求任何背书。

我们希望展示 Gemini 335 与 336，来源为提交 ffba347cadc96d0457a91af59fc06cdf86052728（Apache-2.0）中的 `orbbec_description/urdf/gemini_335_336.urdf.xacro`。

第 75-87 行把左 IR 的 visual 放在 `xyz="-25 0 0"`（25 米），而其 collision 原点为零。左 IR、右 IR 与深度网格字节相同，且左 IR 关节相对深度坐标系为单位变换，因此该 visual 似乎应位于原点。我们检查过的其他分支和 ROS1 包中也有同样问题。Gemini 336 的深度偏移还出现 30 mm 与 30.7 mm 的不一致。

我们只有一个问题：`-25 0 0` 是否为错误，左 IR visual 的正确原点应是多少？未经你们确认，我们不会自行缩放或移动。仓库修复后，我们即可在署名 Orbbec 的前提下发布这两个型号。

谢谢！
Julien Gadea
Global Robot Index
https://globalrobotindex.com