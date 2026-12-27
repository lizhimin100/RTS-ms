# 原岛崛起 · 方块军团 02

2026-12-25。B01 步兵外观已获制作人确认。此批 28 套保留候选状态。工程内相对路径以本目录为基准。先看 [45° 合照](qa_renders/FULL_ROSTER_LINEUP_45DEG_GROUP_SHOT.png)、[八角色攻击](qa_renders/Godot_Attack.gif)、[112 实例](qa_renders/Godot_112.png)、[旧库清点](ROSTER_AUDIT_AND_DEFECT_LOG.md)。

## 代码同步

下表为 attack 的建议事件。零起帧，total_frames 含首末两帧，秒数用 (total_frames − 1) / fps。事件时刻用事件帧 / fps。横线表示该事件不适用。远程命中由游戏投射物决定。萨满按法术发射处理，火枪按开火处理。没有向游戏写入伤害、飞行逻辑、碰撞体或动画事件。弩兵 shoot 与 attack 使用相同发射点，不能双触发。弓手和弩兵在发射时缩小手中矢，归位时恢复。农民携带物也用骨缩放显隐，切换须播放对应动作。详见 [attack_sync.json](attack_sync.json)，另含 guard_attack、shoot、attack_alt 适用事件与 GLB 校验值。

|unit_id|attack_hit_frame|projectile_release_frame|total_frames|fps|
|---|---:|---:|---:|---:|
|infantry|11|—|23|30|
|militia|11|—|23|30|
|crossbowman|—|16|33|30|
|spearman|11|—|23|30|
|archer|—|18|37|30|
|farmer|11|—|23|30|
|swordsman|11|—|23|30|
|spellbreaker|11|—|23|30|
|musketeer|—|16|33|30|
|knight|13|—|27|30|
|golem|15|—|31|30|
|blackiron|11|—|23|30|
|gnoll|14|—|29|30|
|gnoll_scout|11|—|23|30|
|gnoll_chief|14|—|29|30|
|gnoll_sentinel|14|—|29|30|
|gnoll_raider|14|—|29|30|
|gnoll_shaman|—|14|29|30|
|slime_boss|12|—|25|30|
|slime|12|—|25|30|
|slime_small_leaf|12|—|25|30|
|slime_small_rock|12|—|25|30|
|slime_medium_water|12|—|25|30|
|slime_medium_leaf|12|—|25|30|
|slime_medium_rock|12|—|25|30|
|slime_large_water|12|—|25|30|
|slime_large_leaf|12|—|25|30|
|slime_large_rock|12|—|25|30|

## 运行资产

XYZ 为 GLB 默认绑定几何外包，米，含挂件。接地 XZ 是最低平面上的顶点范围。两者都不能直接替代玩法占地。根与场景节点采用单位变换，导入后由游戏外移。每份 GLB 一张皮肤、一个网格，顶点刚性单骨权重，顶点色和常量 PBR，无外置纹理。普通表面开启顶点色，实例按准确材质名复制并覆盖 team、team_trim，蓝金 #305DA5 / #D9B55C，红黑 #BB342C / #16120F。史莱姆增加可换色的额饰和顶圈，主体_透明 为保留的历史槽名，当前使用不透明高光胶体。自发光用于眼或核心，指定阵营时按需覆盖队色。旧服饰与铁木材质合并，不再依赖旧贴图。

动作数、逐帧样本、三角面、GLB 字节、材质图元总计分别为 194 / 7646 / 47816 / 9139176 / 165。112 实例图由 28 种各四个组成，56 蓝对 56 红，属于独立绘制观察。未计时，未测正式加载器、正式导航、伤害或 0.2 秒盲辨。

