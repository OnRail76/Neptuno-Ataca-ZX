from pathlib import Path
import sys, struct, json, functools, math, hashlib
P=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/'FUENTES';sys.path.insert(0,str(P))
from loader import Emit
O=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else Path(__file__).resolve().parent/'build'; O.mkdir(parents=True,exist_ok=True); sy=json.loads((P/'symbols.json').read_text()); raw=(P/'NEPTUNO_ATACA_V1.1.4.tap').read_bytes(); assert hashlib.sha256(raw).hexdigest()=='12fdfefec06d27e59363140cb7a3d5ce9b14862ff4f6083f95145506124840f0'
blocks=[];pos=0
while pos<len(raw):
 n=int.from_bytes(raw[pos:pos+2],'little');b=raw[pos+2:pos+2+n];assert len(b)==n and functools.reduce(int.__xor__,b)==0;blocks.append(b[1:-1]);pos+=n+2
assert len(blocks)==23
k=bytearray(blocks[7]);assert bytes(k)==(P/'kernel.bin').read_bytes()
# Lossless compression with the original GRIT codec, no new decoder.
code=(P/'build.py').read_text();exec(code[code.index('def packbits'):code.index('world=Image')]);items=blocks[8:]; data=b''; entries=[]; headers=[]
for i,raw_item in enumerate(items):
 if i in (0,3,13):
  headers.append(raw_item);entries.append((0,0,0,0));continue
 packed=packbits(raw_item);assert bytes(packtest(packed))==raw_item
 if len(raw_item)==24064:
  # The source is right-aligned in the final bank. Verify every consumed byte,
  # including the sentinel, with the exact forward overlapping-copy semantics.
  src=65536-len(packed);mem=bytearray(65536);mem[src:]=packed;h=src;d=0xa200
  def byte():
   global h
   assert mem[h]==packed[h-src],(i,h,d);v=mem[h];h+=1;return v
  while True:
   n=byte()
   if not n:break
   if n>=192:
    dist=byte()+(byte()<<8)
    for _ in range((n&63)+3):mem[d]=mem[d-dist];d+=1
   elif n>=128:
    v=byte()
    for _ in range((n&63)+3):mem[d]=v;d+=1
   else:
    for _ in range(n):mem[d]=byte();d+=1
  assert d==65536 and bytes(mem[0xa200:])==raw_item
  mode=1;payload=packed
 elif len(packed)<=0x1000:
  src=0x9000;mode=1;payload=packed
 else:
  assert i==14;src=0x4000;mode=0;payload=raw_item
 entries.append((len(data),src,len(payload),mode));data+=payload
 print('block',i,len(raw_item),'->',len(payload),'source',hex(src))
