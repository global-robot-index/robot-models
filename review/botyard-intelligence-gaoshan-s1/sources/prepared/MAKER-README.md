# S1 (gs_s1) 灵巧手独立 URDF

来源：
- `/home/botyard/ros2_ws/src/ros2_botyard/dexhand_description/urdf/dexhand.urdf.xacro`
- `/home/botyard/ros2_ws/src/ros2_botyard/dexhand_description/urdf/gs_s1/`
- 网格：`dexhand_description/meshes/gs_s1/`

文件说明：
- `s1_hand_left.urdf` / `s1_hand_right.urdf`：仅手部（palm + 手指），根 link 为 `world`
- `s1_dexhand_left.urdf` / `s1_dexhand_right.urdf`：前臂 + 手部完整模型（dexhand），根 link 为 `world`

生成方式：使用 xacro 展开，`use_ros2_control:=false`、`use_gazebo:=false`，不含 ros2_control/gazebo 插件。
网格路径已写成 `/home/botyard/下载/s1_dexhand_urdf/meshes/gs_s1/...` 的 `file://` 绝对路径（RViz 不使用相对路径）；如果移动整个目录，需要同步替换 URDF 里的路径前缀。

预览（会启动 RViz + RobotStatePublisher + JointStatePublisher GUI，可拖动滑块活动关节）：
```bash
cd /home/botyard/下载/s1_dexhand_urdf
./preview.sh                      # 默认左手完整模型
./preview.sh s1_dexhand_right.urdf
./preview.sh s1_hand_left.urdf
./preview.sh s1_hand_right.urdf
```
