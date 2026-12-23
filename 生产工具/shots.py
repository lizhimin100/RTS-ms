import sys,bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1];args=sys.argv[sys.argv.index('--')+1:];tag=args[0]
for blend,shots in [('River',{'02_Bay':'Bay_48_40','07_Crossing':'Crossing','06_Trees':'Trees','03_Low':'Bay_34_40','04_High':'Bay_62_40','05b_64':'Bay_48_64','05c_80':'Bay_48_80'}),('Scale',{'01_Scale':'Datum'})]:
    bpy.ops.wm.open_mainfile(filepath=str(root/'生产源'/tag/(blend+'.blend')));s=bpy.context.scene
    for key,cam in shots.items():
        if len(args)>1 and key not in args:continue
        p=root/'预览场景'/tag/(key+'.png')
        if p.exists():continue
        s.camera=bpy.data.objects[cam];s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