|unit_id|relative_glb_path|category|bbox_xyz|接地 XZ|origin|axis 前/上|bone_count|exact_action_list|material_slots|tri_count|纹理数|目检|
|---|---|---|---|---|---|---|---:|---|---|---:|---:|---|
|[infantry](png/infantry.png)|glb/alliance/infantry.glb|HUMAN_FOOT|1.301 × 1.755 × 0.775|0.482 × 0.336|0,0,0|−Z / +Y|25|attack, death, guard_attack, guard_death, guard_hurt, guard_idle, guard_lower, guard_raise, guard_walk, hurt, idle, walk|team, Matte, Hide_Oak, Forged, team_trim|2738|0|6/6|
|[militia](png/militia.png)|glb/alliance/militia.glb|HUMAN_FOOT|1.336 × 1.722 × 0.740|0.482 × 0.336|0,0,0|−Z / +Y|25|walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack|team, Matte, Hide_Oak, team_trim, Forged|1924|0|6/6|
|[crossbowman](png/crossbowman.png)|glb/alliance/crossbowman.glb|HUMAN_FOOT|1.278 × 1.720 × 1.254|0.482 × 0.336|0,0,0|−Z / +Y|25|death, hurt, idle, idle_b, reload, shoot, walk, attack|team, Matte, Hide_Oak, team_trim, Forged|2188|0|6/6|
|[spearman](png/spearman.png)|glb/alliance/spearman.glb|HUMAN_FOOT|1.178 × 2.270 × 0.615|0.482 × 0.336|0,0,0|−Z / +Y|25|walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack, cast|team, Matte, Hide_Oak, Forged, team_trim|2160|0|6/6|
|[archer](png/archer.png)|glb/alliance/archer.glb|HUMAN_FOOT|0.927 × 1.722 × 1.003|0.482 × 0.336|0,0,0|−Z / +Y|25|attack, cast, death, hurt, idle, walk|team, Matte, Hide_Oak, team_trim, Forged|2208|0|6/6|
|[farmer](png/farmer.png)|glb/alliance/farmer.glb|HUMAN_FOOT|1.357 × 1.620 × 0.675|0.459 × 0.320|0,0,0|−Z / +Y|25|attack, carry_gold, carry_gold_idle, carry_wood, death, hurt, idle, idle_scratch, idle_stretch, walk|team, Matte, Hide_Oak, team_trim, Forged|2000|0|6/6|
|[swordsman](png/swordsman.png)|glb/alliance/swordsman.glb|HUMAN_FOOT|1.770 × 2.570 × 1.236|0.630 × 0.439|0,0,0|−Z / +Y|25|idle, walk, attack, hurt, death|team, Matte, Hide_Oak, Forged, team_trim|2806|0|6/6|
|[spellbreaker](png/spellbreaker.png)|glb/alliance/spellbreaker.glb|HUMAN_FOOT|1.453 × 1.798 × 0.803|0.482 × 0.336|0,0,0|−Z / +Y|25|attack, cast, death, hurt, idle, idle_alt, walk|team, Matte, Hide_Oak, Forged, team_trim|2672|0|6/6|
|[musketeer](png/musketeer.png)|glb/alliance/musketeer.glb|NON_HUMAN|0.774 × 1.420 × 1.128|0.402 × 0.280|0,0,0|−Z / +Y|25|attack, death, hurt, idle, idle_alt, reload, walk|team, Matte, Hide_Oak, team_trim, Forged|1960|0|6/6|
|[knight](png/knight.png)|glb/alliance/knight.glb|CAVALRY|1.286 × 2.820 × 2.150|0.558 × 1.169|0,0,0|−Z / +Y|26|attack, dash, death, hurt, idle, walk, guard_raise, guard_idle, guard_lower|team, Hide_Oak, Forged, team_trim, Matte|3028|0|6/6|
|[golem](png/golem.png)|glb/alliance/golem.glb|NON_HUMAN|2.650 × 4.304 × 1.221|1.278 × 0.821|0,0,0|−Z / +Y|14|attack, attack_alt, dash, death, hurt, idle, walk|team, Forged, Matte, team_trim|1736|0|6/6|
|[blackiron](png/blackiron.png)|glb/enemies/blackiron.glb|HUMAN_FOOT|1.430 × 1.693 × 0.797|0.482 × 0.336|0,0,0|−Z / +Y|25|walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack|team, Matte, Hide_Oak, Forged, team_trim, 自发光|2564|0|6/6|
|[gnoll](png/gnoll.png)|glb/enemies/gnoll.glb|NON_HUMAN|1.258 × 1.960 × 1.282|0.436 × 0.282|0,0,0|−Z / +Y|18|walk, roar, idle, hurt, death, attack|team, Hide_Oak, team_trim, Matte, Forged, 自发光|2418|0|6/6|
|[gnoll_scout](png/gnoll_scout.png)|glb/enemies/gnoll_scout.glb|NON_HUMAN|1.145 × 1.760 × 1.162|0.448 × 0.255|0,0,0|−Z / +Y|18|walk, idle, hurt, death, attack|team, Hide_Oak, team_trim, Matte, Forged, 自发光|2044|0|6/6|
|[gnoll_chief](png/gnoll_chief.png)|glb/enemies/gnoll_chief.glb|NON_HUMAN|1.361 × 2.313 × 1.698|0.435 × 0.373|0,0,0|−Z / +Y|18|walk, roar, idle, hurt, death, attack|team, Hide_Oak, team_trim, Matte, Forged, 自发光|2704|0|6/6|
|[gnoll_sentinel](png/gnoll_sentinel.png)|glb/enemies/gnoll_sentinel.glb|NON_HUMAN|1.246 × 2.601 × 1.369|0.442 × 0.301|0,0,0|−Z / +Y|18|walk, roar, idle, hurt, death, attack|team, Hide_Oak, team_trim, Matte, Forged, 自发光|1972|0|6/6|
|[gnoll_raider](png/gnoll_raider.png)|glb/enemies/gnoll_raider.glb|NON_HUMAN|1.394 × 2.060 × 1.598|0.502 × 0.351|0,0,0|−Z / +Y|18|walk, roar, idle, hurt, death, attack|team, Hide_Oak, team_trim, Matte, Forged, 自发光|2146|0|6/6|
|[gnoll_shaman](png/gnoll_shaman.png)|glb/enemies/gnoll_shaman.glb|NON_HUMAN|1.183 × 2.228 × 1.179|0.431 × 0.259|0,0,0|−Z / +Y|18|walk, roar, idle, hurt, death, attack, cast|team, Hide_Oak, team_trim, Matte, Forged, 自发光|2116|0|6/6|
|[slime_boss](png/slime_boss.png)|glb/enemies/slime_boss.glb|NON_HUMAN|2.450 × 2.089 × 2.450|2.004 × 1.963|0,0,0|−Z / +Y|4|idle, walk, attack, hurt, death|team, 主体_透明, Matte, 主体, 自发光, team_trim|760|0|6/6|
|[slime](png/slime.png)|glb/enemies/slime.glb|NON_HUMAN|0.880 × 0.760 × 0.880|0.720 × 0.705|0,0,0|−Z / +Y|4|idle, walk, attack, hurt, death|team, Forged, Matte, 主体_透明, 主体, 自发光, team_trim|552|0|6/6|
|[slime_small_leaf](png/slime_small_leaf.png)|glb/enemies/slime_small_leaf.glb|NON_HUMAN|0.880 × 0.744 × 0.900|0.720 × 0.721|0,0,0|−Z / +Y|4|idle, walk, attack, hurt, death|team, 主体_透明, Matte, 主体, 自发光, team_trim|552|0|6/6|
|[slime_small_rock](png/slime_small_rock.png)|glb/enemies/slime_small_rock.glb|NON_HUMAN|0.904 × 0.785 × 0.904|0.739 × 0.724|0,0,0|−Z / +Y|4|idle, walk, attack, hurt, death|team, 主体_透明, Forged, Matte, 主体, 自发光, team_trim, Hide_Oak|672|0|6/6|
|[slime_medium_water](png/slime_medium_water.png)|glb/enemies/slime_medium_water.glb|NON_HUMAN|1.320 × 1.140 × 1.320|1.080 × 1.058|0,0,0|−Z / +Y|4|idle, walk, attack, hurt, death|team, Forged, Matte, 主体_透明, 主体, 自发光, team_trim|552|0|6/6|
|[slime_medium_leaf](png/slime_medium_leaf.png)|glb/enemies/slime_medium_leaf.glb|NON_HUMAN|1.320 × 1.153 × 1.350|1.080 × 1.082|0,0,0|−Z / +Y|4|idle, walk, attack, hurt, death|team, 主体_透明, Matte, 主体, 自发光, team_trim|552|0|6/6|
|[slime_medium_rock](png/slime_medium_rock.png)|glb/enemies/slime_medium_rock.glb|NON_HUMAN|1.356 × 1.172 × 1.356|1.109 × 1.086|0,0,0|−Z / +Y|4|idle, walk, attack, hurt, death|team, 主体_透明, Forged, Matte, 主体, 自发光, team_trim, Hide_Oak|672|0|6/6|
|[slime_large_water](png/slime_large_water.png)|glb/enemies/slime_large_water.glb|NON_HUMAN|1.880 × 1.579 × 1.880|1.538 × 1.506|0,0,0|−Z / +Y|4|idle, walk, attack, hurt, death|team, Forged, Matte, 主体_透明, 主体, 自发光, team_trim|696|0|6/6|
|[slime_large_leaf](png/slime_large_leaf.png)|glb/enemies/slime_large_leaf.glb|NON_HUMAN|1.880 × 1.650 × 1.918|1.538 × 1.537|0,0,0|−Z / +Y|4|idle, walk, attack, hurt, death|team, 主体_透明, Matte, 主体, 自发光, team_trim|608|0|6/6|
|[slime_large_rock](png/slime_large_rock.png)|glb/enemies/slime_large_rock.glb|NON_HUMAN|1.929 × 1.644 × 1.929|1.578 × 1.545|0,0,0|−Z / +Y|4|idle, walk, attack, hurt, death|team, 主体_透明, Forged, Matte, 主体, 自发光, team_trim, Hide_Oak|816|0|6/6|

