# Reforge 05 | 预检 · 2026-12-30
../测试一/工具与脚本/studio/wi_art03_stage.py 与 wi_art03_compose.py，Reforge04/legacy_review.py 确证兵营同框用件为手游近而非名叫 ART03 的兵营。下表原始 XYZ 尺寸，Y 向上，静态 POSITION 包围盒，非动作范围。兵营主体宽11.08、深14.73（含院），高11.6。平顶四周垛口，蓝金檐带，右角哨楼、中央拱门、双层木构和武器前院。按主体顶点高程簇，台面0.40至檐7.06，垛顶9.08，墙:屋冠=6.66:2.02≈3.30，角塔另计；非斜屋面。
旧 ../测试一/敌人/史莱姆/模型 与现单位/史莱姆/同名文件夹；现单位惯例 名.glb + 名_图标.png，05 同时给名.png。旧塔属建筑/联盟，未发现豺狼人石塔或黑铁之塔固守先例；新约定单位/{联盟,豺狼人,黑铁}/名，-Z，Root + Muzzle，四轨 idle attack hurt death，非宣称旧游戏要求。史莱姆实际三元素×三体型另有老大，取小型作直系母本。下附线性 RGBA、金属粗糙、alphaMode 缺省 OPAQUE，未设置透射不能当透明胶。
道具：旧库按单件、材质分散，无统一身份。Oak/Fir 各1，草花补组合，木料道具补型；R01A 单石三件已成组，需共享材质，碎石仅两种。按下列底高核埋裙，非 -0.35 至 -0.15 的自然件须补。
文件 | XYZ m | Y底 | 三角 | 网格/材质/皮肤 | 动作及挂点
---|---|---|---|---|---
../测试一/assets/建筑/联盟/兵营/_历史版本/兵营_手游_近.glb | [11.08, 11.6, 14.73] | 0.0000 | 17440 | 4/4/0 | 
../测试一/assets/建筑/联盟/民兵营/_历史版本/民兵营_ART03.glb | [14.47397, 5.28, 12] | 0.0000 | 18265 | 4/4/0 | 
../测试一/assets/建筑/联盟/礼拜堂/_历史版本/礼拜堂_ART03.glb | [13.6, 15.1, 13.4] | 0.0000 | 19194 | 4/4/0 | 
../测试一/assets/建筑/联盟/骑士营/_历史版本/骑士营_ART03.glb | [15.2, 10.03439, 12.2] | 0.0000 | 20617 | 4/4/0 | 
../测试一/assets/建筑/联盟/哨塔/哨塔.glb | [4.1425, 8.10495, 3.7] | 0.0000 | 5028 | 3/3/0 | 
../测试一/assets/建筑/联盟/箭塔/箭塔.glb | [7.08, 17.46, 7.02577] | 0.0000 | 7140 | 4/4/0 | 
Reforge04/建筑/联盟/哨塔/哨塔.glb | [5.53228, 7.205, 5.33255] | -0.2000 | 6824 | 1/10/0 | 
Reforge04/建筑/联盟/箭塔/箭塔.glb | [4.01, 6.65, 4.625] | -0.2000 | 7528 | 1/5/0 | 
delivery/war_island_rise/units_reforge_04/单位/史莱姆/中型史莱姆_岩石/中型史莱姆_岩石.glb | [1.35604, 1.17215, 1.35604] | -0.0000 | 1500 | 1/5/1 | idle,walk,attack,hurt,death
delivery/war_island_rise/units_reforge_04/单位/史莱姆/中型史莱姆_树叶/中型史莱姆_树叶.glb | [1.32, 1.15327, 1.35036] | -0.0000 | 1356 | 1/4/1 | idle,walk,attack,hurt,death
delivery/war_island_rise/units_reforge_04/单位/史莱姆/中型史莱姆_水/中型史莱姆_水.glb | [1.32, 1.13952, 1.32] | -0.0000 | 1320 | 1/4/1 | idle,walk,attack,hurt,death
delivery/war_island_rise/units_reforge_04/单位/史莱姆/史莱姆老大/史莱姆老大.glb | [2.45, 2.0891, 2.45009] | -0.0000 | 1568 | 1/5/1 | idle,walk,attack,hurt,death
delivery/war_island_rise/units_reforge_04/单位/史莱姆/大型史莱姆_岩石/大型史莱姆_岩石.glb | [1.92858, 1.64388, 1.92858] | -0.0000 | 1708 | 1/5/1 | idle,walk,attack,hurt,death
delivery/war_island_rise/units_reforge_04/单位/史莱姆/大型史莱姆_树叶/大型史莱姆_树叶.glb | [1.88, 1.6498, 1.9179] | -0.0000 | 1468 | 1/4/1 | idle,walk,attack,hurt,death
delivery/war_island_rise/units_reforge_04/单位/史莱姆/大型史莱姆_水/大型史莱姆_水.glb | [1.88, 1.57934, 1.88] | -0.0000 | 1408 | 1/4/1 | idle,walk,attack,hurt,death
delivery/war_island_rise/units_reforge_04/单位/史莱姆/小型史莱姆_岩石/小型史莱姆_岩石.glb | [0.90402, 0.785, 0.90402] | -0.0000 | 1292 | 1/5/1 | idle,walk,attack,hurt,death
delivery/war_island_rise/units_reforge_04/单位/史莱姆/小型史莱姆_树叶/小型史莱姆_树叶.glb | [0.88, 0.74435, 0.90024] | -0.0000 | 1244 | 1/4/1 | idle,walk,attack,hurt,death
delivery/war_island_rise/units_reforge_04/单位/史莱姆/小型史莱姆_水/小型史莱姆_水.glb | [0.88, 0.75968, 0.88] | -0.0000 | 1232 | 1/4/1 | idle,walk,attack,hurt,death
Reforge04/C/Props/Cask.glb | [0.80172, 1.005, 0.80172] | -0.0350 | 264 | 1/1/0 | 
Reforge04/C/Props/Chip.glb | [0.83045, 0.47207, 0.75089] | -0.0921 | 72 | 1/1/0 | 
Reforge04/C/Props/Clover.glb | [0.33055, 0.116, 0.24658] | -0.0090 | 63 | 1/1/0 | 
Reforge04/C/Props/FallenAlder.glb | [3.24473, 0.88376, 0.85341] | -0.0450 | 240 | 1/1/0 | 
Reforge04/C/Props/Fan.glb | [0.33876, 0.15371, 0.30991] | -0.0090 | 50 | 1/1/0 | 
Reforge04/C/Props/Fence.glb | [3.44134, 1.56641, 0.34138] | -0.2037 | 240 | 1/1/0 | 
Reforge04/C/Props/Fir.glb | [4.02332, 6.95, 3.42608] | 0.0000 | 6210 | 1/2/0 | 
Reforge04/C/Props/Flake.glb | [0.81861, 0.29167, 0.56357] | -0.0617 | 44 | 1/1/0 | 
Reforge04/C/Props/Hazel.glb | [1.27834, 0.77072, 1.10976] | -0.0150 | 432 | 1/1/0 | 
Reforge04/C/Props/Milestone.glb | [0.88642, 1.1, 0.93204] | -0.1200 | 48 | 1/1/0 | 
Reforge04/C/Props/Oak.glb | [5.35702, 6.18, 5.30839] | 0.0000 | 8540 | 1/2/0 | 
Reforge04/C/Props/Oat.glb | [0.30108, 0.521, 0.29919] | -0.0090 | 171 | 1/1/0 | 
Reforge04/C/Props/Pennon.glb | [1.33, 3.35, 0.25051] | -0.2000 | 208 | 1/1/0 | 
Reforge04/C/Props/ProvisionBox.glb | [1.02, 0.98253, 1.11011] | -0.0400 | 192 | 1/1/0 | 
Reforge04/C/Props/ROCK_A.glb | [2.84818, 1.02395, 1.93508] | -0.1939 | 188 | 1/1/0 | 
Reforge04/C/Props/ROCK_B.glb | [2.4702, 2.69029, 2.15257] | -0.3103 | 300 | 1/1/0 | 
Reforge04/C/Props/ROCK_C.glb | [2.72403, 1.5913, 1.90946] | -0.2313 | 200 | 1/1/0 | 
Reforge04/C/Props/Rush.glb | [0.24673, 0.18779, 0.2098] | -0.0090 | 65 | 1/1/0 | 
Reforge04/C/Props/SplitFence.glb | [3.39992, 1.56192, 0.34148] | -0.2066 | 240 | 1/1/0 | 
Reforge04/C/Props/Star.glb | [0.22618, 0.201, 0.19181] | -0.0090 | 97 | 1/1/0 | 
Reforge04/C/Props/Waypost.glb | [1.49611, 1.79588, 0.57534] | -0.1829 | 128 | 1/1/0 | 
候选交付/F00C/Fir.glb | [4.02332, 6.95, 3.42608] | 0.0000 | 6210 | 1/2/0 | 
候选交付/F00C/Oak.glb | [5.35702, 6.18, 5.30839] | 0.0000 | 8540 | 1/2/0 | 
候选交付/F00C/Rock.glb | [2.76958, 1.74776, 2.11538] | -0.5378 | 1803 | 1/1/0 | 
候选交付/F00C/Shelf.glb | [3.32341, 0.98086, 2.07957] | -0.2909 | 2130 | 1/1/0 | 
候选交付/F00C/Spire.glb | [2.34839, 2.61103, 1.75116] | -0.7410 | 1788 | 1/1/0 | 
候选交付/R01A/Chip.glb | [0.83045, 0.47207, 0.75089] | -0.0921 | 72 | 1/1/0 | 
候选交付/R01A/Crown.glb | [2.84818, 2.69029, 2.15257] | -0.3103 | 804 | 5/5/0 | 
候选交付/R01A/Flake.glb | [0.81861, 0.29167, 0.56357] | -0.0617 | 44 | 1/1/0 | 
候选交付/R01A/ROCK_A.glb | [2.84818, 1.02395, 1.93508] | -0.1939 | 188 | 1/1/0 | 
候选交付/R01A/ROCK_B.glb | [2.4702, 2.69029, 2.15257] | -0.3103 | 300 | 1/1/0 | 
候选交付/R01A/ROCK_C.glb | [2.72403, 1.5913, 1.90946] | -0.2313 | 200 | 1/1/0 | 
候选交付/R01A/Shoal.glb | [2.84818, 1.5913, 1.96034] | -0.2313 | 504 | 4/4/0 | 
候选交付/R01A/Strike.glb | [2.84818, 1.5913, 1.96034] | -0.2313 | 504 | 4/4/0 | 

