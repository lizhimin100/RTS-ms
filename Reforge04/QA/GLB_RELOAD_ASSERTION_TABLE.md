# 空场回读 · Blender 5.1.2

每件恢复空厂设置，导入后统计。尺寸为 Blender 世界包围盒宽/深/顶部；单位为导入首帧；TRS 指 glTF 根节点，环境不强求阵营槽。纹理检查内嵌与解码。图标阈值 alpha>12。动作朝向需结合人像与队列，面数为实测非预算批准。

文件|导入|TRS|纹理|阵营双槽|三角面|宽/深/顶部 m|骨/动作|占幅|结果
---|---|---|---|---|---|---|---|---|---
Reforge04/C/Battle_Forest_Canyon/Battle_Forest_Canyon.glb|PASS|True|14|—|673399|80.6237/72.0/14.6509|0/0|—|PASS
Reforge04/C/Battle_Forest_Canyon/modules/Flanks.glb|PASS|True|10|—|6960|73.5768/17.5384/5.3471|0/0|—|PASS
Reforge04/C/Battle_Forest_Canyon/modules/North.glb|PASS|True|12|—|553509|80.5962/18.4112/14.6509|0/0|—|PASS
Reforge04/C/Battle_Forest_Canyon/modules/South.glb|PASS|True|6|—|66850|78.5461/13.3702/0.439|0/0|—|PASS
Reforge04/C/Battle_Forest_Canyon/modules/Terrain.glb|PASS|True|2|—|46080|80.0/72.0/8.8954|0/0|—|PASS
Reforge04/C/Battle_Forest_Clearing/Battle_Forest_Clearing.glb|PASS|True|14|—|704363|80.6034/72.0/11.3588|0/0|—|PASS
Reforge04/C/Battle_Forest_Clearing/modules/North.glb|PASS|True|12|—|598983|80.6034/18.3425/11.3588|0/0|—|PASS
Reforge04/C/Battle_Forest_Clearing/modules/South.glb|PASS|True|6|—|59300|78.887/13.0215/0.4398|0/0|—|PASS
Reforge04/C/Battle_Forest_Clearing/modules/Terrain.glb|PASS|True|2|—|46080|80.0/72.0/3.5834|0/0|—|PASS
Reforge04/C/Battle_Forest_Trail/Battle_Forest_Trail.glb|PASS|True|12|—|671807|80.8785/72.0/11.5546|0/0|—|PASS
Reforge04/C/Battle_Forest_Trail/modules/North.glb|PASS|True|10|—|561551|80.581/17.0615/11.5546|0/0|—|PASS
Reforge04/C/Battle_Forest_Trail/modules/South.glb|PASS|True|6|—|64176|79.1583/12.5835/0.4394|0/0|—|PASS
Reforge04/C/Battle_Forest_Trail/modules/Terrain.glb|PASS|True|2|—|46080|80.0/72.0/4.0834|0/0|—|PASS
Reforge04/C/Planning_Camp/modules/Flanks.glb|PASS|True|12|—|67224|53.9957/17.2808/6.7065|0/0|—|PASS
Reforge04/C/Planning_Camp/modules/North.glb|PASS|True|12|—|447850|60.8205/20.2329/11.8051|0/0|—|PASS
Reforge04/C/Planning_Camp/modules/South.glb|PASS|True|6|—|59680|58.497/13.0816/0.4401|0/0|—|PASS
Reforge04/C/Planning_Camp/modules/Terrain.glb|PASS|True|2|—|30720|60.0/64.0/4.3767|0/0|—|PASS
Reforge04/C/Planning_Camp/Planning_Camp.glb|PASS|True|14|—|605474|60.8205/64.0/11.8051|0/0|—|PASS
Reforge04/C/Props/Cask.glb|PASS|True|0|—|264|0.8017/0.8017/0.97|0/0|—|PASS
Reforge04/C/Props/Chip.glb|PASS|True|2|—|72|0.8304/0.7509/0.38|0/0|—|PASS
Reforge04/C/Props/Clover.glb|PASS|True|0|—|63|0.3306/0.2466/0.107|0/0|—|PASS
Reforge04/C/Props/FallenAlder.glb|PASS|True|0|—|240|3.2447/0.8534/0.8388|0/0|—|PASS
Reforge04/C/Props/Fan.glb|PASS|True|0|—|50|0.3388/0.3099/0.1447|0/0|—|PASS
Reforge04/C/Props/Fence.glb|PASS|True|0|—|240|3.4413/0.3414/1.3627|0/0|—|PASS
Reforge04/C/Props/Fir.glb|PASS|True|1|—|6210|4.0233/3.4261/6.95|0/0|—|PASS
Reforge04/C/Props/Flake.glb|PASS|True|2|—|44|0.8186/0.5636/0.23|0/0|—|PASS
Reforge04/C/Props/Hazel.glb|PASS|True|0|—|432|1.2783/1.1098/0.7557|0/0|—|PASS
Reforge04/C/Props/Milestone.glb|PASS|True|0|—|48|0.8864/0.932/0.98|0/0|—|PASS
Reforge04/C/Props/Oak.glb|PASS|True|1|—|8540|5.357/5.3084/6.18|0/0|—|PASS
Reforge04/C/Props/Oat.glb|PASS|True|0|—|171|0.3011/0.2992/0.512|0/0|—|PASS
Reforge04/C/Props/Pennon.glb|PASS|True|0|—|208|1.33/0.2505/3.15|0/0|—|PASS
Reforge04/C/Props/ProvisionBox.glb|PASS|True|0|—|192|1.02/1.1101/0.9425|0/0|—|PASS
Reforge04/C/Props/ROCK_A.glb|PASS|True|2|—|188|2.8482/1.9351/0.83|0/0|—|PASS
Reforge04/C/Props/ROCK_B.glb|PASS|True|2|—|300|2.4702/2.1526/2.38|0/0|—|PASS
Reforge04/C/Props/ROCK_C.glb|PASS|True|2|—|200|2.724/1.9095/1.36|0/0|—|PASS
Reforge04/C/Props/Rush.glb|PASS|True|0|—|65|0.2467/0.2098/0.1788|0/0|—|PASS
Reforge04/C/Props/SplitFence.glb|PASS|True|0|—|240|3.3999/0.3415/1.3553|0/0|—|PASS
Reforge04/C/Props/Star.glb|PASS|True|0|—|97|0.2262/0.1918/0.192|0/0|—|PASS
Reforge04/C/Props/Waypost.glb|PASS|True|0|—|128|1.4961/0.5753/1.613|0/0|—|PASS
Reforge04/单位/联盟/弓箭手/弓箭手.glb|PASS|True|2|True|2384|0.9279/1.3361/1.7231|25/6|0.973|FAIL 25/12
Reforge04/单位/联盟/方块人_农民/方块人_农民.glb|PASS|True|2|True|2092|1.0136/0.8961/1.6208|25/10|1.0|FAIL 25/12
Reforge04/单位/联盟/方块人_弩兵/方块人_弩兵.glb|PASS|True|2|True|2716|0.9748/1.2972/1.7087|25/8|0.977|FAIL 25/12
Reforge04/单位/联盟/方块人_矮人火枪手/方块人_矮人火枪手.glb|PASS|True|2|True|2044|0.7745/1.1693/1.4209|25/7|1.0|FAIL 25/12
Reforge04/单位/联盟/方块人_联盟步兵/方块人_联盟步兵.glb|PASS|True|2|True|2898|1.3718/0.8145/1.7555|25/12|1.0|PASS
Reforge04/单位/联盟/民兵/民兵.glb|PASS|True|2|True|2078|1.1922/0.9053/1.6837|25/12|0.973|PASS
Reforge04/单位/联盟/破法者/破法者.glb|PASS|True|2|True|2948|1.6731/0.9238/1.798|25/10|0.973|FAIL 25/12
Reforge04/单位/联盟/长枪兵/长枪兵.glb|PASS|True|2|True|2468|0.9983/0.8615/2.27|25/13|1.0|FAIL 25/12
Reforge04/单位/联盟/骑士/骑士.glb|PASS|True|2|True|3136|1.2863/2.1414/2.8322|26/9|1.0|FAIL 25/12
Reforge04/单位/联盟/魔金傀儡/魔金傀儡.glb|PASS|True|2|True|3464|4.2976/2.0009/4.3013|26/10|1.0|FAIL 25/12
Reforge04/建筑/联盟/中等帐篷/中等帐篷.glb|PASS|True|0|True|9880|4.622/4.3974/3.81|0/0|0.852|PASS
Reforge04/建筑/联盟/伐木场/伐木场.glb|PASS|True|0|True|6568|5.5323/5.3326/3.945|0/0|0.852|PASS
Reforge04/建筑/联盟/兵营/兵营.glb|PASS|True|0|True|9604|5.5323/5.3326/5.205|0/0|0.852|PASS
Reforge04/建筑/联盟/农场/农场.glb|PASS|True|0|True|10912|5.5323/5.3326/3.37|0/0|0.852|PASS
Reforge04/建筑/联盟/初级帐篷/初级帐篷.glb|PASS|True|0|True|7164|3.822/3.5931/2.44|0/0|0.852|PASS
Reforge04/建筑/联盟/哨塔/哨塔.glb|PASS|True|0|True|6824|5.5323/5.3326/7.005|0/0|0.852|PASS
Reforge04/建筑/联盟/城镇大厅/城镇大厅.glb|PASS|True|0|True|13220|5.3092/5.062/5.9|0/0|0.852|PASS
Reforge04/建筑/联盟/民兵营/民兵营.glb|PASS|True|0|True|9144|5.29/4.86/4.6|0/0|0.852|PASS
Reforge04/建筑/联盟/礼拜堂/礼拜堂.glb|PASS|True|0|True|12096|4.35/5.515/6.15|0/0|0.852|PASS
Reforge04/建筑/联盟/神秘圣地/神秘圣地.glb|PASS|True|0|True|10996|5.18/5.18/4.9225|0/0|0.852|PASS
Reforge04/建筑/联盟/箭塔/箭塔.glb|PASS|True|0|True|7528|4.01/4.625/6.45|0/0|0.852|PASS
Reforge04/建筑/联盟/蒸汽车坊/蒸汽车坊.glb|PASS|True|0|True|14444|5.33/4.805/6.143|0/0|0.852|PASS
Reforge04/建筑/联盟/豪华帐篷/豪华帐篷.glb|PASS|True|0|True|10580|5.472/5.23/4.69|0/0|0.852|PASS
Reforge04/建筑/联盟/酒馆内部/酒馆内部.glb|PASS|True|0|True|6128|5.5323/5.3326/3.25|0/0|0.852|PASS
Reforge04/建筑/联盟/铁匠铺/铁匠铺.glb|PASS|True|0|True|6616|5.5323/5.3326/4.2595|0/0|0.852|PASS
Reforge04/建筑/联盟/靶场/靶场.glb|PASS|True|0|True|9312|5.5323/5.3326/3.68|0/0|0.852|PASS
Reforge04/建筑/联盟/驻军堡/驻军堡.glb|PASS|True|0|True|13488|5.47/5.07/5.92|0/0|0.852|PASS
Reforge04/建筑/联盟/骑士营/骑士营.glb|PASS|True|0|True|12068|5.558/5.16/6.1|0/0|0.852|PASS