# BLOCKY_UNIT_MASTER_01 · B01 方块步兵

2026-12-25，独立候选。先看 预览场景/B01/RENDER_03_Formation_45.png 与 Godot_Swap.gif。旧库只读，两份样本位置和度量见同目录 LEGACY_BLOCKY_DISSECTION_REPORT.md 与 lock.json。H01B_05 原位冻结。

## 交付与取舍

|候选交付/B01/ 下同名 GLB 和透明 PNG|本地 XYZ 范围 m|尺寸 m|顶点 / 三角面|字节|
|---|---|---|---:|---:|
|Blocky_Infantry|−0.67432, 0, −0.52467 至 0.62715, 1.755, 0.25050|1.30146 × 1.755 × 0.77517|4924 / 2738|572068|
|Blocky_Militia_Proof|见 QA.json|1.15118 × 1.722 × 0.62053|2654 / 1484|428408|

均为单一网格、单一皮肤、5 图元，1 权重/点。透明 PNG 1024²。顶点计入材质、颜色和法线拆分。步兵比旧 3356 面减少 618 面，增加两个表面槽。持剑右手为 +X，盾左手为 −X，Blender (x,y,z) → GLB (x,z,−y)，正面 −Z，向上 +Y，1 单位 1 m。脚底外框中心为零，根节点和 root 单位变换。剑刃最宽 0.158 m，最厚 0.064 m，盾木层 0.074 m。新肩甲总宽 0.992 m，头部含须盔约 3.08 头身。

## 权威入口

生产源/B01/BlockyHuman_Master.blend 为可拆改、可重新烘焙的母版。生产工具/B01/forge.py、motion.py、sockets.py 为初始生成参数。预览使用固定种子 3787。切换 Kit_Infantry 和 Kit_Militia_Proof 的显示器、相机，保留 BaseBody、ControlRig 和 DeformRig_25。默认关闭视口覆盖层，编辑骨时打开，选 CONTROL_RIG 进姿势模式，按需打开 In Front。DEFORM_RIG 隐藏在视口内，按 H 的逆操作或从大纲恢复。默认 FK，前臂和小腿有双侧 IK 约束，将 IK_hand_L/R 或 IK_foot_L/R 对齐目标后把对应影响从 0 调至 1。未提供自动 IK/FK 对齐或极向控制器。GRIP_R/L 在手下驱动武器，盾约束跟左握点，保留旧 shield 的 chest 父链。手修 IK 后应重跑检查。

Mesh_BlockyBase 用对称硬关节和局部交叠保持块形。覆盖件按同名刚性区域复制组权重。制作物体原点和局部变换保持单位，编辑网格或应用变换，保持 Enamel 面角色、材质名及自定义法线。导出器读原网格，不应用额外修改器。新增配件放入对应套件，开启物体渲染，装甲按同名骨分组，单手物件沿以下握点制作。没有第二套权重或人体。集合 12_Actions 和 Shared_PBR_Mats 的 Index 对象保留分层及配色索引，真实动作在动作编辑器，材质在各网格上。

|Blender 标记|导出骨|说明|
|---|---|---|
|SOCKET_HEAD|head|帽盔、盔脊|
|SOCKET_SHOULDER.L / .R|shoulder_L / shoulder_R|肩甲，取外端|
|SOCKET_TORSO|chest|胸甲、罩衣、背件|
|SOCKET_HAND_R|weapon_R|右手握点，Blender (0.352,0.238,0.754)|
|SOCKET_HAND_L|weapon_L、shield|左握点 (−0.352,0.238,0.754)，盾牌用 shield|
|SOCKET_PELVIS|hips|腰带，分腿甲另跟 thigh_L/R|

25 骨父链如下，静止头尾见 rig.json。锁定名称和父级，重建了关节落点、轴和静止矩阵。旧动画不保证直接套用。

- root → hips → spine → chest → neck → head
- chest → shield
- chest → shoulder_L → upperarm_L → forearm_L → hand_L → weapon_L
- chest → shoulder_R → upperarm_R → forearm_R → hand_R → weapon_R
- hips → thigh_L → shin_L → foot_L → toe_L
- hips → thigh_R → shin_R → foot_R → toe_R

## 片段

30 fps，含首末帧，循环播放时省略最后重复帧。外层自行设置循环和位移。root 保持静止，旧版倒地、举盾的根位移改由身体关节承担。两文件 12 个片段采样完全相同。民兵只验证共用能力，盾防时左手为空，短斧沿用剑的运动轨迹。

|层|动作和帧范围|使用|
|---|---|---|
|TIER_SHARED_CORE|idle 0–108，walk 0–26，hurt 0–9，death 0–32|前二循环。walk 每周期沿前方 0.648 m|
|TIER_WEAPON_STYLE|attack 0–22，guard_attack 0–24，guard_hurt 0–9，guard_death 0–40|单次，建议剑击观察 F11 / F12|
|TIER_WEAPON_STYLE|guard_raise 0–14，guard_lower 0–14|单次过渡|
|TIER_WEAPON_STYLE|guard_idle 0–108，guard_walk 0–26|循环。防御走每周期 0.476 m|

