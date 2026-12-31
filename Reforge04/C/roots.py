import struct,json
from pathlib import Path
def normalize(p):
 raw=p.read_bytes();length=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+length]);s=g['scenes'][g.get('scene',0)];roots=s['nodes']
 if len(roots)==1:return
 s['nodes']=[len(g['nodes'])];g['nodes'].append({'name':p.stem+'_Origin','children':roots});j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4);tail=raw[20+length:];p.write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(j)+len(tail),len(j),0x4E4F534A)+j+tail)
if __name__=='__main__':
 for p in Path('Reforge04/C').glob('*/modules/*.glb'):normalize(p)