# Resident helper in discarded BASIC program space, above system variables.
a=Emit(0x5d00);e=a.e;w=a.w;l=a.label;j=a.jp;c=a.call
l('disk_load');e('di',0xf3);w('ld (dest),ix',[0xdd,0x22],'dest');e('or a',0xb7);j('data_block','nz')
# Named header calls are virtual: exact original 17 bytes, no disk access.
e('pop hl',0xe1);e('push hl',0xe5);e('ld a,l',0x7d);e('cp $da',0xfe,0xda);j('first','z');e('cp $06',0xfe,0x06);j('title','z');e('cp $63',0xfe,0x63);j('final','z');j('invalid')
l('first');e('ld a,1',0x3e,1);w('ld hl,head_first',[0x21],'head_first');j('header')
l('title');e('ld a,4',0x3e,4);w('ld hl,head_title',[0x21],'head_title');j('header')
l('final');e('ld a,14',0x3e,14);w('ld hl,head_final',[0x21],'head_final')
l('header');w('ld (index),a',[0x32],'index');w('ld de,(dest)',[0xed,0x5b],'dest');w('ld bc,17',[0x01],17);e('ldir',0xed,0xb0);j('success')
l('data_block');w('ld a,(index)',[0x3a],'index');e('cp 15',0xfe,15);j('invalid','nc')
# 8 byte entry: offset (24bit), source (16), packed length (16), decode flag.
e('add a,a',0x87);e('add a,a',0x87);e('add a,a',0x87);e('ld e,a',0x5f);e('ld d,0',0x16,0);w('ld hl,table',[0x21],'table');e('add hl,de',0x19);w('ld (entry),hl',[0x22],'entry');e('inc hl',0x23);e('inc hl',0x23);e('inc hl',0x23);e('ld a,(hl)',0x7e);e('inc hl',0x23);e('ld h,(hl)',0x66);e('ld l,a',0x6f);w('ld (source),hl',[0x22],'source')
# Switch to DOS only for actual payload reads. Persistent read-only handle.
w('ld (savedsp),sp',[0xed,0x73],'savedsp');w('ld sp,$a200',[0x31],0xa200);e('im 1',0xed,0x56);e('ld iy,$5c3a',0xfd,0x21,0x3a,0x5c)
w('ld a,($5b5c)',[0x3a],0x5b5c);e('and $c8',0xe6,0xc8);e('or 7',0xf6,7);w('ld ($5b5c),a',[0x32],0x5b5c);w('ld bc,$7ffd',[0x01],0x7ffd);e('out (c),a',0xed,0x79);e('ei',0xfb)
w('ld a,(opened)',[0x3a],'opened');e('or a',0xb7);j('seek_if_needed','nz')
e('xor a',0xaf);w('ld hl,0',[0x21],0);c(0x014e)
w('ld hl,filename',[0x21],'filename');w('ld bc,$0701',[0x01],0x0701);w('ld de,2',[0x11],2);c(0x0106);j('restore','nc');e('ld a,1',0x3e,1);w('ld (opened),a',[0x32],'opened');e('ld a,255',0x3e,255);w('ld (next),a',[0x32],'next')
l('seek_if_needed');w('ld a,(index)',[0x3a],'index');e('ld b,a',0x47);w('ld a,(next)',[0x3a],'next');e('cp b',0xb8);j('read','z')
w('ld hl,(entry)',[0x2a],'entry');e('ld c,(hl)',0x4e);e('inc hl',0x23);e('ld b,(hl)',0x46);e('inc hl',0x23);e('ld e,(hl)',0x5e);e('ld h,b',0x60);e('ld l,c',0x69);e('ld b,7',0x06,7);c(0x0136);j('failed','nc')
l('read');w('ld hl,(entry)',[0x2a],'entry');w('ld de,5',[0x11],5);e('add hl,de',0x19);e('ld e,(hl)',0x5e);e('inc hl',0x23);e('ld d,(hl)',0x56);w('ld hl,(source)',[0x2a],'source');w('ld bc,$0700',[0x01],0x0700);c(0x0112);j('failed','nc')
# The next contiguous physical payload may skip a virtual header.
w('ld a,(index)',[0x3a],'index');e('inc a',0x3c);e('cp 3',0xfe,3);j('skip_header','z');e('cp 13',0xfe,13);j('save_next','nz');l('skip_header');e('inc a',0x3c);l('save_next');w('ld (next),a',[0x32],'next');e('scf',0x37);j('restore')
l('failed');e('ld b,7',0x06,7);c(0x010c);e('xor a',0xaf);w('ld (opened),a',[0x32],'opened')
l('restore');e('di',0xf3);e('push af',0xf5);w('ld a,($5b5c)',[0x3a],0x5b5c);e('and $c8',0xe6,0xc8);e('or $10',0xf6,0x10);w('ld ($5b5c),a',[0x32],0x5b5c);w('ld bc,$7ffd',[0x01],0x7ffd);e('out (c),a',0xed,0x79);e('pop af',0xf1);w('ld sp,(savedsp)',[0xed,0x7b],'savedsp');j('error','nc')
# Decompress with the game's own routine only after restoring bank 0.
w('ld hl,(entry)',[0x2a],'entry');w('ld de,7',[0x11],7);e('add hl,de',0x19);e('ld a,(hl)',0x7e);e('or a',0xb7);j('decoded','z');w('ld hl,(source)',[0x2a],'source');w('ld de,(dest)',[0xed,0x5b],'dest');c(sy['unpack_to'])
l('decoded');w('ld hl,index',[0x21],'index');e('inc (hl)',0x34)
l('success');e('scf',0x37);j('finish')
l('invalid');e('or a',0xb7);j('finish');l('error');e('or a',0xb7)
l('finish');e('push af',0xf5);e('ld iy,$5c3a',0xfd,0x21,0x3a,0x5c);e('ld a,$7f',0x3e,0x7f);e('ld i,a',0xed,0x47);e('im 2',0xed,0x5e);e('pop af',0xf1);e('ei',0xfb);e('ret',0xc9)
for name in ['index','opened','next']:l(name);e('db 0',0)
for name in ['savedsp','dest','entry','source']:l(name);e('dw 0',0,0)
l('filename');e('db A:DATA.BIN,255',*b'A:DATA.BIN\xff')
for name,h in zip(['head_first','head_title','head_final'],headers):l(name);e('db header',*h)
l('table');e('db table',*b''.join(off.to_bytes(3,'little')+struct.pack('<HHB',src,n,mode) for off,src,n,mode in entries));helper,asm=a.finish();assert a.org+len(helper)<0x6000
# Patch exactly one entry point; all game logic remains unmodified.
assert sy['load_raw']==0x79a3
for label,retaddr in [('start_seek',0x79da),('title_seek',0x7a06),('end_final',0x7b63)]:assert k[retaddr-0x6000-3:retaddr-0x6000]==b'\xcd\xa3\x79',(label,hex(retaddr))
k[sy['load_raw']-0x6000:sy['load_raw']-0x6000+3]=b'\xc3'+struct.pack('<H',a.org)
# Bootstrap: copy resident helper over BASIC program, then beep and wait for FIRE.
b=Emit(0xa200);e=b.e;w=b.w;l=b.label;j=b.jp;c=b.call
e('di',0xf3);w('ld sp,$9000',[0x31],0x9000);w('ld hl,helper',[0x21],'helper');w('ld de,$5d00',[0x11],0x5d00);w('ld bc,size',[0x01],len(helper));e('ldir',0xed,0xb0);e('im 1',0xed,0x56);e('ei',0xfb)
# Original beep and wait routines reassembled without any tape operations.
e('di',0xf3);e('ld b,90',0x06,90);l('tone');e('ld a,16',0x3e,16);e('out ($fe),a',0xd3,0xfe);e('ld c,100',0x0e,100);l('hi');e('dec c',0x0d);j('hi','nz');e('xor a',0xaf);e('out ($fe),a',0xd3,0xfe);e('ld c,100',0x0e,100);l('lo');e('dec c',0x0d);j('lo','nz');e('dec b',0x05);j('tone','nz');e('ei',0xfb)
for name,cond in [('release','nz'),('press','z'),('release_after','nz')]:l(name);e('halt',0x76);c('fire');j(name,cond)
j(0x6000);l('fire');w('ld bc,$7ffe',[0x01],0x7ffe);e('in a,(c)',0xed,0x78);e('bit 0,a',0xcb,0x47);j('yes','z');w('ld bc,31',[0x01],31);e('in a,(c)',0xed,0x78);e('and $f0',0xe6,0xf0);e('cp $10',0xfe,0x10);j('no','nz');l('yes');e('ld a,1',0x3e,1);e('or a',0xb7);e('ret',0xc9);l('no');e('xor a',0xaf);e('ret',0xc9);l('helper');e('db resident helper',*helper);boot,bootasm=b.finish()
# BASIC loader DISK: +3 BASIC loads CODE files by filename from drive A.
def num(n):return str(n).encode()+bytes([14,0,0,n&255,n>>8,0])
def line(n,s):return struct.pack('>H',n)+struct.pack('<H',len(s)+1)+s+b'\r'
def load(name):return b'\xef"A:'+name.encode()+b'"\xaf'
program=line(10,b'\xe7'+num(0)+b':\xda'+num(0)+b':\xd9'+num(7)+b':\xfd'+num(24575))+line(20,load('CARGA'))+line(30,load('ENGINE'))+line(40,load('BOOT'))+line(50,b'\xf9\xc0'+num(0xa200))
def plus3(payload,t,p1,p2=0):
 h=bytearray(128);h[:8]=b'PLUS3DOS';h[8:11]=bytes([26,1,0]);struct.pack_into('<I',h,11,len(payload)+128);struct.pack_into('<BHHH',h,15,t,len(payload),p1,p2);h[127]=sum(h[:127])&255;return bytes(h)+payload
