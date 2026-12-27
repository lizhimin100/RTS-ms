extends SceneTree
var stage=Node3D.new()
var ver="B01"
var logdata={}
var rng=RandomNumberGenerator.new()
var cam=Camera3D.new()
func _initialize():
    call_deferred("run")

func bring(f):
    var doc=GLTFDocument.new()
    var state=GLTFState.new()
    var code=doc.append_from_file(ProjectSettings.globalize_path("res://../../../候选交付/"+f+".glb").simplify_path(),state)
    assert(code==OK)
    return doc.generate_scene(state,30)

func dye(node,red):
    var mesh=node.find_children("*","MeshInstance3D",true,false)[0]
    var found=[]
    for i in mesh.mesh.get_surface_count():
        var mat=mesh.mesh.surface_get_material(i)
        var key=mat.resource_name
        if key in ["Matte","Forged","Hide_Oak"]:assert(mat.vertex_color_use_as_albedo)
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
    assert(sk.get_bone_count()==25 and ap.get_animation_list().size()==12)
    var stats={}
    for a in ap.get_animation_list():
        var len=ap.get_animation(a).length
        ap.play(a)
        for i in range(roundi(len*30)+1):
            ap.seek(i/30.0,true)
            sk.force_update_all_bone_transforms()
            for j in 25:
                var t=sk.get_bone_global_pose(j)
                assert(t.is_finite() and t.origin.length()<3.0)
        stats[a]=len
    logdata[label]={"bones":sk.get_bone_count(),"actions":stats,"blue":dye(node,false),"red":dye(node,true)}
    stage.remove_child(node)

func snap(key):
    for i in 4:await process_frame
    await RenderingServer.frame_post_draw
    var pic=root.get_texture().get_image()
    var dest=ProjectSettings.globalize_path("res://../../../预览场景/"+ver+"/"+key+".png").simplify_path()
    assert(pic.save_png(dest)==OK)