## 编队尺寸复核

单位为米。接地范围取默认绑定位置最低面上方 1 毫米内的顶点（容纳旧豺狼人酋长两侧脚底的微小高度差），反映鞋底、足爪、蹄底或胶体底面。全宽、全深包括装备。玩家编队继续使用原玩法占地，不能从这两种范围推导碰撞体。新版保留 B01 公共站姿和靴形，弩臂、弓梢与长剑按俯视可读性展开。旧剑士 2.571 m 的身高由母版整体放大对齐，靴距随之增加。优先用游戏实际队距复核剑士、弩兵及骑士并排和前后交叠。豺狼人、史莱姆与傀儡三轴总尺寸均在旧外包 ±10% 内，落地形状有所变化。

|unit_id|旧接地 XZ|新接地 XZ|旧全宽 × 全深|新全宽 × 全深|
|---|---|---|---|---|
|infantry|0.449 × 0.310|0.482 × 0.336|1.165 × 0.627|1.301 × 0.775|
|militia|0.445 × 0.302|0.482 × 0.336|1.198 × 0.617|1.336 × 0.740|
|crossbowman|0.449 × 0.281|0.482 × 0.336|0.780 × 0.851|1.278 × 1.254|
|spearman|0.445 × 0.306|0.482 × 0.336|1.298 × 0.506|1.178 × 0.615|
|archer|0.400 × 0.300|0.482 × 0.336|1.034 × 0.585|0.927 × 1.003|
|farmer|0.436 × 0.277|0.459 × 0.320|0.885 × 0.720|1.357 × 0.675|
|swordsman|0.446 × 0.366|0.630 × 0.439|1.231 × 0.555|1.770 × 1.236|
|spellbreaker|0.402 × 0.298|0.482 × 0.336|1.352 × 0.680|1.453 × 0.803|
|musketeer|0.450 × 0.320|0.402 × 0.280|0.812 × 0.676|0.774 × 1.128|
|knight|0.586 × 1.145|0.558 × 1.169|1.038 × 1.999|1.286 × 2.150|
|golem|1.134 × 0.540|1.278 × 0.821|2.650 × 1.221|2.650 × 1.221|
|blackiron|0.445 × 0.318|0.482 × 0.336|1.232 × 0.628|1.430 × 0.797|
|gnoll|0.569 × 0.287|0.436 × 0.282|1.258 × 1.282|1.258 × 1.282|
|gnoll_scout|0.478 × 0.256|0.448 × 0.255|1.145 × 1.162|1.145 × 1.162|
|gnoll_chief|0.648 × 0.290|0.435 × 0.373|1.361 × 1.698|1.361 × 1.698|
|gnoll_sentinel|0.545 × 0.279|0.442 × 0.301|1.246 × 1.369|1.246 × 1.369|
|gnoll_raider|0.623 × 0.298|0.502 × 0.351|1.394 × 1.598|1.394 × 1.598|
|gnoll_shaman|0.499 × 0.257|0.431 × 0.259|1.183 × 1.179|1.183 × 1.179|
|slime_boss|2.389 × 2.389|2.004 × 1.963|2.450 × 2.450|2.450 × 2.450|
|slime|0.858 × 0.858|0.720 × 0.705|0.880 × 0.880|0.880 × 0.880|
|slime_small_leaf|0.845 × 0.845|0.720 × 0.721|0.880 × 0.900|0.880 × 0.900|
|slime_small_rock|0.792 × 0.792|0.739 × 0.724|0.904 × 0.904|0.904 × 0.904|
|slime_medium_water|1.287 × 1.287|1.080 × 1.058|1.320 × 1.320|1.320 × 1.320|
|slime_medium_leaf|1.267 × 1.267|1.080 × 1.082|1.320 × 1.350|1.320 × 1.350|
|slime_medium_rock|1.188 × 1.188|1.109 × 1.086|1.356 × 1.356|1.356 × 1.356|
|slime_large_water|1.820 × 1.820|1.538 × 1.506|1.880 × 1.880|1.880 × 1.880|
|slime_large_leaf|1.805 × 1.805|1.538 × 1.537|1.880 × 1.918|1.880 × 1.918|
|slime_large_rock|1.690 × 1.690|1.578 × 1.545|1.929 × 1.929|1.929 × 1.929|

