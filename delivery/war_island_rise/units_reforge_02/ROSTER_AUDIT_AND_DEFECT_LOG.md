# 旧库清点与缺陷诊断
旧美术库只读。按玩家、敌人、单位三个目录的完整角色取并集。优先玩家和敌人版本，旧同名角色合并动作，LOD、身体拆件和单独道具不另计兵种。旧库无游戏运行时注册表，剑士即使没有动画也纳入。尺寸是默认 POSITION 的 XYZ 包围盒，米。路径相对交付目录。旧姿势抽样见 [第 1 组](audit/legacy_0.jpg)、[第 2 组](audit/legacy_7.jpg)、[第 3 组](audit/legacy_14.jpg)、[第 4 组](audit/legacy_21.jpg)。新旧尺寸与逐项目检见 [交付清单](MANIFEST.md)。

## Wave 1

### infantry · HUMAN_FOOT

- ../../../../美术资源/美术资产/单位/联盟/联盟步兵/方块人_联盟步兵.glb
- [1.16499, 1.755, 0.62711] · 3356 tris · 25 bones
- 原动作 attack, death, guard_attack, guard_death, guard_hurt, guard_idle, guard_lower, guard_raise, guard_walk, hurt, idle, walk。合并后需覆盖 attack, death, guard_attack, guard_death, guard_hurt, guard_idle, guard_lower, guard_raise, guard_walk, hurt, idle, walk
- 材质 主体, team, team_trim
- F11 出剑与盾沿侧投影相叠，F7 双靴几乎并列。改外侧剑路并检查手盾间距。
- [新版压力图](qa_renders/infantry/IMG_C.png) · [回读数据](audit/infantry.json)

### militia · HUMAN_FOOT

- ../../../../美术资源/美术资产/玩家/联盟/模型/民兵.glb
- [1.1977, 1.7195, 0.61748] · 2228 tris · 25 bones
- 原动作 walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack。合并后需覆盖 walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack
- 材质 主体, team, team_trim
- F12 短斧横穿盾面投影，F8 迈步小。改用独立短斧弧与圆盾。
- [新版压力图](qa_renders/militia/IMG_C.png) · [回读数据](audit/militia.json)

### crossbowman · HUMAN_FOOT

- ../../../../美术资源/美术资产/单位/联盟/弩兵/方块人_弩兵.glb
- [0.77996, 1.72, 0.85098] · 4508 tris · 24 bones
- 原动作 death, hurt, idle, idle_b, reload, shoot, walk。合并后需覆盖 death, hurt, idle, idle_b, reload, shoot, walk, attack
- 材质 主体, team, team_trim
- shoot 9/19/27 三帧抱弩高度近似，前臂团在胸前。增加前托、后坐、上弦节拍。
- [新版压力图](qa_renders/crossbowman/IMG_C.png) · [回读数据](audit/crossbowman.json)

### spearman · HUMAN_FOOT

- ../../../../美术资源/美术资产/玩家/联盟/模型/长枪兵.glb
- [1.29779, 2.27144, 0.50561] · 3136 tris · 25 bones
- 原动作 walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack。合并后需覆盖 walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack, cast
- 材质 主体, team, team_trim
- F12 单手下压，副手垂于身侧，F16 已回正。改双握突刺。
- [新版压力图](qa_renders/spearman/IMG_C.png) · [回读数据](audit/spearman.json)

### archer · HUMAN_FOOT

- ../../../../美术资源/美术资产/单位/联盟/弓箭手/弓箭手.glb
- [1.034, 1.82, 0.585] · 6576 tris · 26 bones
- 原动作 attack, cast, death, hurt, idle, walk。合并后需覆盖 attack, cast, death, hurt, idle, walk
- 材质 主体, team, team_trim
- F13 弦投在面部，F26 白色手臂与胸甲混成一块。改深色兜帽与分色护臂。
- [新版压力图](qa_renders/archer/IMG_C.png) · [回读数据](audit/archer.json)

### farmer · HUMAN_FOOT