func run():
    if OS.get_cmdline_user_args().size():ver=OS.get_cmdline_user_args()[0]
    root.content_scale_size=Vector2i(1920,1200)
    root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
    root.add_child(stage)
    rng.seed=3787
    logdata.version=Engine.get_version_info().string
    var blue=bring(ver+"/Blocky_Infantry")
    var militia=bring(ver+"/Blocky_Militia_Proof")
    test(blue,"Infantry")
    test(militia,"Militia")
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
    var field=bring("G01A/Field")
    stage.add_child(field)
    var mid=Vector3(-10.03,0,-4.8)
    for i in [-1,0]:
        for j in [-1,0]:
            if i or j:
                var extra=field.duplicate()
                extra.position=Vector3(i*40,0,j*32)
                extra.scale=Vector3(-1 if i else 1,1,-1 if j else 1)
                stage.add_child(extra)
    for tag in ["R01A/ROCK_A","R01A/ROCK_B","R01A/Chip","R01A/Flake","G01A/Fan","G01A/Oat","G01A/Clover","G01A/Star"]:
        var ref=bring(tag)
        var stone=tag.begins_with("R")
        if not stone:
            var grass=ref.find_children("*","MeshInstance3D",true,false)[0]
            grass.mesh.surface_get_material(0).vertex_color_use_as_albedo=true
        var count=90 if not stone else (3 if "ROCK" in tag else 12)
        for i in count:
            var item=ref.duplicate()
            var x=rng.randf_range(-7.5,7.5)
            var z=rng.randf_range(-6.8,6.8)
            if stone and abs(x)<5.65 and abs(z)<4.45: z=sign(z)*rng.randf_range(4.6,6.3)
            if "ROCK_B" in tag and z>0:z=-5.5
            if not stone and abs(x)<5.3 and abs(z)<4 and i%3:
                item.free()
                continue
            item.position=mid+Vector3(x,0,z)
            item.rotation.y=rng.randf()*6.28
            item.scale=Vector3.ONE*rng.randf_range(0.48,0.94)
            stage.add_child(item)
        ref.free()
    var list=[]
    for side in [-1,1]:
        for row in 4:
            for col in 5:
                var knight=blue.duplicate()
                var pos=Vector3((.88+row*1.43)*side,0,(col-2)*1.55+.25*side)
                pos.x+=rng.randf_range(-.14,.14)
                pos.z+=rng.randf_range(-.14,.14)
                knight.position=mid+pos
                knight.rotation.y=side*PI/2+rng.randf_range(-.23,.23)
                stage.add_child(knight)
                dye(knight,side>0)
                var ap=knight.find_children("*","AnimationPlayer",true,false)[0]
                var key=["guard_idle","attack","guard_attack","guard_hurt","attack"][col] if row==0 else ["walk","idle","guard_walk","guard_idle"][rng.randi_range(0,3)]
                ap.play(key)
                ap.seek(ap.get_animation(key).length*(.49 if row==0 and col==1 else rng.randf()),true)
                ap.pause()
                list.append(knight)
    var at=mid+Vector3(0,.73,0)
    for pitch in [45,34,48,62]:
        var w=deg_to_rad(24)
        cam.size=18.4 if pitch==62 else 16.6
        cam.position=at+Vector3(sin(w)*cos(deg_to_rad(pitch)),sin(deg_to_rad(pitch)),cos(w)*cos(deg_to_rad(pitch)))*20
        cam.look_at(at)
        await snap("Godot_"+str(pitch))
    for i in list.size():
        var u=list[i]
        u.position.x=mid.x+(u.position.x-mid.x)*.815
        u.position.z=mid.z+(u.position.z-mid.z)*.82+sin(i*1.7)*.22
        u.rotation.y+=.28*sin(i)
    cam.size=13.75
    cam.position=at+Vector3(.2876,.7071,.6460)*20
    cam.look_at(at)
    await snap("Godot_Contact")
    for n in list:n.visible=false
    for i in 3:
        var n=blue.duplicate() if i<2 else militia.duplicate()
        stage.add_child(n)
        n.position=mid+Vector3((i-1)*1.72,0,0)
        n.rotation.y=PI+0.34
        dye(n,i==1)
        var ap=n.find_children("*","AnimationPlayer",true,false)[0]
        ap.play("guard_idle" if i==1 else "idle")
        ap.seek(.24,true)
        ap.pause()
    cam.size=5.4
    cam.position=mid+Vector3(0,3.5,9)
    cam.look_at(mid+Vector3(0,.84,0))
    await snap("Godot_Dye")
    logdata.instances=list.size()
    if "motion" in OS.get_cmdline_user_args():
        for n in stage.get_children():
            if n is Node3D and n!=cam and n!=sun and n!=field:n.visible=false
        var actors=[]
        for i in 2:
            var actor=blue.duplicate() if i==0 else militia.duplicate()
            stage.add_child(actor)
            actor.position=mid+Vector3((i-.5)*1.94,0,0)
            actor.rotation.y=PI+.70
            dye(actor,false)
            actors.append(actor.find_children("*","AnimationPlayer",true,false)[0])
        cam.size=5.38
        cam.position=mid+Vector3(0,5.1,8.2)
        cam.look_at(mid+Vector3(0,.78,0))
        cam.position.x-=.27
        root.content_scale_size=Vector2i(864,540)
        for key in ["idle","walk","attack","guard_raise","guard_attack","guard_lower","hurt","death"]:
            for ap in actors:
                ap.play(key)
                ap.pause()
            for f in range(0,roundi(actors[0].get_animation(key).length*30)+1,2):
                for ap in actors:ap.seek(f/30.0,true)
                await process_frame
                await RenderingServer.frame_post_draw
                var im=root.get_texture().get_image()
                im.resize(768,480,Image.INTERPOLATE_LANCZOS)
                var dest=ProjectSettings.globalize_path("res://../../../批次记录/"+ver+"/film/"+key+"_"+str(f)+".png").simplify_path()
                assert(im.save_png(dest)==OK)
    var file=FileAccess.open(ProjectSettings.globalize_path("res://../../../批次记录/"+ver+"/Godot.json").simplify_path(),FileAccess.WRITE)
    file.store_string(JSON.stringify(logdata,"  "))
    file.close()
    blue.free()
    militia.free()
    print("DYE AND ANIMATION CHECK COMPLETE")
    stage.queue_free()
    await process_frame
    await process_frame
    quit()