## VISION_QA_SIGN_OFF

以下为本批自检。每行链接到压力图。同目录 IMG_A 为四视图，IMG_B 每动作左六格为斜前，右六格为侧面，格内编号为帧。IMG_C 为关键帧放大，IMG_D 是与步兵同屏的 45° 蓝金、红黑俯视对照。Blender 5.1.2 回读后用 Cycles 渲染，动作格按姿势独立居中缩放，判断世界相对尺度和队列遮挡请看 Godot 4.7.2 Forward+ 的合照及 34、48、62 度对照。GIF 为每个攻击等相位抽帧并放慢，实际同步请用上表。目检 PASS 表示这些观察角度下无明显问题。逐帧检查覆盖地面、绑定、循环、持械与头躯干肩臂、骑手腿与马腹等选定三角面组合，见 scripts/readback_qa_units.py。未穷举每对部件、动画混合、插值时刻或碰撞体，关节和覆盖甲有意搭接。

|单体|V_MESH|V_CLIPPING|V_MOTION|V_CLASS_ID|V_TEAM_DYE|V_PBR|复核要点|
|---|---|---|---|---|---|---|---|
|[infantry](qa_renders/infantry/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|剑盾分侧，F11 盾沿让开肩甲，盔脊在双配色均可见。|
|[militia](qa_renders/militia/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|F11 圆盾侧转，短斧从右前方落下，软帽与小盾区别于步兵。|
|[crossbowman](qa_renders/crossbowman/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|横臂和箭匣清楚，F16 矢离槽，F21 后坐，装填左手回收。弩托收短。|
|[spearman](qa_renders/spearman/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|F11 双手共杆，后端止于后手，侧面伸展清楚。正前俯视杆身与头盔仍会重合。|
|[archer](qa_renders/archer/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|兜帽斜背箭筒，F18 弦向前回弹，弓梢在 F32 横放。俯视朝正前时弓身略细。|
|[farmer](qa_renders/farmer/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|宽檐帽与镐清楚。F13 木捆和金袋在左手有不同轮廓，F54 挠头在帽侧，伸展手位更高。|
|[swordsman](qa_renders/swordsman/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|高盔冠与圆盾可辨，F11 剑平出。身高沿用旧剑士单独比例，远高于步兵。|
|[spellbreaker](qa_renders/spellbreaker/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|十字刃移至体外，F11 轮刃和盾分离。斜后方辨识主要靠尖肩。|
|[musketeer](qa_renders/musketeer/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|短身铜箍长管，F16 举枪，F21 复位。俯视武器比弩更长。|
|[knight](qa_renders/knight/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|F13 枪尖向前，盾与马颈分开，F48 人马同侧落地。鞍座遮挡部分大腿。|
|[golem](qa_renders/golem/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|金色重拳与亮胸芯分离，F15 伸拳，F48 背倒。大体量后排易挡其他角色。|
|[blackiron](qa_renders/blackiron/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|黑面罩、亮眼缝与战斧可辨，F11 斧刃向外，盾沿避开左肩。|
|[gnoll](qa_renders/gnoll/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|圆盾和单刃，F14 腰下斩，张口时牙与肩分开，F48 已仰倒。|
|[gnoll_scout](qa_renders/gnoll_scout/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|灰毛双短刃与小体型可辨，F11 低刺，F48 屈膝倒地。|
|[gnoll_chief](qa_renders/gnoll_chief/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|角冠、骨刺肩和双刃斧分层，吼叫时斧面向外，F14 劈下。|
|[gnoll_sentinel](qa_renders/gnoll_sentinel/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|长矛高出耳尖，F14 杆身外移，俯视靠长杆和无角头型与萨满区分。|
|[gnoll_raider](qa_renders/gnoll_raider/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|尖肩和长刃，F14 低位出刀，F48 侧展。远景主要靠无盾肩刺区别于战士。|
|[gnoll_shaman](qa_renders/gnoll_shaman/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|双角与青色杖尖，F14 举杖，F48 杖沿身体侧边落下。|
|[slime_boss](qa_renders/slime_boss/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|王冠随胶体下压，F34 顶冠与眼部没有脱离，金冠在红色盘面上仍醒目。|
|[slime](qa_renders/slime/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|浅蓝波晶与深蓝底边，F12 前冲，F34 同步压扁。小中型需以同镜头尺寸区分。|
|[slime_small_leaf](qa_renders/slime_small_leaf/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|黄绿色双叶芽和浅色额面，F12 前冲，F34 同步压扁。小中型需以同镜头尺寸区分。|
|[slime_small_rock](qa_renders/slime_small_rock/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|橙晶深灰壳和两侧岩块，F12 前冲，F34 同步压扁。小中型需以同镜头尺寸区分。|
|[slime_medium_water](qa_renders/slime_medium_water/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|浅蓝波晶与深蓝底边，F12 前冲，F34 同步压扁。小中型需以同镜头尺寸区分。|
|[slime_medium_leaf](qa_renders/slime_medium_leaf/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|黄绿色双叶芽和浅色额面，F12 前冲，F34 同步压扁。小中型需以同镜头尺寸区分。|
|[slime_medium_rock](qa_renders/slime_medium_rock/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|橙晶深灰壳和两侧岩块，F12 前冲，F34 同步压扁。小中型需以同镜头尺寸区分。|
|[slime_large_water](qa_renders/slime_large_water/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|浅蓝波晶与深蓝底边，F12 前冲，F34 同步压扁。大体型另有两枚前牙。|
|[slime_large_leaf](qa_renders/slime_large_leaf/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|黄绿色双叶芽和浅色额面，F12 前冲，F34 同步压扁。大体型另有两枚前牙。|
|[slime_large_rock](qa_renders/slime_large_rock/IMG_C.png)|PASS|PASS|PASS|PASS|PASS|PASS|橙晶深灰壳和两侧岩块，F12 前冲，F34 同步压扁。大体型另有两枚前牙。|

## 改动和复用

- src/BlockyHuman_Master.blend 从独立库 B01 载入。BaseBody 中 Mesh_BlockyBase、CONTROL_RIG、DEFORM_RIG 及挂点共用。切换 Kit_ 集合的视口与渲染开关，仅显示一套。选 CONTROL_RIG 用 unit_id.动作名，无该项回退同名基础动作。步兵 attack 在本批重制盾臂。基础 idle、walk、hurt、death 以 B01 为底，持械姿势有覆盖。非默认套件的 shield 跟随约束，弓、弩、农民预览请静音，其他恢复。左右 GRIP 驱动 weapon_L/R，远程改用 shield 控箭，农民用 shield 控金袋、weapon_L 控木捆。双手武器通过目标位置解算，部分姿势伸缩手臂，最大局部倍率限制为 1.5。农民、矮人及剑士在导出时等比调整网格、静止关节和动作位移适配旧身高。默认步兵每步行周期外移 0.648 m，防御走 0.476 m。
- src/BlockyKnight_Mounted.blend 为独立 26 骨，马体 barrel 下接四肢、颈头和尾，骑手通过 saddle 耦合 r_chest、r_helm、r_arm、r_boot 及 lance、buckler。两套骨链在同一 Armature 中合并烘焙。src/Alliance_Golem.blend、src/Enemy_*.blend 各自独立。史莱姆用 gel 驱动 core、crest，豺狼人用 hips 带胸口、吻、颌、尾和弯腿。所有独立源选 DEFORM_RIG 编辑同名动作。
- 编辑前复制本批目录另存，保留相同相对层级。现有 .blend 是重导入口。按原始网格、Enamel 角点色、骨组和法线导出，新增修改器先应用。GLB 文件由重导覆盖。重建命令拒绝覆盖已有源，须在新批空 src 执行。生成入口依赖独立库 B01 母版，回读图依赖独立库 生产工具/lib 的 Pillow，独立舞台使用 G01A 和 R01A，合照放大地面以免露边，人物保持米制。Python 3.12 需 numpy、Pillow、zstandard。系统命令通过本机可执行程序解析。

```bash
# 在本目录，旧库存在才需重新清点。已有 audit/roster.json 时可跳过
python scripts/audit_legacy_units.py
# 仅全新空源批次才执行下面两行
# blender -b --factory-startup --python-exit-code 1 -P scripts/batch_bake_export_units.py -- build all
# python scripts/portable.py
blender -b --factory-startup --python-exit-code 1 -P scripts/batch_bake_export_units.py -- all
blender -b --factory-startup --python-exit-code 1 -P scripts/readback_qa_units.py -- all
blender -b --factory-startup --python-exit-code 1 -P scripts/render_multimodal_qa_sheets.py -- all
godot --path scripts/godot --script verify.gd -- film
# 逐张复核后更新 audit/vision.json，再汇总
python scripts/publish_checks.py
```

## 下一次重点

先看弓手正面弓梢与脸的投影、枪兵高俯角下枪尖与盔顶的重叠、豺狼人战士和掠夺者的远景差异。骑士、剑士、弩、农民等装备宽深和历史外包有差别，尤其弩兵绑定时横臂和箭匣增大，正式队距须由游戏端确认。角色交付覆盖旧库完整人物并集，正式游戏启用清单未单独取得。
