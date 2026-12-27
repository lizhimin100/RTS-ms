extends SceneTree
var stage=Node3D.new()
var ver="Reforge02"
var logdata={}
var rng=RandomNumberGenerator.new()
var cam=Camera3D.new()
func _initialize():
    call_deferred("run")

func bring(f):
    var doc=GLTFDocument.new()
    var state=GLTFState.new()
    var code=doc.append_from_file(ProjectSettings.globalize_path("res://../../"+f+".glb").simplify_path(),state)
    assert(code==OK)
    return doc.generate_scene(state,30)

func dye(node,red):
    var mesh=node.find_children("*","MeshInstance3D",true,false)[0]
    var found=[]
    for i in mesh.mesh.get_surface_count():
        var mat=mesh.mesh.surface_get_material(i)
        var key=mat.resource_name
        if key not in ["team","team_trim"]:assert(mat.vertex_color_use_as_albedo)
        if key in ["team","team_trim"]:
            var new=mat.duplicate()
            new.albedo_color=Color("BB342C" if red else "305DA5") if key=="team" else Color("16120F" if red else "D9B55C")
            mesh.set_surface_override_material(i,new)
            assert(mesh.get_active_material(i).albedo_color.is_equal_approx(new.albedo_color))
            found.append(key)
    assert(found.size()==2)
    return found

func test(node,label):
    stage.add_child(node)
    var sk=node.find_children("*","Skeleton3D",true,false)[0]
    var ap=node.find_children("*","AnimationPlayer",true,false)[0]
    assert(sk.get_bone_count()>0 and ap.get_animation_list().size()>=5)
    var stats={}
    for a in ap.get_animation_list():
        var len=ap.get_animation(a).length
        ap.play(a)
        for i in range(roundi(len*30)+1):
            ap.seek(i/30.0,true)
            sk.force_update_all_bone_transforms()
            for j in sk.get_bone_count():
                var t=sk.get_bone_global_pose(j)
                assert(t.is_finite() and t.origin.length()<10.0)
        stats[a]=len
    logdata[label]={"bones":sk.get_bone_count(),"actions":stats,"blue":dye(node,false),"red":dye(node,true)}
    

func snap(key):
    for i in 4:await process_frame
    await RenderingServer.frame_post_draw
    var pic=root.get_texture().get_image()
    var dest=ProjectSettings.globalize_path("res://../../qa_renders/"+key+".png").simplify_path()
    assert(pic.save_png(dest)==OK)

