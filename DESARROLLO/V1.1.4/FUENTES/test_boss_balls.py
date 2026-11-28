"""V1.1.3 test: emitted Z80 code, every bit shift, ring wrap, original enemy ball."""
from test_cpu import *
import numpy as np
import hashlib

solid=np.array([[0,1,1,0],[1,1,1,1],[1,1,1,1],[0,1,1,0]],dtype=np.uint8)
shape=np.array([[0,1,1,1,1,0],[1,1,1,1,1,1],[1,1,0,0,1,1],[1,1,0,0,1,1],[1,1,1,1,1,1],[0,1,1,1,1,0]],dtype=np.uint8)
for lv in range(1,6):
 c=start(lv)
 count=0
 # All alignments and actual ring wrap. Both solid and sparse backgrounds.
 for boss in (0,2):
  c.setv('boss',boss)
  for head in (0,190,191):
   c.setv('head',head)
   for fill in (0,255,0x55):
    c.m[0x9000:0xa200]=bytes([fill])*4608;c.m[0xc700:0xd900]=bytes([fill])*4608
    for y in (0,1,80,186,188,190,191):
     for x in range(168,176):
      back=np.unpackbits(np.frombuffer(c.logical(),np.uint8)).reshape(192,192).copy();expected=back.copy()
      h=min(6 if boss==2 else 4,192-y)
      if boss==2:
       expected[y:y+h,x:x+6]|=shape[:h]
       for dy in (2,3):
        if dy<h:expected[y+dy,x+2:x+4]=0
      else:expected[y:y+h,x:x+4]|=solid[:h]
      c.set16(0,(y<<8)|x);c.set16(2,sy['ball_ptr']);c.r[7]=4;c.call('draw_ball')
      assert c.logical()==np.packbits(expected,axis=1).tobytes(),(lv,boss,head,fill,x,y)
      c.set16(0,(y<<8)|x);c.r[7]=6;c.call('restore_rect');assert c.logical()==np.packbits(back,axis=1).tobytes(),(lv,boss,head,fill,x,y,'restore')
      count+=1
   # inactive slot does not alter background
   before=c.logical();c.set16(0,0xff58);c.set16(2,sy['ball_ptr']);c.r[7]=4;c.call('draw_ball');assert c.logical()==before
 # All attack families, phases and aim / cadence paths, both slots.
 c=start(lv);c.setv('boss',2);c.setv('player',88);c.setv('player_y',144)
 th=[c.m[sy['boss_thresholds']+i] for i in range(3)]
 n=0
 for hp in (th[0],th[1],th[2],1):
  c.setv('boss_hp',hp)
  for tick in range(256):
   c.setv('tick',tick);c.setv('b0_y',255);c.setv('b1_y',255);c.call('enemy_attack')
   for slot in ('b0','b1'):
    y=c.v(slot+'_y')
    if y!=255:
     assert y in (100,102,104,108),(lv,hp,tick,slot,y)
     assert 144-y>=36
     n+=1
 print('phase',lv, count,'actual draw/restore checks; boss launches',n,'PASS',flush=True)
