import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pawn import *
import glob
os.makedirs(ART+'prop',exist_ok=True)
def prop(n,path,c='#ffffff',t=2):
    f=glob.glob(B+path+'.png')
    if not f: print('MISSING',path); return
    im=tint(up(Image.open(f[0]),t),c); bb=im.getbbox(); im=im.crop(bb); im.save(ART+f'prop/{n}.png'); print(n,im.size)
P='Things/Plant/'; W='Things/Item/Equipment/WeaponRanged/'
for n,p in dict(oak=P+'TreeOak/TreeOakA',oak2=P+'TreeOak/TreeOakB',pine=P+'TreePine/TreePineA',grassa=P+'Grass/GrassA',grassb=P+'Grass/GrassB',dand=P+'Dandelion/Dandelion',
  ar=W+'AssaultRifle',bolt=W+'BoltActionRifle',shotgun=W+'Shotgun',pistol=W+'Autopistol',club='Things/Item/Equipment/WeaponMelee/Club',campfire='Things/Building/Misc/Campfire',shot='Things/Mote/ShotFlash').items(): prop(n,p)
for n,p,c in [('blood','Things/Filth/Spatter/SpatterA','#7a1512'),('blood2','Things/Filth/PoolSoft/PoolSoftA','#6d1210'),('chunk','Things/Item/Chunk/ChunkStone/RockLowA','#8d867c')]: prop(n,p,c)
im=Image.open(B+'Things/Mote/FireAnimated.png'); print(im.size)
w=im.width//4
for i in range(4): up(im.crop((i*w,0,i*w+w,im.height)),2).save(ART+f'prop/fire{i}.png')
prop('meal','Things/Item/Meal/Fine/Fine_m_a',t=0); prop('lavish','Things/Item/Meal/Lavish/Lavish_m_a',t=0)
