# 原岛崛起 · ART_REFORGE_05 · 2026-12-30

当前候选 Reforge05/ 与 PropLibrary/ 同级保留。预检 PREFLIGHT_REFORGE_05_AUDIT.md；冻结 04 的其余15建筑（哨塔原件保留）、04R 十名联盟单位97动作、Planning_Camp 地形和 Clearing；H01B_05 永久归档。基格1m，营地7m/节距8.3m北5南4，4m仅旧测。先看 Reforge05/QA/AUDIT_01…05；均 Blender，非实机。GLB_RELOAD_ASSERTION_TABLE.md 和 reload05.json 为逐件技术检查，不代表批准。

根目录 .forge/Scripts/python -Xutf8 -B 依次运行 Reforge05/ 内 a05.py build、icons05.py、b05.py、b05qa.py、c05tower.py、c05render.py、d05.py --audit、camp05.py、verify05.py；重跑前独立备份手修，d05 已有文件需 --replace，单独重图 --proof-only。依赖 Reforge04/C/Props、Reforge04/studio.py、04R、delivery 的 units_reforge_04、小型母本、G01A 和只读 ../测试一。99 母版每种3件，目录 PropLibrary/prop_library_catalog.json。两场仅 Terrain + Layout + MasterPreview，相对链接不可单独挪动。Layout rot 弧度，tint_shift 线性 RGB，预览记录色偏未接实例着色。运行以 master_id 缓存网格与材质；南侧最高点峡谷0.537、商路0.304 m，商路展开仍约69.7万三角，下一步核实 Godot MultiMesh、草花LOD、透明和动作切换。

建筑 +Z，塔/微型 -Z。Reforge05/B/Tower_Modular_Master.blend 换冠标高4.34 m，炮塔与法塔只预留。单位四动作 idle/attack/hurt/death，塔 Muzzle，海拔与尺寸看 B/readback.json 及 QA/reload05.json。营地使用冻结原哨塔与新箭塔，不替换冻结源。

## WORLD_ART_FOUNDATION 历史试验

本次自然试验按 4 m 格、1.8 m 成人、48°/24°，不继承营地规制。工作日旧库 D:/测试一 只读。T01A 偏冠橡树为 F00C 网格变体，未批准。根目录 `.forge/Scripts/python -Xutf8 -B 生产工具/lee_oak.py T01A_02` 用空批号，依赖 R01A/Crossing.blend，固定变形无随机。原文件较本机 bpy 5.1.2 新，勿回存。生产源/T01A/LeeOak.blend 单树库场景、Ford.blend 回读组合、Roots.png 静态底色及 check.json，手修另存。候选交付/T01A/LeeOak.glb 与 1024 PNG。8540 三角面、2材质、256²叶图、顶点色，根底0，6.034 m高。预览场景/T01A/Grove_Frame、48、34、62、Edge（露边诊断），均 Blender。下一棒改善根尖、暗部与草土衔接，验证 Godot 叶片透明与树林性能。

## ART_REFORGE_04 历史专题（以下营地尺度仅属该专题）

最新单位候选 Reforge04R/单位/联盟，Reforge04R/B/Face_Rollback.png 对照。7人恢复原眉眼鼻口去红晕，保留装备，另3个GLB与上版一致，97动作校验不变。根目录 .forge/Scripts/python -Xutf8 -B 依次运行 Reforge04R/B/ 下 portraits.py、studio.py、sheets.py、check.py。建筑未改：制作人排除 ART05_vs_Reforge04.png 与 Legacy_03_04.png 所示兵营，城镇大厅亦未确认。其余建筑保留，勿继续猜版本。旧库 ../测试一 只读，预检 PREFLIGHT_REFORGE_04_AUDIT.md。1 m 基格；营地 7 m 格、8.3 m 节距北5南4，旧4 m仅历史。战场东西60×18 m净空，南峰≤0.441 m。先看 QA/AUDIT_SCENE_PLANNING_CAMP_45DEG.png、QA/AUDIT_SCENES_BATTLE_3VARIANTS_45DEG.png、B/ALLIANCE_UNIT_ICONS_COMPARISON_SHEET.png、QA/AUDIT_BUILDING_ICONS_SHEET.png。均 Blender 非实机。