- ../../../../美术资源/美术资产/单位/联盟/农民/方块人_农民.glb
- [0.88469, 1.62, 0.72022] · 5918 tris · 26 bones
- 原动作 attack, carry_gold, carry_gold_idle, carry_wood, death, hurt, idle, idle_scratch, idle_stretch, walk。合并后需覆盖 attack, carry_gold, carry_gold_idle, carry_wood, death, hurt, idle, idle_scratch, idle_stretch, walk
- 材质 主体, 麻布, 麻布暗, 金, team, team_trim
- F11 镐头低，F32 躯干蜷成坐姿。加宽工具肩部剪影，重做背倒。
- [新版压力图](qa_renders/farmer/IMG_C.png) · [回读数据](audit/farmer.json)

### swordsman · HUMAN_FOOT

- ../../../../美术资源/美术资产/单位/联盟/剑士/剑士.glb
- [1.23106, 2.57105, 0.55474] · 26714 tris · 23 bones
- 原动作 无。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 cloth, cloth_dark, dark, earth, earth_dark, gold, iron, skin, steel, steel_dark, team, team_trim, wood_dark, wood_warm
- 无动作，静态长腿直立，头小。保留身高轮廓，补动作。
- [新版压力图](qa_renders/swordsman/IMG_C.png) · [回读数据](audit/swordsman.json)

### spellbreaker · HUMAN_FOOT

- ../../../../美术资源/美术资产/单位/联盟/破法者/破法者.glb
- [1.35162, 1.798, 0.68006] · 22978 tris · 26 bones
- 原动作 attack, cast, death, hurt, idle, idle_alt, walk。合并后需覆盖 attack, cast, death, hurt, idle, idle_alt, walk
- 材质 布, 钢, 银, team_trim, 钢暗, team, 辉
- F22 十字刃离手，F31 仍悬在盾旁。改为握持旋刃。
- [新版压力图](qa_renders/spellbreaker/IMG_C.png) · [回读数据](audit/spellbreaker.json)

## Wave 2

### knight · CAVALRY

- ../../../../美术资源/美术资产/单位/联盟/骑士/骑士.glb
- [1.03793, 2.82, 1.99935] · 23202 tris · 41 bones
- 原动作 attack, dash, death, hurt, idle, walk。合并后需覆盖 attack, dash, death, hurt, idle, walk, guard_raise, guard_idle, guard_lower
- 材质 钢暗, 甲, team_trim, 钢, 皮革暗, 皮革, team, 甲暗, 马体, 蹄
- F22 枪尾与马鞍侧影相交，F78 马仍立着，骑手落在马头下。分轨联动倒地。
- [新版压力图](qa_renders/knight/IMG_C.png) · [回读数据](audit/knight.json)

## Wave 3

### musketeer · NON_HUMAN

- ../../../../美术资源/美术资产/单位/联盟/矮人火枪手/方块人_矮人火枪手.glb
- [0.8118, 1.41783, 0.6764] · 8992 tris · 25 bones
- 原动作 attack, death, hurt, idle, idle_alt, reload, walk。合并后需覆盖 attack, death, hurt, idle, idle_alt, reload, walk
- 材质 主体, team, team_trim
- F19 火枪近乎抵脸，双手距离短。加前托与开火后坐。
- [新版压力图](qa_renders/musketeer/IMG_C.png) · [回读数据](audit/musketeer.json)

### golem · NON_HUMAN

- ../../../../美术资源/美术资产/单位/联盟/魔金傀儡/魔金傀儡.glb
- [2.65, 4.304, 1.22128] · 25424 tris · 26 bones
- 原动作 attack, attack_alt, dash, death, hurt, idle, walk。合并后需覆盖 attack, attack_alt, dash, death, hurt, idle, walk
- 材质 铁, 金暗, 金, team_trim, team, 辉
- F19 拳臂拉直，F54 拳仍举在头顶。重做胸肩旋转和落地。
- [新版压力图](qa_renders/golem/IMG_C.png) · [回读数据](audit/golem.json)

### blackiron · HUMAN_FOOT

