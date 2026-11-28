"""Exercise actual resident Z80 error frame; inject the ROM RST 08 unwind.
The model does not execute physical cassette decoding or the full ROM.
"""
from test_cpu import *
ERR_SP=0x5c3d
OLD_ERR=0x5f40
class BreakCPU(EngineCPU):
 def __init__(self,lv=1):
  super().__init__(lv);self.m[ERR_SP:ERR_SP+2]=OLD_ERR.to_bytes(2,'little');self.abort=False;self.errors=0;self.recoveries=0
 def step(self):
  if self.pc==0x0556 and self.abort:
   assert 'space' not in self.keys
   # Simulate a fresh SPACE press at the ROM cleanup routine $053F.
   # Transfer may already be complete, but RST $08 takes precedence.
   super().step();self.keys.add('space');self.abort=False;self.errors+=1
   # ROM ERROR_2 / SET_STK: ERR-NR=12, SP=(ERR-SP), RET to recovery.
   self.m[0x5c3a]=12;self.sp=int.from_bytes(self.m[ERR_SP:ERR_SP+2],'little')
   self.pc=self.pop();assert self.pc==sy['rom_break_recover'], 'escaped into BASIC'
   return
  if self.pc==sy['rom_break_recover']:self.recoveries+=1
  super().step()
 def check(self):
  assert int.from_bytes(self.m[ERR_SP:ERR_SP+2],'little')==OLD_ERR
  assert self.m[0x5c3a]==255 and self.errors==self.recoveries

def boot(lv=1):
 c=BreakCPU(lv);c.rununtil('title_loop');title_frame(c);c.keys={'space'};c.step();c.rununtil('main');c.keys.clear();return c

def confirm(c):
 c.rununtil('press_loop');c.keys={'space'};c.rununtil('tape_release');c.keys.clear()

# Repeat deaths in stage 1 and stage 2; model rewinding tape as required by game.
for lv in (1,2):
 c=boot(lv)
 for attempt in range(3):
  c.setv('lives',0);c.setv('game_state',1);c.pc=sy['end_game'];confirm(c)
  c.rununtil('start_seek');c.tape_pos=8;c.abort=True
  c.rununtil('rom_break_recover');c.rununtil('start_seek');c.check()
  # Held key remains blocked; then rewind to the stage's INICIO and retry.
  c.rununtil('rom_wait_space');pos=c.tape_pos
  for _ in range(100):c.step()
  assert c.tape_pos==pos
  c.keys.clear();c.tape_pos=8;c.rununtil('title_loop');assert c.sp==0x9000;c.check()
  title_frame(c);c.keys={'space'};c.step();c.rununtil('main');c.keys.clear();assert c.v('lives')==3
 print('PASS: phase',lv,'3 GAME OVER restarts, late BREAK trapped, no BASIC, title and fresh game restored')
# Test each of the 15 resident tape blocks in a standalone actual load_raw call.
for pos in range(8,23):
 c=BreakCPU();c.tape_pos=pos;c.sp=0x9000;c.ix=0xa200;blk=c.blocks[pos];c.set16(1,len(blk)-2);c.r[7]=blk[0];c.abort=True
 # large blocks are loaded into phase area; title/final into video RAM.
 if len(blk)-2==6912:c.ix=0x4000
 c.push(0x2222);c.pc=sy['load_raw'];c.rununtil(0x2222);assert c.sp==0x9000 and not c.f&1;c.check()
 c.keys.clear()
 print('PASS: late BREAK in resident block',pos,'carry clear, local stack and ERR-SP restored')
# Normal successful return still restores original frame and ROM carry.
c=BreakCPU();c.sp=0x9000;c.tape_pos=8;c.ix=0xa200;c.set16(1,17);c.r[7]=0;c.call('load_raw');assert c.f&1 and c.sp==0x9000 and int.from_bytes(c.m[ERR_SP:ERR_SP+2],'little')==OLD_ERR
print('PASS: normal successful ROM return preserves carry and ERR-SP')
# Actual campaign reaches phase 2 from phase 1; abort a payload while restarting.
c=boot(1);c.setv('game_state',2);c.pc=sy['end_game'];confirm(c);c.rununtil('main');assert c.v('phase_id')==2
c.setv('lives',0);c.setv('game_state',1);c.pc=sy['end_game'];confirm(c);c.rununtil('start_seek');c.tape_pos=8
c.rununtil('load_level');c.abort=True;c.rununtil('rom_break_recover');c.rununtil('load_failed');c.check();c.keys.clear();confirm(c);c.rununtil('start_seek');c.tape_pos=8;c.rununtil('title_loop');assert c.sp==0x9000;c.check();title_frame(c);c.keys={'space'};c.step();c.rununtil('main');assert c.v('phase_id')==1 and c.v('lives')==3
print('PASS: full campaign phase 2 death, late BREAK on restart payload, retry restores phase 1/title without BASIC')