根目录 .forge/Scripts/python -Xutf8 -B 运行 Reforge04 下入口，先另存手修。主建筑 forge.py（酒馆内部需单传名），Extra/wards.py；源 A、Extra，输出 建筑/联盟；studio.py 传建筑名重出图标。B/portraits.py、meshio04.py、studio.py、sheets.py、check.py，B/blend 编辑快照，单位/联盟。C/forge.py、soil.py、kit.py、roots.py；四场同名源与整包，modules 及 Props，Layout.json。proofs.py line camp battle 为诊断，check.py 逐份空场回读。QA/reload.json 与 GLB_RELOAD_ASSERTION_TABLE.md：67份可读，59份通过脚本检查，8单位原骨动作数不符合统一25/12；保留97条原动作，等制作人决定是否另建标准版。待核全动作穿插、法线贴图、Godot性能与视觉批准。

## UNIT_REFORGE_04 历史依赖

2026-12-27。B01 步兵母版继续有效。04 仅为候选，正式游戏和旧资产库未改。03 保留历史源与成品，清理了验收、临时回读和截图。H01B_05 归档，环境暂停。

## 当前入口

- delivery/war_island_rise/units_reforge_04/单位 共 27 组 GLB 与同名带 _图标 的 256 RGBA 头像。排除旧剑士。以旧库敌人史莱姆、豺狼人以及玩家民兵、长枪兵透明头像为参考，不用全身卡。魔金傀儡沿用历史文件名。
- src/*.blend 为编辑源，src/roster.json 含路径和成本，attack_sync.json 为零起帧 30 fps。修改另存。批次目录运行 ..\..\..\.studio\Scripts\python.exe -Xutf8 -B scripts\batch_bake_export_units.py -- all，再同解释器运行 scripts\render_unit_icons.py -- all。可用 militia 等 ID 替代 all。重导覆盖候选对应输出，动作改时另核事件帧。
- qa_renders 先看 Portraits、Axes、Motion、Godot_Close 和 Attack.gif。Blender 重读 195 动作 7646 帧，所测碰撞对与地面检查通过。Godot 独立预览 27 例及 112 实例，民兵倒地切回待机斧刃朝前。正式游戏混合、傀儡 4.09 米宽队距、同元素尺寸小图辨认待核。
 
## 仍有效的环境候选

R01A / G01A 尚未获批准。组合源 生产源/R01A/Crossing.blend，第 22 帧，48°/24°、宽 18.4 m。草地 0，桥面 +0.186，水 −0.20。若恢复树木任务，保留 Field、桥与石位，调整树位后按 field.json 重绘根部裸土。

## R01A 岩石入口
- `生产工具/rock_form.py` 为支撑平面、裂片、磨角和材质源，种子 47129 + 单体序号。`生产工具/rock.py` 为构建和布局入口，依赖 human、resident、ground、ground_field、G01A/Meadow.blend 及 G01A/anchors.json。ground.py 的 townsfolk 第 142 行两句缺换行，本批仅在载入时内存兼容，旧源未改。`生产源/R01A/Outcrop.blend` 为可编辑多边形，Cells.blend 并排摆放，仅展示位移；手修另存。单体重导应将位置归零，格块按 cells.json 还原局部坐标。默认 B | Weathered，切 A 在材质槽替换为对应 A | Planes。石材为内嵌 Base（sRGB）、ORM（线性 G 粗糙度、B=0），无外部 Shader；原图同目录。石色基准 sRGB 155/151/143，人工石材宜从无苔 A 取色。
- `候选交付/R01A/`：ROCK_A/B/C 地上高 0.83/2.38/1.36 m，埋入约 0.19/0.31/0.23 m，188/300/200 三角面，各 1 材质 2×1024²；Chip/Flake 0.38/0.23 m、72/44 面、各 1 材质 2×256²。地面锚点，Blender (x,y,z) → Godot (x,z,-y)。Shoal/Crown/Strike 为不含地面的组合参考，各 7 节点，664/920/820 面、4/5/4 材质；4 m 局部 ±2 m 内，非碰撞、采矿或通行约束。每份 GLB 配 1024/128/64 透明 PNG，含埋入部分。
- `批次记录/R01A/cells.json` 保留相对布置 [种类,x,y,埋入偏移,偏航度,等比缩放]；field.json 为实景坐标、地色和接地，林缘 Crown 与 Strike 中心相距 4 m，另有 Shoal 和 15 个岸石。新增 212 簇草中 85 簇保留显示，含旧草各层共隐藏 260 簇石内草根。audit/alpha/source 记录 8 份 Blender GLB 回读、无退化或异常法线、焊接检查闭合、贴图和透明边界；实景 36 处高低点跨地表，七人第 22 帧脚底已核，非全身碰撞保证。B01 已在独立 Godot 中使用部分岩石，完整组合与性能待验。
- `预览场景/R01A/` 先看 05_Crossing、02_Scale、04_Cells、07_AB、06_Shore；另有 01_Forms、03_Close、05_Neighbours、05_Pitch、08_Readback、09_Icons。均 Blender，非游戏截图。根目录 Git Bash，必须用未占用批号，勿覆盖手修：
```bash
B=blender; V=R01A_02
for j in stone groups check field plates bench; do "$B" -b --factory-startup --python-exit-code 1 -P 生产工具/rock.py -- "$V" "$j" || exit 1; done
python 生产工具/rock_sheet.py "$V"
```

## 地表入口与实测
- 权威参数 `生产工具/ground_field.py`：世界米制色阶、路宽 radius、路径 path、湿岸 distance、根区和低频噪声；`生产工具/ground.py`：网格、导出、散布、回读、相机。`生产源/G01A/Nursery.blend` 为原始网格和材质（地表与截面隐藏，开眼与渲染开关后单独用）；Meadow 为打包回读组合，H01B_05 七人，0–59 帧 30 fps，行走外移 1.10 m/s，循环回起点。手修另存。A 是同几何同粗糙度换三角平涂贴图 Facets_Base，非减面版；B 为默认内嵌 PBR。换 A 可把 Field 材质槽 0 指向槽 1 的材质。
- `候选交付/G01A/`：Field.glb 32×32 m，131072 三角面、1 材质、2×2048²，原点桥心地面，Godot X -20..12、Z -16..16。水仅静态色面，旧水纹、桥、树石、人物、植被不在这个 GLB 内。Grass/Dry/Wet 为独立 4 m 样面，各 2 面、1 材质、2×512²，非全场重复砖；Slice 为 4×4×0.44 m 展示截面，顶面 0、底 -0.44，36 面，非玩法规格。各配 1024² 透明 PNG；Mini 为 Slice 加十簇，另出 128/64 图标。
- Fan/Clover/Rush/Oat/Star 分别 50/63/65/171/97 三角面，双面单材质、无贴图、顶点色，根底下插 9 mm。种子 17261，G01 I、II、III 集合累加（同时开视口和渲染）222/678/1530 簇，15027/47364/105717 面。`批次记录/G01A/instances.json` 行为 [层0起,名称,x,y,z,偏航弧度,sx,sy,sz]，Blender → Godot 位置 (x,z,-y)、偏航绕 Y 同号、缩放 (sx,sz,sy)，建议按品种 MultiMesh。不是实测绘制成本。
- Godot 可直接用 GLB 内嵌贴图；可选独立 `候选交付/G01A/Field.gdshader`（手工维护，重生新批次需另拷）。field_base 绑 Field_Base.png（sRGB）；field_orm 绑 Field_ORM.png（线性，G 粗糙度、B=0、R=1），开 mipmap。固定世界 use_world_xz=true，northwest=(-20,-16)，extent=(32,32)，跨格共用；超范围夹边，不宜平铺。移动/缩小模型改 false 用原 UV。tint 白、roughness_shift 0，detail_amount 默认 0，可接中灰为中性的灰度细节，detail_m 控制米制周期。场景静态烘焙，不会动态适应换邻格、树石或道路。B01 在独立 Godot 中使用 Field.glb 内嵌材质与部分草簇，独立着色器和性能待验。
- `预览场景/G01A/` 查看 01_Meadow、05_Bay、05_Walk.gif、06_Density、07_AB；另有 01_Pitch、02_Cells、03_Edges、04_Boots、08_Readback。Blender 回读组合，不是游戏截图。`批次记录/G01A/` 的 audit/contact/qa：十份 GLB 回读、零退化与异常法线；Field 66049 个平面点，UV 偏差 0，64 个格面图案均不同。七人 60 帧最低点相对标高误差 <0.001 mm，不等于全身碰撞测试。1760×990 默认投影东西/南北 4 m 约 368/303 px，1.8 m 竖杆约 115 px。
- 重生：根目录 Git Bash，须用空批号，保留本批次及手工 shader。依赖本机 Blender 内置 NumPy、项目 lib 的 Pillow、微软雅黑、F00C/River.blend、H01B_05 两份 GLB 与 rig.json、人物脚本（旧入口见批次记录/R01A/CURRENT_before_B01.md）。
```bash
B=blender; V=G01A_02
for j in bake make icons stage render life; do "$B" -b --factory-startup --python-exit-code 1 -P 生产工具/ground.py -- "$V" "$j" || exit 1; done
python 生产工具/ground_sheet.py "$V"
```

