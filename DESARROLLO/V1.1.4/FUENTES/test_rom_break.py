"""Exercise emitted Z80 guard at every native ROM tape entry (ROM transfer mocked)."""
from test_cpu import *
from loader import BOOT
boot_sy=json.loads((P/'bootstrap_symbols.json').read_text())
class GuardCPU(EngineCPU):
 def __init__(self,*args):
  super().__init__(*args);self.guards=[];self.inject=True
 def step(self):
  guards={sy['rom_load_safe']:sy['rom_wait_space'],boot_sy['rom_load_safe']:boot_sy['rom_wait_space']}
  if self.pc in guards and self.inject:
   wait=guards[self.pc];entry=self.pc;self.keys.add('space');pos=self.tape_pos
   saved=(self.r[:],self.f,self.sp,self.ix,self.iy,self.i,self.alt[:]);
   for _ in range(120):
    super().step();assert self.tape_pos==pos
   assert wait<=self.pc<wait+7,(hex(entry),hex(self.pc))
   self.keys.remove('space')
   for _ in range(30):
    if self.pc==0x0556:break
    super().step()
   assert self.pc==0x0556
   if entry==sy['rom_load_safe']:
    # HL is ROM scratch; local ERR-SP frame adds three words before ROM entry.
    r,f,sp,ix,iy,i,alt=saved
    assert (self.r[:4],self.r[7],self.f,self.sp,self.ix,self.iy,self.i,self.alt[:])==(r[:4],r[7],f,sp-6,ix,iy,i,alt)
    err=int.from_bytes(self.m[0x5c3d:0x5c3f],'little');assert err==sp-4
    assert int.from_bytes(self.m[err:err+2],'little')==sy['rom_break_recover']
   else:assert (self.r[:],self.f,self.sp,self.ix,self.iy,self.i,self.alt[:])==saved
   self.guards.append((entry,pos))
  return super().step()
c=GuardCPU(1);c.m[BOOT:BOOT+len(c.blocks[3])-2]=c.blocks[3][1:-1];c.pc=BOOT;c.sp=0x5f00;c.tape_pos=4;c.joy=0
c.rununtil(boot_sy['press']);assert c.tape_pos==6;c.keys={'space'};c.rununtil(boot_sy['release']);c.keys=set();c.rununtil('title_loop');assert c.tape_pos==13;assert len(c.guards)==9
print('PASS: all 9 boot / first phase / title native ROM calls, SPACE held and re-pressed, registers and stack preserved',flush=True)
title_frame(c);c.keys={'space'};c.step();c.rununtil('main');c.keys=set();c.setv('lives',2);c.setv('score3',7);c.setv('cheat_on',1)
for lv in range(1,6):
 assert c.v('phase_id')==lv and c.v('lives')==2 and c.v('score3')==(7+lv-1)%10 and c.v('cheat_on')==1
 c.setv('boss',2);c.setv('boss_hp',1);c.setv('s0',70);c.setv('s0_y',100);c.call('collisions');assert c.v('boss')==3
 for _ in range(73):c.call('scroll_one')
 assert c.v('game_state')==2;c.pc=sy['end_game'];n=len(c.guards)
 if lv<5:
  c.rununtil('press_loop');c.keys={'space'};c.rununtil('tape_release');c.keys=set();c.rununtil('main');assert len(c.guards)==n+2 and c.sp==0x9000
 else:
  c.rununtil('press_loop');assert c.screen()==(P/'assets/FINAL_FASE5.scr').read_bytes() and c.tape_pos==len(c.blocks) and len(c.guards)==n+2
 print('PASS: phase',lv,'two ROM calls guarded; score, lives, cheat and stack preserved',flush=True)
assert [pos for _,pos in c.guards]==list(range(4,23))
# Kempston FIRE alone must not trigger the ROM guard (keyboard SPACE only).
c=EngineCPU(1);c.rununtil('title_loop');c.pc=sy['load_raw'];c.sp=0x8ff0;c.push(0x2222);c.ix=0xa200;c.set16(1,1468);c.r[7]=255;c.joy=16;c.rununtil(0x0556);assert c.joy==16 and c.f&1
print('PASS: Kempston FIRE does not block ROM entry',flush=True)
