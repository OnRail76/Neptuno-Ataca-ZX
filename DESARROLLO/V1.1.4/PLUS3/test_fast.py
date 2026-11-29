import sys,json
from pathlib import Path
P=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/'FUENTES';sys.path.insert(0,str(P));from test_cpu import *
D=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else Path(__file__).resolve().parent/'build';data=(D/'data.bin').read_bytes();helper=(D/'disk_helper.bin').read_bytes();kernel=(D/'disk_kernel.bin').read_bytes();labels=json.loads((D/'disk_symbols.json').read_text());
class DiskCPU(EngineCPU):
 def __init__(self):
  super().__init__();self.m[0x6000:0x9000]=kernel;self.m[0x5d00:0x5d00+len(helper)]=helper;self.m[0x5b5c]=16;self.opened=False;self.offset=0;self.loads=[];self.fail_once=False;self.page=0;self.opens=0;self.seeks=0
 def step(self):
  if self.pc==labels['decoded']:
   i=self.m[labels['index']]; addr=int.from_bytes(self.m[labels['dest']:labels['dest']+2],'little'); raw=self.blocks[i+8][1:-1];assert self.m[addr:addr+len(raw)]==raw,(i,hex(addr),len(raw))
  pc=self.pc;o=self.m[pc];k=self.m[pc+1] if pc<65535 else 0
  if o==0xdd and k==0x22:
   self.pc+=2;addr=self.word();self.m[addr:addr+2]=self.ix.to_bytes(2,'little');return
  if o==0xed and k==0x79:
   assert self.get16(0)==0x7ffd;self.page=self.r[7]&7;self.pc+=2;return
  if pc in (0x14e,0x106,0x136,0x112,0x109,0x10c):
   assert self.page==7 and 0x9000<self.sp<0xa200
   if pc==0x106:assert not self.opened and self.get16(0)==0x0701 and self.get16(1)==2;assert self.m[self.get16(2):self.get16(2)+11]==b'A:DATA.BIN\xff';self.opened=True;self.offset=0;self.opens+=1
   elif pc==0x136:assert self.opened and self.r[0]==7;self.offset=(self.r[3]<<16)+self.get16(2);self.seeks+=1
   elif pc==0x112:
    assert self.opened and self.get16(0)==0x0700;addr=self.get16(2);n=self.get16(1);assert self.offset+n<=len(data);assert addr+n<=65536
    if self.fail_once:self.fail_once=False;self.f=0;self.pc=self.pop();return
    self.m[addr:addr+n]=data[self.offset:self.offset+n];self.loads.append((self.offset,addr,n));self.offset+=n
   elif pc in (0x109,0x10c):assert self.opened;self.opened=False
   self.f=1;self.pc=self.pop();return
  return super().step()
c=DiskCPU();c.rununtil('title_loop');assert c.screen()==(P/'assets/TITULO.scr').read_bytes();assert c.page==0 and c.sp==0x9000;title_frame(c);c.keys={'space'};c.step();c.rununtil('main');c.keys=set();c.setv('lives',2);c.setv('score3',7)
for lv in range(1,6):
 assert c.v('phase_id')==lv and c.v('lives')==2;assert c.page==0 and c.opened
 world=Image.open(P/f'terrain{lv}.png').convert('1').tobytes();assert c.logical()==world[-4608:]
 c.setv('boss',2);c.setv('boss_hp',1);c.setv('s0',70);c.setv('s0_y',100);c.call('collisions');assert c.v('boss')==3
 for _ in range(73):c.call('scroll_one')
 assert c.v('game_state')==2;c.pc=sy['end_game'];c.rununtil('press_loop')
 if lv<5:
  c.keys={'space'};c.rununtil('tape_release');c.keys=set();c.rununtil('main')
 else:assert c.screen()==(P/'assets/FINAL_FASE5.scr').read_bytes()
 print('PASS phase',lv,flush=True)
c.keys={'space'};c.rununtil('tape_release');c.keys=set();c.rununtil('title_loop');assert c.v('phase_id')==1
# Repeated death/restart: the exact original path returns to the first bank.
for repeat in range(3):
 title_frame(c);c.keys={'space'};c.step();c.rununtil('main');c.keys=set();c.setv('game_state',1);c.pc=sy['end_game'];c.rununtil('press_loop');c.keys={'space'};c.rununtil('tape_release');c.keys=set();c.rununtil('title_loop');assert c.v('phase_id')==1 and c.page==0 and c.opened
assert c.opens==1;print('PASS final screen, restart and 3 GAME OVER cycles; opens',c.opens,'seeks',c.seeks,'reads',len(c.loads),'bytes read',sum(n for _,_,n in c.loads),flush=True)
# Trigger a read failure on a phase change; error path must re-open and recover.
title_frame(c);c.keys={'space'};c.step();c.rununtil('main');c.keys=set();c.setv('game_state',2);c.pc=sy['end_game'];c.rununtil('press_loop');c.keys={'space'};c.rununtil('tape_release');c.keys=set();c.fail_once=True;c.rununtil('press_loop');assert not c.opened;c.keys={'space'};c.rununtil('tape_release');c.keys=set();c.rununtil('title_loop');assert c.v('phase_id')==1 and c.opened and c.opens==2;print('PASS failed DOS read, abandon, reopen and recover to title',flush=True)