- ../../../../美术资源/美术资产/敌人/黑铁/模型/黑铁战士.glb
- [1.23179, 1.6815, 0.62826] · 2988 tris · 25 bones
- 原动作 walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack。合并后需覆盖 walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack
- 材质 主体, team, team_trim, 自发光
- F12 长斧与盾沿重叠，F33 盾斧压在身体上。重排外侧挥击。
- [新版压力图](qa_renders/blackiron/IMG_C.png) · [回读数据](audit/blackiron.json)

### gnoll · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人战士.glb
- [1.2578, 1.96, 1.28204] · 3120 tris · 26 bones
- 原动作 walk, roar, idle, hurt, death, attack。合并后需覆盖 walk, roar, idle, hurt, death, attack
- 材质 主体, team, team_trim, 自发光
- F23 刀被手盾遮住，F85 屈腿悬在躯干前。加强鬃毛和肩部色差。
- [新版压力图](qa_renders/gnoll/IMG_C.png) · [回读数据](audit/gnoll.json)

### gnoll_scout · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人斥候.glb
- [1.14455, 1.76, 1.16157] · 3078 tris · 27 bones
- 原动作 walk, idle, hurt, death, attack。合并后需覆盖 walk, idle, hurt, death, attack
- 材质 主体, team, team_trim, 自发光
- F20 匕首贴吻部投影，F63 匕首向地。外移双刃。
- [新版压力图](qa_renders/gnoll_scout/IMG_C.png) · [回读数据](audit/gnoll_scout.json)

### gnoll_chief · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人酋长.glb
- [1.3605, 2.31258, 1.69776] · 3712 tris · 26 bones
- 原动作 walk, roar, idle, hurt, death, attack。合并后需覆盖 walk, roar, idle, hurt, death, attack
- 材质 主体, team, team_trim, 自发光
- F23 长柄斧与前腿相叠，F85 旗杆贴身。旗与斧分侧。
- [新版压力图](qa_renders/gnoll_chief/IMG_C.png) · [回读数据](audit/gnoll_chief.json)

### gnoll_sentinel · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人哨兵.glb
- [1.24612, 2.60144, 1.36881] · 2900 tris · 26 bones
- 原动作 walk, roar, idle, hurt, death, attack。合并后需覆盖 walk, roar, idle, hurt, death, attack
- 材质 主体, team, team_trim, 自发光
- F23 枪尾越过背部轮廓，F32 斜跨胸前。改外侧短矛。
- [新版压力图](qa_renders/gnoll_sentinel/IMG_C.png) · [回读数据](audit/gnoll_sentinel.json)

### gnoll_raider · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人掠夺者.glb
- [1.39376, 2.06, 1.59773] · 3222 tris · 26 bones
- 原动作 walk, roar, idle, hurt, death, attack。合并后需覆盖 walk, roar, idle, hurt, death, attack
- 材质 主体, team, team_trim, 自发光
- F23 大刀贴膝，F32 横遮腰带。下劈留出外侧间隙。
- [新版压力图](qa_renders/gnoll_raider/IMG_C.png) · [回读数据](audit/gnoll_raider.json)

### gnoll_shaman · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人萨满.glb
- [1.18274, 2.22839, 1.17859] · 2946 tris · 26 bones
- 原动作 walk, roar, idle, hurt, death, attack。合并后需覆盖 walk, roar, idle, hurt, death, attack, cast
- 材质 主体, team, team_trim, 自发光
- F23 与哨兵同一低扫，杖端低于膝。改举杖施法。
- [新版压力图](qa_renders/gnoll_shaman/IMG_C.png) · [回读数据](audit/gnoll_shaman.json)

### slime_boss · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/史莱姆/模型/史莱姆老大.glb
- [2.45, 2.0891, 2.45009] · 1316 tris · 3 bones
- 原动作 idle, walk, attack, hurt, death。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 主体, 主体_透明, 自发光
- F30 冠饰与眼部悬在扁平胶体上方。整组随胶体压扁。
- [新版压力图](qa_renders/slime_boss/IMG_C.png) · [回读数据](audit/slime_boss.json)

