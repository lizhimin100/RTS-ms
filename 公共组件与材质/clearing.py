import bpy,bmesh

def trim(s):
    for name in ['Sorrel | woodland margins, sedges','Sedges + meadow flecks']:
        me=s.objects[name].data;bm=bmesh.new();bm.from_mesh(me)
        remove={v for v in bm.verts if abs(v.co.x)<4.58 and abs(v.co.y)<1.49}
        stack=list(remove)
        while stack:
            v=stack.pop()
            for e in v.link_edges:
                other=e.other_vert(v)
                if other not in remove:remove.add(other);stack.append(other)
        print('Bridge clearance:',name,len(remove),flush=True)
        bmesh.ops.delete(bm,geom=list(remove),context='VERTS');bm.to_mesh(me);bm.free();me.update()
    s.objects['Spire.001'].rotation_euler.z=-.34
    s.objects['Spire.001'].scale=(.96,.96,.78)
    s.objects['Spire.002'].rotation_euler.z=.35
