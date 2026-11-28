"""Full presentation on actual boss terrain, with two enemy balls and player fire."""
from test_cpu import *
import sys
lv=int(sys.argv[1]);c=start(lv);world=Image.open(P/f'terrain{lv}.png').convert('1').tobytes()[:4608]
c.m[0x9000:0xa200]=world;c.m[0xc700:0xd900]=world;c.setv('head',0);c.m[sy['remaining']:sy['remaining']+2]=b'\0\0';c.setv('boss',2);c.setv('boss_hp',200);c.setv('player',0);c.setv('player_y',144);worst=[0,0]
for f in range(60):
 c.setv('invul',150);c.setv('spread_lo',244);c.setv('spread_hi',1);c.keys={'space'}
 for j in range(2):
  c.setv(f'b{j}',48+72*j+(f%8));c.setv(f'b{j}_y',100+f%60);c.setv(f'b{j}_dx',0);c.setv(f'b{j}_dy',2);c.setv(f'b{j}_major',0)
 c.rununtil('frame_a_ready');c.rununtil('blit_top');snap=c.logical();c.rununtil('frame_b_wait');a=c.cycles-c.halt_times[-1];worst[0]=max(worst[0],a)
 c.rununtil('frame_b_ready');c.rununtil('restore_snapshot');assert c.video()==snap,('blit',lv,f)
 c.rununtil('main');bb=c.cycles-c.halt_times[-1];worst[1]=max(worst[1],bb)
 assert c.logical()==c.logical(0xc700)==world,('restore',lv,f)
 assert a<69855 and bb<69855,(lv,f,a,bb)
print('phase',lv,'60 full boss frames; worst A/B',worst,'PASS',flush=True)