### slime · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/史莱姆/模型/小型史莱姆_水.glb
- [0.88, 0.75968, 0.88] · 598 tris · 3 bones
- 原动作 idle, walk, attack, hurt, death。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 主体, 主体_透明, 自发光
- 水体高光与眼白相连，F14 转身后看不到攻击朝向。F30 像薄片。改用分层切面、正向弹跳和有厚度的残胶。
- [新版压力图](qa_renders/slime/IMG_C.png) · [回读数据](audit/slime.json)

### slime_small_leaf · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/史莱姆/模型/小型史莱姆_树叶.glb
- [0.88, 0.74435, 0.90024] · 546 tris · 3 bones
- 原动作 idle, walk, attack, hurt, death。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 主体, 主体_透明, 自发光
- 树叶外形像叠箱，F14 上下层轮廓僵硬。F30 像薄片。改用分层切面、正向弹跳和有厚度的残胶。
- [新版压力图](qa_renders/slime_small_leaf/IMG_C.png) · [回读数据](audit/slime_small_leaf.json)

### slime_small_rock · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/史莱姆/模型/小型史莱姆_岩石.glb
- [0.90402, 0.785, 0.90402] · 392 tris · 3 bones
- 原动作 idle, walk, attack, hurt, death。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 主体, 主体_透明, 自发光
- 岩块橙斑干扰面部，F14 面部转出视线。F30 像薄片。改用分层切面、正向弹跳和有厚度的残胶。
- [新版压力图](qa_renders/slime_small_rock/IMG_C.png) · [回读数据](audit/slime_small_rock.json)

### slime_medium_water · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/史莱姆/模型/中型史莱姆_水.glb
- [1.32, 1.13952, 1.32] · 942 tris · 3 bones
- 原动作 idle, walk, attack, hurt, death。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 主体, 主体_透明, 自发光
- 水体高光与眼白相连，F14 转身后看不到攻击朝向。F30 像薄片。改用分层切面、正向弹跳和有厚度的残胶。
- [新版压力图](qa_renders/slime_medium_water/IMG_C.png) · [回读数据](audit/slime_medium_water.json)

### slime_medium_leaf · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/史莱姆/模型/中型史莱姆_树叶.glb
- [1.32, 1.15327, 1.35036] · 714 tris · 3 bones
- 原动作 idle, walk, attack, hurt, death。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 主体, 主体_透明, 自发光
- 树叶外形像叠箱，F14 上下层轮廓僵硬。F30 像薄片。改用分层切面、正向弹跳和有厚度的残胶。
- [新版压力图](qa_renders/slime_medium_leaf/IMG_C.png) · [回读数据](audit/slime_medium_leaf.json)

### slime_medium_rock · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/史莱姆/模型/中型史莱姆_岩石.glb
- [1.35604, 1.17215, 1.35604] · 528 tris · 3 bones
- 原动作 idle, walk, attack, hurt, death。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 主体, 主体_透明, 自发光
- 岩块橙斑干扰面部，F14 面部转出视线。F30 像薄片。改用分层切面、正向弹跳和有厚度的残胶。
- [新版压力图](qa_renders/slime_medium_rock/IMG_C.png) · [回读数据](audit/slime_medium_rock.json)

### slime_large_water · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/史莱姆/模型/大型史莱姆_水.glb
- [1.88, 1.57934, 1.88] · 1334 tris · 3 bones
- 原动作 idle, walk, attack, hurt, death。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 主体, 主体_透明, 自发光
- 水体高光与眼白相连，F14 转身后看不到攻击朝向。F30 像薄片。改用分层切面、正向弹跳和有厚度的残胶。
- [新版压力图](qa_renders/slime_large_water/IMG_C.png) · [回读数据](audit/slime_large_water.json)

### slime_large_leaf · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/史莱姆/模型/大型史莱姆_树叶.glb
- [1.88, 1.6498, 1.9179] · 1078 tris · 3 bones
- 原动作 idle, walk, attack, hurt, death。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 主体, 主体_透明, 自发光
- 树叶外形像叠箱，F14 上下层轮廓僵硬。F30 像薄片。改用分层切面、正向弹跳和有厚度的残胶。
- [新版压力图](qa_renders/slime_large_leaf/IMG_C.png) · [回读数据](audit/slime_large_leaf.json)