func run():
    if OS.get_cmdline_user_args().size():ver=OS.get_cmdline_user_args()[0]
    root.content_scale_size=Vector2i(2560,1600)
    root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
    root.add_child(stage)
    rng.seed=3787
    logdata.version=Engine.get_version_info().string
    var sun=DirectionalLight3D.new()
    stage.add_child(sun)
    sun.rotation_degrees=Vector3(-52,-33,0)
    sun.light_color=Color("fff1da")
    sun.light_energy=0.79
    sun.shadow_enabled=true
    sun.shadow_bias=0.045
    sun.light_angular_distance=1.7
    sun.directional_shadow_max_distance=42
    var env=Environment.new()
    env.background_mode=Environment.BG_COLOR
    env.background_color=Color("b4c8df")
    env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color=Color("e2ecff")
    env.ambient_light_energy=0.64
    env.ssao_enabled=true
    env.ssao_radius=0.65
    env.ssao_intensity=2.3
    env.tonemap_mode=Environment.TONE_MAPPER_LINEAR
    root.world_3d.environment=env
    stage.add_child(cam)
    cam.projection=Camera3D.PROJECTION_ORTHOGONAL
    cam.keep_aspect=Camera3D.KEEP_WIDTH
    cam.current=true
    var field=bring("../../../候选交付/G01A/Field")
    stage.add_child(field)
    var mid=Vector3(-9.1,0,-5.0)
    field.scale=Vector3(1.32,1,1.32)
    field.position=mid*(-.32)+Vector3(.27,0,.35)
    for i in [-1,0]:
        for j in [-1,0]:
            if i or j:
                var extra=field.duplicate()
                extra.position=field.position+Vector3(i*52.8,0,j*42.24)
                extra.scale=Vector3(-1.32 if i else 1.32,1,-1.32 if j else 1.32)
                for mesh in extra.find_children('*','MeshInstance3D',true,false):
                    var mat=mesh.mesh.surface_get_material(0).duplicate()
                    mat.cull_mode=BaseMaterial3D.CULL_DISABLED
                    mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
                    mat.albedo_color=Color(.48,.49,.47)
                    mesh.set_surface_override_material(0,mat)
                stage.add_child(extra)
    for tag in ["R01A/ROCK_A","R01A/ROCK_B","R01A/Chip","R01A/Flake","G01A/Fan","G01A/Oat","G01A/Clover","G01A/Star"]:
        var ref=bring("../../../候选交付/"+tag)
        var stone=tag.begins_with("R")
        if not stone:
            var grass=ref.find_children("*","MeshInstance3D",true,false)[0]
            grass.mesh.surface_get_material(0).vertex_color_use_as_albedo=true
        var count=174 if not stone else (3 if "ROCK" in tag else 12)
        for i in count:
            var item=ref.duplicate()
            var x=rng.randf_range(-11,11)
            var z=rng.randf_range(-8,8)
            if stone and abs(x)<8.1 and abs(z)<6.5: x=sign(x)*rng.randf_range(8.4,9.7)
            if "ROCK_B" in tag and z>0:z=-7.4
            if not stone and abs(x)<5.3 and abs(z)<4 and i%3:
                item.free()
                continue
            item.position=mid+Vector3(x,0,z)
            item.rotation.y=rng.randf()*6.28
            item.scale=Vector3.ONE*rng.randf_range(0.48,0.94)
            stage.add_child(item)
        ref.free()
    var roster=JSON.parse_string(FileAccess.get_file_as_string("res://../../audit/roster.json"))
    var rows=[
        ["knight","golem","swordsman","gnoll_chief","slime_boss","gnoll_sentinel"],
        ["spellbreaker","musketeer","crossbowman","spearman","blackiron","gnoll_shaman","gnoll_raider"],
        ["farmer","archer","infantry","militia","gnoll_scout","gnoll","slime_large_leaf","slime_large_rock"],
        ["slime","slime_small_rock","slime_small_leaf","slime_medium_water","slime_medium_leaf","slime_medium_rock","slime_large_water"]]
    var xs=[[-6.4,-3.6,-.91,1.6,4.13,6.75],[-6.55,-4.4,-2.44,-.26,1.91,3.64,6.4],[-6.58,-4.88,-3.12,-1.32,.62,2.33,4.37,6.56],[-5.59,-4.04,-2.53,-.73,1.17,3.16,4.95]]
    var crowd=[]
    var theta=deg_to_rad(24)
    for row in rows.size():
        for j in rows[row].size():
            var id=rows[row][j]
            var side=roster[id].side
            var u=bring("glb/"+side+"/"+id)
            test(u,id)
            var red=side=="enemies"
            dye(u,red)
            var z=[-3.73,-.76,1.53,4.21][row]+.12*sin(1.9*j)
            if id=='gnoll_shaman':z+=.08
            if id=='slime_large_water':z+=.33
            if id=='spearman':z-=.22
            var x=xs[row][j]
            u.position=mid+Vector3(x,0,z).rotated(Vector3.UP,theta)
            u.rotation.y=PI+theta+(-.5 if x<0 else .47)+.145*sin(j*4.3)
            var ap=u.find_children("*","AnimationPlayer",true,false)[0]
            var action="idle"
            if id in ["knight","gnoll_scout","militia","gnoll_raider"]:action="walk"
            if id in ["infantry","blackiron"]:action="guard_idle"
            ap.play(action)
            ap.seek(.21,true)
            ap.pause()
            crowd.append([u,ap,id])
    var at=mid+Vector3(0,1.05,0)
    for pitch in [45,34,48,62]:
        cam.size=18.6 if pitch<60 else 19.3
        cam.position=at+Vector3(sin(theta)*cos(deg_to_rad(pitch)),sin(deg_to_rad(pitch)),cos(theta)*cos(deg_to_rad(pitch)))*25
        cam.look_at(at)
        await snap("FULL_ROSTER_LINEUP_45DEG_GROUP_SHOT" if pitch==45 else "Godot_"+str(pitch))
    var f=FileAccess.open("res://../../audit/godot.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(logdata,"  "))
    f.close()
    for entry in crowd:entry[0].visible=false
    var chars=["militia","infantry","spearman","crossbowman","archer","knight","gnoll","slime"]
    for entry in crowd:
        var i=chars.find(entry[2])
        if i==-1:continue
        entry[0].visible=true
        entry[0].position=mid+Vector3((i%4-1.5)*2.35,0,-1.52 if i>=4 else 1.42).rotated(Vector3.UP,theta)
        entry[0].rotation.y=PI+theta-.59
    cam.size=11.2
    cam.position=mid+Vector3(sin(theta)*.755,.656,cos(theta)*.755)*20+Vector3.UP*1.08
    cam.look_at(mid+Vector3.UP*1.08)
    await snap("Godot_Close")
    if "film" in OS.get_cmdline_user_args():
        for idx in 36:
            for entry in crowd:
                if not entry[0].visible:continue
                var ap=entry[1]
                ap.play("attack")
                ap.seek(ap.get_animation("attack").length*idx/36.0,true)
                ap.pause()
            await process_frame
            await RenderingServer.frame_post_draw
            var im=root.get_texture().get_image()
            im.resize(960,600,Image.INTERPOLATE_LANCZOS)
            im.save_png("res://../../audit/motion_%02d.png"%idx)
    for entry in crowd:entry[0].visible=false
    for obj in stage.get_children():
        if obj is Node3D and obj!=sun and obj!=cam:obj.visible=false
    var grass_field=bring("../../../候选交付/G01A/Grass")
    grass_field.position=mid
    grass_field.scale=Vector3(12,1,12)
    stage.add_child(grass_field)
    var mass=[]
    for i in 112:
        var src=crowd[i%28]
        var fighter=src[0].duplicate()
        stage.add_child(fighter)
        fighter.visible=true
        var red=i>=56
        dye(fighter,red)
        var r=floori(i/14.0)
        var x=(i%14-6.5)*2.31
        var z=(r-3.5)*2.61
        fighter.position=mid+Vector3(x,0,z).rotated(Vector3.UP,theta)
        fighter.rotation.y=theta+(.22 if red else PI-.23)
        var animator=fighter.find_children("*","AnimationPlayer",true,false)[0]
        animator.play("walk")
        animator.seek(fmod(i*.167,animator.get_animation("walk").length),true)
        mass.append(fighter)
    cam.size=35
    cam.position=at+Vector3(sin(theta)*.707,.707,cos(theta)*.707)*37
    cam.look_at(at)
    await snap("Godot_112")
    print("verified ",crowd.size()," / instances ",mass.size())
    stage.queue_free()
    await process_frame
    quit()
