# WAR_ISLAND · ART_HUMAN_01B → ART_GROUND_01A · 2026-12-23

先读 AGENTS.md。制作人已选 H-B（1.80 m，含发 6.15 头身）。优先单一底模、共用骨架与日常行为，不深挖五官。当前动画候选 **H01B_05**，技术回读已做，未获正式视觉批准，未接入游戏。H01B_03 是静态剪裁依赖和职业参考，不是动画源。H01B_04 首帧时间有偏移，不再使用。旧版 F00A/F00B 树石图片、候选、预览与回读记录已直接清理（含归档内对应 32 项）；保留 `生产源/F00A`（River/Scale/Details/Mini）、`生产源/F00B`（River 与两张 Spray 贴图）、`批次记录/F00B/geometry.json`、`候选交付/F00A/Bridge.*` 作为桥、尺度台与重建依赖。`批次记录/旧输出_1223.zip` 余 65 项旧人物输出。根目录 Git `main` 已提交第一版基线。

## 实际入口
- Git：根目录仓库 `main`，第一版基线；`.gitignore` 排除 `__pycache__`、`*.pyc`、`.workbuddy/`，`.gitattributes` 将 blend/glb/png/gif/zip/miora 标为二进制。
- `生产源/H01B_05/HUMAN_BASE_01.blend` 为可拆改源，IslandRig 选动作编辑器，30 fps，片段 1 到 N+1，循环播 1 到 N。Wardrobe 集合默认关闭，打开视口、渲染后只选所需配件，两帽互斥。手修另存。`Readback.blend` 为两 GLB 合并回读检查，不是生产母版；检查场景内需按需隐藏装备。`F00C_Five.blend` 为回读五人 NLA 错峰观察场景。
- `候选交付/H01B_05/HUMAN_BASE_01.glb`：一人、一套 22 骨、10 动作、11674 三角面、7 材质、顶点色、无外贴图，透明 PNG 1024²。`Wardrobe.glb`：不含人体或动画，5 个独立蒙皮网格，共 4040 三角面、4 材质，各有 512² 透明图。导入后按名称选网格和对应 Skin，指向主角色同名骨架，不重复播放两副骨架，不直接显示整包。
- `预览场景/H01B_05/` 首看 00_Life.gif、02_Keys.png、06_Wardrobe.png、07_Five.png。另有 01_Rig、03/04/05 分动作 GIF、09 生活动作 GIF、07_Bridge、07_Crowd25 和 08_Readback。全部为 Blender 中回读 GLB 后取帧，不是 Godot 或游戏截图。`批次记录/H01B_05/` 有 rig、verification、alpha、crowd JSON 和取帧。

## 装配与动作约定
- 1 单位 1 m，脚底间地面为原点，绑定中性 A 姿，Blender 正面 -Y、上 Z → glTF 正面 +Z、上 Y。Root 不位移不旋转。Root > Pelvis > Spine > Chest > Neck > Head；Chest 分 Shoulder > UpperArm > Forearm > Hand；Pelvis 分 Thigh > Shin > Foot > Toe。角色自身左 .L、右 .R。无额外控制骨，脚部解析解算烘焙成旋转。骨架静止点、父级见 rig.json（Blender 空间）。
- 装备：Hand.R 木槌 Mallet、Hand.L 左持，握心基准用手骨尾端，木槌已做握心偏置；Head 互换 ClothCap/FieldHat，Chest 背 Pack，Pelvis 腰件。Apron 围裙跨腿、骨盆、脊柱和胸混权。新增外观优先复用 02 发色、03 上衣、06 阵营乘色（island_review.py 的 dye），需要新轮廓仅加 Wardrobe 部件；沿中性姿势制作，按 bind 同名组转权，不改骨架和人体，不复制动作。静态角色配件不能直接视作已绑定。手部为简化半握，不含指骨；Work 右手挥槌、左臂配合，并非双手抓同一工具。
- Idle 4 s，Walk 1 s（1.10 m/s，单步 0.55 m），Run 2/3 s（2.76 m/s，单步 0.92 m），LookAround 4 s，LookUpDown 3 s，Talk 3 s，Hold 2 s，Work 1.5 s。均从 0 s 开始；游戏负责位移和循环设置。TurnL / TurnR 各 1 s 单次，脚步和躯干朝向差由动作承担，外层绕上轴旋转 ±90° × u²(3−2u)，u 为归一化时间，左正右负。GIF 有外层旋转，结束回放会重置方向。
- 实查两份 GLB 骨架静止矩阵一致；逐帧回读各动作，根静止，首尾顶点差和走跑支撑脚抵消参考位移后漂移均 <0.01 mm，刚性配件每 3 帧检查。未做全表面碰撞保证，注意挥槌高位与脸部投影、围裙和背带局部贴合。F00C 5/25 人 Blender 依赖图步进中位约 11.4/31.3 ms（非绘制帧率，负载会影响结果）。本机未找到独立 Godot；引擎播放、切换混合、换装及性能待验。

## 再生及下一棒
脚本主入口 `生产工具/island_motion.py`，从 `生产源/H01B_03/` 主体、Smith、Field 的中性网格取材，依赖 human.py、resident.py、生产工具/lib 和微软雅黑；无随机。根目录 Git Bash，Blender 5.2.2 LTS，必须用新批号：
```bash
B='D:/360安全浏览器下载/blender.exe'
V=H01B_06
"$B" -b --factory-startup --python-exit-code 1 -P 生产工具/island_motion.py -- "$V" rig || exit 1
for j in audit stills film crowd; do "$B" -b --factory-startup --python-exit-code 1 -P 生产工具/island_review.py -- "$V" "$j" || exit 1; done
python 生产工具/motion_sheet.py "$V"
```
下一棒 **ART_GROUND_01A**：从 `生产源/F00C/River.blend` 和 H01B_05 五人取尺，保留 07 地面、115 树、111 处岩石、F00B 构建依赖与 F00A 桥和尺度台。4 m 格、草地 0、桥面 +0.186、水 -0.20；正交俯角 48° 偏航 24°，对照 34°/62°。继续明亮西幻方向，先看草地、小径、树根、岸线及靴底接触，不改变游戏逻辑。