### slime_large_rock · NON_HUMAN

- ../../../../美术资源/美术资产/敌人/史莱姆/模型/大型史莱姆_岩石.glb
- [1.92858, 1.64388, 1.92858] · 808 tris · 3 bones
- 原动作 idle, walk, attack, hurt, death。合并后需覆盖 idle, walk, attack, hurt, death
- 材质 主体, 主体_透明, 自发光
- 岩块橙斑干扰面部，F14 面部转出视线。F30 像薄片。改用分层切面、正向弹跳和有厚度的残胶。
- [新版压力图](qa_renders/slime_large_rock/IMG_C.png) · [回读数据](audit/slime_large_rock.json)

## 全部文件（含重复版本与附件）

|角色或用途|文件|XYZ|面|骨|动作|材质|
|---|---|---|---|---|---|---|
|militia|../../../../美术资源/美术资产/玩家/联盟/模型/民兵.glb|[1.1977, 1.7195, 0.61748]|2228|25|walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack|主体, team, team_trim|
|spearman|../../../../美术资源/美术资产/玩家/联盟/模型/长枪兵.glb|[1.29779, 2.27144, 0.50561]|3136|25|walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack|主体, team, team_trim|
|slime_medium_rock|../../../../美术资源/美术资产/敌人/史莱姆/模型/中型史莱姆_岩石.glb|[1.35604, 1.17215, 1.35604]|528|3|idle, walk, attack, hurt, death|主体, 主体_透明, 自发光|
|slime_medium_leaf|../../../../美术资源/美术资产/敌人/史莱姆/模型/中型史莱姆_树叶.glb|[1.32, 1.15327, 1.35036]|714|3|idle, walk, attack, hurt, death|主体, 主体_透明, 自发光|
|slime_medium_water|../../../../美术资源/美术资产/敌人/史莱姆/模型/中型史莱姆_水.glb|[1.32, 1.13952, 1.32]|942|3|idle, walk, attack, hurt, death|主体, 主体_透明, 自发光|
|slime_boss|../../../../美术资源/美术资产/敌人/史莱姆/模型/史莱姆老大.glb|[2.45, 2.0891, 2.45009]|1316|3|idle, walk, attack, hurt, death|主体, 主体_透明, 自发光|
|slime_large_rock|../../../../美术资源/美术资产/敌人/史莱姆/模型/大型史莱姆_岩石.glb|[1.92858, 1.64388, 1.92858]|808|3|idle, walk, attack, hurt, death|主体, 主体_透明, 自发光|
|slime_large_leaf|../../../../美术资源/美术资产/敌人/史莱姆/模型/大型史莱姆_树叶.glb|[1.88, 1.6498, 1.9179]|1078|3|idle, walk, attack, hurt, death|主体, 主体_透明, 自发光|
|slime_large_water|../../../../美术资源/美术资产/敌人/史莱姆/模型/大型史莱姆_水.glb|[1.88, 1.57934, 1.88]|1334|3|idle, walk, attack, hurt, death|主体, 主体_透明, 自发光|
|slime_small_rock|../../../../美术资源/美术资产/敌人/史莱姆/模型/小型史莱姆_岩石.glb|[0.90402, 0.785, 0.90402]|392|3|idle, walk, attack, hurt, death|主体, 主体_透明, 自发光|
|slime_small_leaf|../../../../美术资源/美术资产/敌人/史莱姆/模型/小型史莱姆_树叶.glb|[0.88, 0.74435, 0.90024]|546|3|idle, walk, attack, hurt, death|主体, 主体_透明, 自发光|
|slime|../../../../美术资源/美术资产/敌人/史莱姆/模型/小型史莱姆_水.glb|[0.88, 0.75968, 0.88]|598|3|idle, walk, attack, hurt, death|主体, 主体_透明, 自发光|
|gnoll_sentinel|../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人哨兵.glb|[1.24612, 2.60144, 1.36881]|2900|26|walk, roar, idle, hurt, death, attack|主体, team, team_trim, 自发光|
|gnoll|../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人战士.glb|[1.2578, 1.96, 1.28204]|3120|26|walk, roar, idle, hurt, death, attack|主体, team, team_trim, 自发光|
|gnoll_raider|../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人掠夺者.glb|[1.39376, 2.06, 1.59773]|3222|26|walk, roar, idle, hurt, death, attack|主体, team, team_trim, 自发光|
|gnoll_scout|../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人斥候.glb|[1.14455, 1.76, 1.16157]|3078|27|walk, idle, hurt, death, attack|主体, team, team_trim, 自发光|
|gnoll_shaman|../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人萨满.glb|[1.18274, 2.22839, 1.17859]|2946|26|walk, roar, idle, hurt, death, attack|主体, team, team_trim, 自发光|
|gnoll_chief|../../../../美术资源/美术资产/敌人/豺狼人/模型/豺狼人酋长.glb|[1.3605, 2.31258, 1.69776]|3712|26|walk, roar, idle, hurt, death, attack|主体, team, team_trim, 自发光|
|blackiron|../../../../美术资源/美术资产/敌人/黑铁/模型/黑铁战士.glb|[1.23179, 1.6815, 0.62826]|2988|25|walk, idle, hurt, guard_walk, guard_raise, guard_lower, guard_idle, guard_hurt, guard_death, guard_attack, death, attack|主体, team, team_trim, 自发光|
|拆件|../../../../美术资源/美术资产/单位/失落/武器/匕首.glb|[0.1164, 0.33519, 0.27964]|156|0||主体|
|拆件|../../../../美术资源/美术资产/单位/失落/武器/流星锤.glb|[0.41084, 0.79282, 0.68533]|412|0||主体|
|gnoll|../../../../美术资源/美术资产/单位/失落/豺狼人战士/豺狼人战士.glb|[1.44194, 2.11383, 1.39139]|17352|26|attack, death, hurt, idle, roar, walk|皮肤, 皮肤暗, 皮肤亮, 皮革, 皮革暗, 骨, team_trim, team, 锈铁, 刃|
|LOD|../../../../美术资源/美术资产/单位/失落/豺狼人战士/豺狼人战士_低模.glb|[1.46634, 2.11699, 1.41729]|7786|26|attack, death, hurt, idle, roar, walk|皮肤, 皮肤暗, 皮肤亮, 皮革, 皮革暗, 骨, team_trim, team, 锈铁, 刃|
|gnoll_scout|../../../../美术资源/美术资产/单位/失落/豺狼人斥候/豺狼人斥候.glb|[1.1406, 1.834, 1.24261]|17872|27|attack, death, hurt, idle, walk|皮肤, 皮肤暗, 皮肤亮, 皮革, 皮革暗, 骨, team_trim, 布, team, 布暗, 锈铁, 刃|
|LOD|../../../../美术资源/美术资产/单位/失落/豺狼人斥候/豺狼人斥候_低模.glb|[1.14805, 1.83485, 1.26885]|9008|27|attack, death, hurt, idle, walk|皮肤, 皮肤暗, 皮肤亮, 皮革, 皮革暗, 骨, team_trim, 布, team, 布暗, 锈铁, 刃|
|gnoll_shaman|../../../../美术资源/美术资产/单位/失落/豺狼人萨满/豺狼人萨满.glb|[1.02404, 2.014, 1.28513]|16954|28|attack, cast, death, hurt, idle, walk|皮肤, 皮肤暗, 皮肤亮, 皮革, 皮革暗, 骨, team, team_trim, 辉|
|LOD|../../../../美术资源/美术资产/单位/失落/豺狼人萨满/豺狼人萨满_低模.glb|[1.039, 2.01644, 1.31066]|6862|28|attack, cast, death, hurt, idle, walk|皮肤, 皮肤暗, 皮肤亮, 皮革, 皮革暗, 骨, team, team_trim, 辉|
|拆件|../../../../美术资源/美术资产/单位/失落/豺狼人萨满/豺狼人萨满_巫杖.glb|[0.1589, 1.89077, 0.1412]|2536|3||皮革暗, 骨, 皮革, team, 辉|
|拆件|../../../../美术资源/美术资产/单位/联盟/农民/农民_金袋.glb|[0.214, 0.37492, 0.56545]|842|1||麻布, 麻布暗, 金, team|
|farmer|../../../../美术资源/美术资产/单位/联盟/农民/方块人_农民.glb|[0.88469, 1.62, 0.72022]|5918|26|attack, carry_gold, carry_gold_idle, carry_wood, death, hurt, idle, idle_scratch, idle_stretch, walk|主体, 麻布, 麻布暗, 金, team, team_trim|
|swordsman|../../../../美术资源/美术资产/单位/联盟/剑士/剑士.glb|[1.23106, 2.57105, 0.55474]|26714|23||cloth, cloth_dark, dark, earth, earth_dark, gold, iron, skin, steel, steel_dark, team, team_trim, wood_dark, wood_warm|
|LOD|../../../../美术资源/美术资产/单位/联盟/剑士/剑士_低模.glb|[1.23106, 2.57105, 0.5543]|10290|23||cloth, cloth_dark, dark, earth, earth_dark, gold, iron, skin, steel, steel_dark, team, team_trim, wood_dark, wood_warm|
|LOD|../../../../美术资源/美术资产/单位/联盟/剑士/剑士_手游_中.glb|[1.23369, 2.572, 0.55619]|3578|23||team, team_trim, 主体|
|LOD|../../../../美术资源/美术资产/单位/联盟/剑士/剑士_手游_近.glb|[1.23106, 2.57105, 0.5543]|10290|23||team, team_trim, 主体|
|LOD|../../../../美术资源/美术资产/单位/联盟/剑士/剑士_手游_远.glb|[1.23369, 2.572, 0.55619]|2562|23||team, team_trim, 主体|
|archer|../../../../美术资源/美术资产/单位/联盟/弓箭手/弓箭手.glb|[1.034, 1.82, 0.585]|6576|26|attack, cast, death, hurt, idle, walk|主体, team, team_trim|
|LOD|../../../../美术资源/美术资产/单位/联盟/弓箭手/弓箭手_手游_中.glb|[1.034, 1.82, 0.585]|2868|26|attack, cast, death, hurt, idle, walk|主体, team, team_trim|
|LOD|../../../../美术资源/美术资产/单位/联盟/弓箭手/弓箭手_手游_近.glb|[1.034, 1.82, 0.585]|6576|26|attack, cast, death, hurt, idle, walk|主体, team, team_trim|
|LOD|../../../../美术资源/美术资产/单位/联盟/弓箭手/弓箭手_手游_远.glb|[1.034, 1.82, 0.584]|2196|26|attack, cast, death, hurt, idle, walk|主体, team, team_trim|
|crossbowman|../../../../美术资源/美术资产/单位/联盟/弩兵/方块人_弩兵.glb|[0.77996, 1.72, 0.85098]|4508|24|death, hurt, idle, idle_b, reload, shoot, walk|主体, team, team_trim|
|musketeer|../../../../美术资源/美术资产/单位/联盟/矮人火枪手/方块人_矮人火枪手.glb|[0.8118, 1.41783, 0.6764]|8992|25|attack, death, hurt, idle, idle_alt, reload, walk|主体, team, team_trim|
|LOD|../../../../美术资源/美术资产/单位/联盟/矮人火枪手/方块人_矮人火枪手_低模.glb|[0.81562, 1.41859, 0.67894]|2824|25|attack, death, hurt, idle, idle_alt, reload, walk|主体, team, team_trim|
|拆件|../../../../美术资源/美术资产/单位/联盟/矮人火枪手/方块人_矮人火枪手_武器.glb|[0.13327, 1.04523, 0.45824]|1520|2||主体, team|
|拆件|../../../../美术资源/美术资产/单位/联盟/矮人火枪手/方块人_矮人火枪手_身体.glb|[0.8118, 1.393, 0.561]|7472|25|attack, death, hurt, idle, idle_alt, reload, walk|主体, team, team_trim|
|spellbreaker|../../../../美术资源/美术资产/单位/联盟/破法者/破法者.glb|[1.35162, 1.798, 0.68006]|22978|26|attack, cast, death, hurt, idle, idle_alt, walk|布, 钢, 银, team_trim, 钢暗, team, 辉|
|LOD|../../../../美术资源/美术资产/单位/联盟/破法者/破法者_低模.glb|[1.35171, 1.798, 0.68426]|9476|26|attack, cast, death, hurt, idle, idle_alt, walk|布, 钢, 银, team_trim, 钢暗, team, 辉|
|拆件|../../../../美术资源/美术资产/单位/联盟/破法者/破法者_十字利刃.glb|[0.68958, 0.68958, 0.185]|1268|1||钢, team_trim, 辉, 银, 布|
|拆件|../../../../美术资源/美术资产/单位/联盟/破法者/破法者_身体.glb|[1.01303, 1.798, 0.52674]|16746|26|attack, cast, death, hurt, idle, idle_alt, walk|布, 钢, 银, team_trim, 钢暗, team, 辉|
|拆件|../../../../美术资源/美术资产/单位/联盟/破法者/破法者_长面盾.glb|[0.40845, 0.98835, 0.27561]|4668|1||钢, team_trim, team, 银, 辉, 布|
|infantry|../../../../美术资源/美术资产/单位/联盟/联盟步兵/方块人_联盟步兵.glb|[1.16499, 1.755, 0.62711]|3356|25|attack, death, guard_attack, guard_death, guard_hurt, guard_idle, guard_lower, guard_raise, guard_walk, hurt, idle, walk|主体, team, team_trim|
|spearman|../../../../美术资源/美术资产/单位/联盟/长枪兵/长枪兵.glb|[1.034, 2.256, 0.487]|6144|24|attack, cast, death, hurt, idle, walk|主体, team, team_trim|
|LOD|../../../../美术资源/美术资产/单位/联盟/长枪兵/长枪兵_手游_中.glb|[1.034, 2.256, 0.487]|2436|24|attack, cast, death, hurt, idle, walk|主体, team, team_trim|
|LOD|../../../../美术资源/美术资产/单位/联盟/长枪兵/长枪兵_手游_近.glb|[1.034, 2.256, 0.487]|6144|24|attack, cast, death, hurt, idle, walk|主体, team, team_trim|
|LOD|../../../../美术资源/美术资产/单位/联盟/长枪兵/长枪兵_手游_远.glb|[1.034, 2.2525, 0.4]|1512|24|attack, cast, death, hurt, idle, walk|主体, team|
|knight|../../../../美术资源/美术资产/单位/联盟/骑士/骑士.glb|[1.03793, 2.82, 1.99935]|23202|41|attack, dash, death, hurt, idle, walk|钢暗, 甲, team_trim, 钢, 皮革暗, 皮革, team, 甲暗, 马体, 蹄|
|LOD|../../../../美术资源/美术资产/单位/联盟/骑士/骑士_低模.glb|[1.04146, 2.82, 2.00318]|9848|41|attack, dash, death, hurt, idle, walk|钢暗, 甲, team_trim, 钢, 皮革暗, 皮革, team, 甲暗, 马体, 蹄|
|拆件|../../../../美术资源/美术资产/单位/联盟/骑士/骑士_骑枪.glb|[0.24485, 1.84758, 1.02892]|512|41||皮革暗, 钢, 钢暗, 甲, team_trim, 皮革, team|
|golem|../../../../美术资源/美术资产/单位/联盟/魔金傀儡/魔金傀儡.glb|[2.65, 4.304, 1.22128]|25424|26|attack, attack_alt, dash, death, hurt, idle, walk|铁, 金暗, 金, team_trim, team, 辉|
|LOD|../../../../美术资源/美术资产/单位/联盟/魔金傀儡/魔金傀儡_低模.glb|[2.65, 4.304, 1.22178]|8968|26|attack, attack_alt, dash, death, hurt, idle, walk|铁, 金暗, 金, team_trim, team, 辉|
|拆件|../../../../美术资源/美术资产/单位/联盟/魔金傀儡/魔金傀儡_身体.glb|[2.65, 4.304, 1.22128]|23976|26|attack, attack_alt, dash, death, hurt, idle, walk|铁, 金暗, 金, team_trim, team, 辉|