## 母本色补测（建模后补记）
GLB COLOR_0 线性 RGB 主色，先胶体、后 Matte 内核，显示到三位。岩石 (0.216,0.133,0.198)/(1,0.347,0.058)；树叶 (0.235,0.497,0.054)/(0.708,0.956,0.227)；水 (0.016,0.413,0.839)/(0.227,1,1)。实际为 BLEND 混合透明，非物理透射。以下为各自原始参数。
### 小型史莱姆_岩石
```json
[
 {
  "name": "team",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.0,
   "roughnessFactor": 0.7900000214576721,
   "baseColorFactor": [
    0.02955683507025242,
    0.109461709856987,
    0.3762621283531189,
    1.0
   ]
  }
 },
 {
  "name": "Matte",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.0,
   "roughnessFactor": 0.8399999737739563
  }
 },
 {
  "name": "主体_透明",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.11999999731779099,
   "roughnessFactor": 0.20999999344348907,
   "baseColorFactor": [
    1,
    1,
    1,
    0.49
   ]
  },
  "alphaMode": "BLEND",
  "doubleSided": false
 },
 {
  "name": "team_trim",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.3199999928474426,
   "roughnessFactor": 0.47999998927116394,
   "baseColorFactor": [
    0.6938717365264893,
    0.46207699179649353,
    0.10702310502529144,
    1.0
   ]
  }
 },
 {
  "name": "Forged",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.7799999713897705,
   "roughnessFactor": 0.3499999940395355
  }
 }
]
```
### 小型史莱姆_树叶
```json
[
 {
  "name": "team",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.0,
   "roughnessFactor": 0.7900000214576721,
   "baseColorFactor": [
    0.02955683507025242,
    0.109461709856987,
    0.3762621283531189,
    1.0
   ]
  }
 },
 {
  "name": "Matte",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.0,
   "roughnessFactor": 0.8399999737739563
  }
 },
 {
  "name": "主体_透明",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.11999999731779099,
   "roughnessFactor": 0.20999999344348907,
   "baseColorFactor": [
    1,
    1,
    1,
    0.49
   ]
  },
  "alphaMode": "BLEND",
  "doubleSided": false
 },
 {
  "name": "team_trim",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.3199999928474426,
   "roughnessFactor": 0.47999998927116394,
   "baseColorFactor": [
    0.6938717365264893,
    0.46207699179649353,
    0.10702310502529144,
    1.0
   ]
  }
 }
]
```
### 小型史莱姆_水
```json
[
 {
  "name": "team",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.0,
   "roughnessFactor": 0.7900000214576721,
   "baseColorFactor": [
    0.02955683507025242,
    0.109461709856987,
    0.3762621283531189,
    1.0
   ]
  }
 },
 {
  "name": "Matte",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.0,
   "roughnessFactor": 0.8399999737739563
  }
 },
 {
  "name": "主体_透明",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.11999999731779099,
   "roughnessFactor": 0.20999999344348907,
   "baseColorFactor": [
    1,
    1,
    1,
    0.49
   ]
  },
  "alphaMode": "BLEND",
  "doubleSided": false
 },
 {
  "name": "team_trim",
  "pbrMetallicRoughness": {
   "metallicFactor": 0.3199999928474426,
   "roughnessFactor": 0.47999998927116394,
   "baseColorFactor": [
    0.6938717365264893,
    0.46207699179649353,
    0.10702310502529144,
    1.0
   ]
  }
 }
]
```