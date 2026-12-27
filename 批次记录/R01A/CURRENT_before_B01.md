# WAR_ISLAND · ART_ROCK_01A → ART_TREE_01A · 2026-12-24

先读 AGENTS.md。**R01A** 岩石、**G01A** 地表均为候选，建议石材 B + 地表 B + 中等草量，未获视觉批准，未接入游戏。下一棒 **ART_TREE_01A** 从 `生产源/R01A/Crossing.blend` 另存：默认 22 帧，48°/24°、视宽 18.4 m；草地 0、桥面 +0.186、水 -0.20。保留七人 H01B_05、Field、桥、R01 组合及新岩脚草。旧 04、07、旧草丛保持关闭。按需替换 03 | Canopy 旧 F00C 树；移树后以 `批次记录/R01A/field.json` 的 anchors 保留 tree=false 石位、重算 tree=true 树位并调用 rock.repaint 重绘两张 Bank 图，避免旧根裸土印。检查树冠暗部、根与石缝、树影和行人遮挡。树旁 Crown 顶部与枝叶投影较接近，C 斜缝近看略直，勿连续同向复制苔斑。

## R01A 岩石入口
- `生产工具/rock_form.py` 为支撑平面、裂片、磨角和材质源，种子 47129 + 单体序号。`生产工具/rock.py` 为构建和布局入口，依赖 human、resident、ground、ground_field、G01A/Meadow.blend 及 G01A/anchors.json。ground.py 的 townsfolk 第 142 行两句缺换行，本批仅在载入时内存兼容，旧源未改。`生产源/R01A/Outcrop.blend` 为可编辑多边形，Cells.blend 并排摆放，仅展示位移；手修另存。单体重导应将位置归零，格块按 cells.json 还原局部坐标。默认 B | Weathered，切 A 在材质槽替换为对应 A | Planes。石材为内嵌 Base（sRGB）、ORM（线性 G 粗糙度、B=0），无外部 Shader；原图同目录。石色基准 sRGB 155/151/143，人工石材宜从无苔 A 取色。
- `候选交付/R01A/`：ROCK_A/B/C 地上高 0.83/2.38/1.36 m，埋入约 0.19/0.31/0.23 m，188/300/200 三角面，各 1 材质 2×1024²；Chip/Flake 0.38/0.23 m、72/44 面、各 1 材质 2×256²。地面锚点，Blender (x,y,z) → Godot (x,z,-y)。Shoal/Crown/Strike 为不含地面的组合参考，各 7 节点，664/920/820 面、4/5/4 材质；4 m 局部 ±2 m 内，非碰撞、采矿或通行约束。每份 GLB 配 1024/128/64 透明 PNG，含埋入部分。
- `批次记录/R01A/cells.json` 保留相对布置 [种类,x,y,埋入偏移,偏航度,等比缩放]；field.json 为实景坐标、地色和接地，林缘 Crown 与 Strike 中心相距 4 m，另有 Shoal 和 15 个岸石。新增 212 簇草中 85 簇保留显示，含旧草各层共隐藏 260 簇石内草根。audit/alpha/source 记录 8 份 Blender GLB 回读、无退化或异常法线、焊接检查闭合、贴图和透明边界；实景 36 处高低点跨地表，七人第 22 帧脚底已核，非全身碰撞保证。PATH 与工作区未见 Godot，引擎表现和性能未验。
- `预览场景/R01A/` 先看 05_Crossing、02_Scale、04_Cells、07_AB、06_Shore；另有 01_Forms、03_Close、05_Neighbours、05_Pitch、08_Readback、09_Icons。均 Blender，非游戏截图。根目录 Git Bash，必须用未占用批号，勿覆盖手修：
```bash
B='D:/360安全浏览器下载/blender.exe'; V=R01A_02
for j in stone groups check field plates bench; do "$B" -b --factory-startup --python-exit-code 1 -P 生产工具/rock.py -- "$V" "$j" || exit 1; done
python 生产工具/rock_sheet.py "$V"
```