files={'DISK':plus3(program,0,10,len(program)),'CARGA':plus3(blocks[5],3,0x4000),'ENGINE':plus3(k,3,0x6000),'BOOT':plus3(boot,3,0xa200),'DATA.BIN':data}
# +3 single sided 40 tracks, 9 sectors x512, reserved track 0, 1K allocation blocks.
media=bytearray(b'\xe5'*(40*9*512));base=9*512;alloc=2;di=0
for name,payload in files.items():
 name,_,ext=name.partition('.'); n=name.encode().ljust(8,b' ')+ext.encode().ljust(3,b' ')
 for i in range(0,len(payload),16384):
  chunk=payload[i:i+16384];cnt=math.ceil(len(chunk)/1024);blks=list(range(alloc,alloc+cnt));alloc+=cnt;assert alloc<=175
  entry=bytes([0])+n+bytes([i//16384,0,0,math.ceil(len(chunk)/128)])+bytes(blks).ljust(16,b'\0');assert len(entry)==32;media[base+di*32:base+(di+1)*32]=entry;di+=1
  for z,blk in enumerate(blks):
   segment=chunk[z*1024:(z+1)*1024];media[base+blk*1024:base+blk*1024+len(segment)]=segment
assert di<=64
# Standard DSK container, sector IDs 1..9, track header 256 bytes.
header=bytearray(256);header[:34]=b'MV - CPCEMU Disk-File\r\nDisk-Info\r\n';header[34:48]=b'GRIT DISK 1.0 '.ljust(14,b' ');header[48:52]=bytes([40,1,0,19]);disk=bytearray(header)
for track in range(40):
 h=bytearray(256);h[:12]=b'Track-Info\r\n';h[16]=track;h[20:24]=bytes([2,9,0x2a,0xe5]);
 for s in range(9):h[24+s*8:32+s*8]=bytes([track,0,s+1,2,0,0,0,2])
 disk+=h+media[track*4608:(track+1)*4608]
assert len(disk)==194816
out=O/'NEPTUNO_ATACA_V1.1.4_PLUS3_FAST.dsk';out.write_bytes(disk)
(O/'disk_helper.bin').write_bytes(helper);(O/'disk_helper.asm').write_text(asm);(O/'disk_symbols.json').write_text(json.dumps(a.labels));(O/'disk_boot.bin').write_bytes(boot);(O/'disk_kernel.bin').write_bytes(k);(O/'data.bin').write_bytes(data)
# Independently recover the files through on-disk extents and verify every byte.
image=out.read_bytes();recovered=bytearray()
for t in range(40):
 q=256+t*4864;assert image[q:q+12]==b'Track-Info\r\n';recovered+=image[q+256:q+4864]
for name,expected in files.items():
 a0,_,a1=name.partition('.');n=a0.encode().ljust(8,b' ')+a1.encode().ljust(3,b' ');entries=[]
 for i in range(64):
  en=recovered[base+i*32:base+(i+1)*32]
  if en[0]==0 and en[1:12]==n:entries.append(en)
 actual=b''.join(b''.join(recovered[base+x*1024:base+(x+1)*1024] for x in en[16:32] if x)[:en[15]*128] for en in sorted(entries,key=lambda x:x[12]))
 assert actual[:len(expected)]==expected,name
print('DSK:',out,'bytes',len(disk),'helper',len(helper),'boot',len(boot),'blocks',alloc,'data',len(data),'sha256',hashlib.sha256(disk).hexdigest());print('All five disk files recovered byte-identically; game data losslessly packed; kernel patch:',[(hex(0x6000+i),x,y) for i,(x,y) in enumerate(zip(blocks[7],k)) if x!=y]);print('entries',entries)
