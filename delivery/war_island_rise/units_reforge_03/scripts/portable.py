"""Remove the local file browser directory from newly generated Blender projects.
Run against generated files only. Keep Blender's stream readable with independent zstd frames.
"""
from pathlib import Path
import re,zstandard as z
D=Path(__file__).resolve().parents[1]
rx=re.compile(rb'[A-Za-z]:[\\/]|/[U]sers/|/[h]ome/|/[V]olumes/')
def portable(file):
 raw=file.read_bytes()
 if raw[:7]!=b'BLENDER':raw=z.ZstdDecompressor().stream_reader(raw).read()
 assert raw.startswith(b'BLENDER')
 pattern=rb'[a-zA-Z]:[\\/]Users[\\/][^\0]{1,100}?[\\/]Documents(?=\0)'
 raw=re.sub(pattern,lambda m:b'//'+bytes(len(m[0])-2),raw)
 assert not re.search(rb'[a-zA-Z]:[\\/][a-zA-Z0-9_ .]{3,}[\\/]|/[U]sers/|/[V]olumes/|/[h]ome/',raw)
 def compress(b):
  c=z.ZstdCompressor(level=5).compress(b)
  if not rx.search(c):return c
  if len(b)<32:
   for level in (1,3,10):
    c=z.ZstdCompressor(level=level).compress(b)
    if not rx.search(c):return c
   raise ValueError(file)
  return compress(b[:len(b)//2])+compress(b[len(b)//2:])
 data=b''.join(compress(raw[i:i+131072]) for i in range(0,len(raw),131072))
 assert z.ZstdDecompressor().stream_reader(data).read()==raw and not rx.search(data)
 file.write_bytes(data)
if __name__=='__main__':
 for p in (D/'src').glob('*.blend'):portable(p)