## 地表入口与实测
- 权威参数 `生产工具/ground_field.py`：世界米制色阶、路宽 radius、路径 path、湿岸 distance、根区和低频噪声；`生产工具/ground.py`：网格、导出、散布、回读、相机。`生产源/G01A/Nursery.blend` 为原始网格和材质（地表与截面隐藏，开眼与渲染开关后单独用）；Meadow 为打包回读组合，H01B_05 七人，0–59 帧 30 fps，行走外移 1.10 m/s，循环回起点。手修另存。A 是同几何同粗糙度换三角平涂贴图 Facets_Base，非减面版；B 为默认内嵌 PBR。换 A 可把 Field 材质槽 0 指向槽 1 的材质。
- `候选交付/G01A/`：Field.glb 32×32 m，131072 三角面、1 材质、2×2048²，原点桥心地面，Godot X -20..12、Z -16..16。水仅静态色面，旧水纹、桥、树石、人物、植被不在这个 GLB 内。Grass/Dry/Wet 为独立 4 m 样面，各 2 面、1 材质、2×512²，非全场重复砖；Slice 为 4×4×0.44 m 展示截面，顶面 0、底 -0.44，36 面，非玩法规格。各配 1024² 透明 PNG；Mini 为 Slice 加十簇，另出 128/64 图标。
- Fan/Clover/Rush/Oat/Star 分别 50/63/65/171/97 三角面，双面单材质、无贴图、顶点色，根底下插 9 mm。种子 17261，G01 I、II、III 集合累加（同时开视口和渲染）222/678/1530 簇，15027/47364/105717 面。`批次记录/G01A/instances.json` 行为 [层0起,名称,x,y,z,偏航弧度,sx,sy,sz]，Blender → Godot 位置 (x,z,-y)、偏航绕 Y 同号、缩放 (sx,sz,sy)，建议按品种 MultiMesh。不是实测绘制成本。
- Godot 可直接用 GLB 内嵌贴图；可选独立 `候选交付/G01A/Field.gdshader`（手工维护，重生新批次需另拷）。field_base 绑 Field_Base.png（sRGB）；field_orm 绑 Field_ORM.png（线性，G 粗糙度、B=0、R=1），开 mipmap。固定世界 use_world_xz=true，northwest=(-20,-16)，extent=(32,32)，跨格共用；超范围夹边，不宜平铺。移动/缩小模型改 false 用原 UV。tint 白、roughness_shift 0，detail_amount 默认 0，可接中灰为中性的灰度细节，detail_m 控制米制周期。场景静态烘焙，不会动态适应换邻格、树石或道路。本机路径及工作区未找到 Godot，着色器未编译、引擎表现和性能待验。
- `预览场景/G01A/` 查看 01_Meadow、05_Bay、05_Walk.gif、06_Density、07_AB；另有 01_Pitch、02_Cells、03_Edges、04_Boots、08_Readback。Blender 回读组合，不是游戏截图。`批次记录/G01A/` 的 audit/contact/qa：十份 GLB 回读、零退化与异常法线；Field 66049 个平面点，UV 偏差 0，64 个格面图案均不同。七人 60 帧最低点相对标高误差 <0.001 mm，不等于全身碰撞测试。1760×990 默认投影东西/南北 4 m 约 368/303 px，1.8 m 竖杆约 115 px。
- 重生：根目录 Git Bash，须用空批号，保留本批次及手工 shader。依赖本机 Blender 内置 NumPy、项目 lib 的 Pillow、微软雅黑、F00C/River.blend、H01B_05 两份 GLB 与 rig.json、下述人物脚本。
```bash
B='D:/360安全浏览器下载/blender.exe'; V=G01A_02
for j in bake make icons stage render life; do "$B" -b --factory-startup --python-exit-code 1 -P 生产工具/ground.py -- "$V" "$j" || exit 1; done
python 生产工具/ground_sheet.py "$V"
```

## 仍有效的人物与基础场景依赖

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
F00C/River.blend 原始参考保留 07 地面、115 树、111 处岩石，仍依赖 F00B 构建源与 F00A 桥和尺度台。