## 颜色与运行时

共用低频色板，金属/粗糙度取 glTF PBR 常量，线性 COLOR_0，无 UV、贴图、外置 Shader 或烘焙依赖。Forged 0.78/0.35，Hide_Oak 0.025/0.58，Matte 0/0.84，team 0/0.79，team_trim 0.32/0.48。用材质名定位两个槽并为实例复制后覆色。蓝 #305DA5、金 #D9B55C，红 #BB342C、黑 #16120F。两槽使用白色顶点色，team 排首，防止本机 Godot 运行时 GLTFDocument 对首表面未自动开启顶点色。其余三个非阵营槽必须开启顶点色。步兵两槽分别占静止网格总表面积 6.81% 与 4.03%，含不可见面。近战俯视主要靠盔脊、肩甲，侧向时盾面窄。保留短眉鼻块和短须、当前金边面积作为待审试案。

## 回读证据

- QA.json 来自两次空场景导入。每套 444 个逐帧样本，脚底、根、网格刚性、关节间距、循环闭合、三角面退化及法线长度检查。两种步行抵消外移后支撑误差均小于 0.001 mm。步兵逐帧检查剑与头、胸、右肩、右上臂、前臂、盾及盾与头、胸的三角面相交。未穷举其他碰撞或插值姿势。母版外链为空。GLB 不含控制物和隐藏套件。
- Godot.json 记录独立 Godot 4.7.2 Forward+ 动态导入、逐帧骨矩阵有限性与两组换色。Godot_34/45/48/62 是偏航 24° 正交 20 对 20，前三张宽 16.6 m，62° 宽 18.4 m。Godot_Contact 为压紧阵型，Godot_Dye 为换色与换装近景。Godot_Swap.gif 为同步抽帧，步行原地，待机节选。使用 G01A Field、草丛和 R01A 岩石，画外边缘镜像补地。无正式游戏接入或性能、0.2 秒识别率保证。
- RENDER_01 棚光四视图，02 同地同光等高对比，03 引擎主图，04 源拆件与回读组合，05 关键帧。画板按观察目的各自缩放，仅 02 统一世界尺度。

## 重导与重建

在工程根目录运行。Blender 5.1.2 与 Godot 4.7.2 可执行文件用本机命令或临时环境变量解析，系统 Python 3.12 需 NumPy、Pillow、微软雅黑。以下为 Git Bash 示例。手修先将母版另存到新批次对应路径，复制 lock.json 至同批记录目录，再运行导出和回读。只需原样重导时 B01 会刷新两份候选 GLB，不回写母版。

```bash
T=生产工具/B01
V=B01
run_b01() { blender -b --factory-startup --python-exit-code 1 -P "$T/$1.py" -- "$V" "${@:2}"; }
run_b01 OneClick_Bake_Export_GLB && run_b01 GLB_Readback_QA
```

从零重建使用未占用批号，先放置旧库于相对位置 ../美术资源/美术资产。无旧库时可继承已审 lock.json 并跳过审计与旧版对照。不要覆盖或重生手修批次。

```bash
V=B01_02
run_b01 Legacy_Auditor && run_b01 forge && run_b01 OneClick_Bake_Export_GLB && run_b01 GLB_Readback_QA || exit 1
run_b01 plates actions views pair || exit 1
mkdir -p "批次记录/$V/film"
godot --path "$T/engine" --script check.gd -- "$V" motion || exit 1
python "$T/sheets.py" -- "$V" && python "$T/verify.py" -- "$V"
```

## 扩军顺序，等待批准

分母为 12 个动作槽。裸身、25 骨和色板预计共用 100%，动作占比按原样可沿用的片段估算，不能换算成人时。下列后三项没有生产。

|兵种|动作复用|新增或替换网格|动作差量|
|---|---|---|---|
|民兵验证|12/12，100%|布帽、皮背心、短斧已做|验证为 0。正式无盾方案需复审 attack 和 7 个 guard 槽|
|弩兵|4/12，33%|弩、弩矢、箭匣、护臂|8 槽改双手举弩、瞄准、发射、复位与防御，装填先嵌入攻击|
|长枪兵|4/12，33%|长枪、双手握点、肩甲变体|8 槽改架枪、突刺、收枪与防御，带枪高度约 2.27 m 单独验|
|弓箭手|4/12，33%|弓、弦、箭、背筒、护臂|8 槽改取箭、搭箭、开弓、释放与警戒|

每轮仅新增一套装备，复用底模权重，锁定旧命名，分别复验动作、武器、预算与双阵营镜头。远程和长杆的双手接触需再次确认。装备动态需求若超出 25 骨，单独评审道具方案。骑乘与异形保持独立。

