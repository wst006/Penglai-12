"""The new-format 26.4 world metadata and twelve islands."""
import time,json,math,random
from pathlib import Path
from nbtio import *
VERSION=5136
NAME='蓬莱 · 海上十二洲'
SAVE=Path(__file__).resolve().parents[1]/'Penglai_12'
PACK='Penglai'
SPAWN=(.5,63,299.5,180,-13)
DAWN=23770
def metadata(root):
    data=dict(difficulty_settings=dict(difficulty='peaceful',hardcore=b(0),locked=b(0)),Time=l(0),GameType=1,
        ServerBrands=['vanilla'],version_history=[VERSION],version=19133,LastPlayed=l(time.time()*1000),
        spawn=dict(dimension='minecraft:overworld',pos=ia(0,63,299),pitch=f(-13),yaw=f(180)),
        Version=dict(Snapshot=b(0),Series='main',Id=VERSION,Name='26.4'),LevelName=NAME,initialized=b(1),
        WasModded=b(0),DataVersion=VERSION,allowCommands=b(1),
        DataPacks=dict(Enabled=['vanilla','file/'+PACK],Disabled=['minecart_improvements','redstone_experiments','trade_rebalance']))
    save(root/'level.dat',dict(Data=data))
    def meta(name,values):save(root/'data/minecraft'/(name+'.dat'),dict(data=values,DataVersion=VERSION))
    world='minecraft:overworld'
    meta('world_clocks',{world:dict(total_ticks=l(DAWN),paused=b(1)),'minecraft:the_end':dict(total_ticks=l(0))})
    meta('weather',dict(rain_time=900000,raining=b(0),thundering=b(0),thunder_time=900000,clear_weather_time=900000))
    rules={k:b(0) for k in 'advance_weather advance_time spawn_mobs spawn_monsters spawn_wandering_traders spawn_phantoms spawn_patrols raids mob_griefing command_block_output show_advancement_messages'.split()}
    rules.update(random_tick_speed=0,respawn_radius=0,fire_spread_radius_around_player=0,keep_inventory=b(1))
    meta('game_rules',{'minecraft:'+k:v for k,v in rules.items()})
    layers=[dict(height=h,block='minecraft:'+n) for h,n in [(1,'bedrock'),(26,'stone'),(2,'gravel'),(88,'water')]]
    dims={world:dict(type=world,generator=dict(type='minecraft:flat',settings=dict(biome='minecraft:warm_ocean',features=b(0),lakes=b(0),layers=layers,structure_overrides=[])))}
    for n in ('nether','end'):
        t='minecraft:the_'+n
        dims[t]=dict(type=t,generator=dict(type='minecraft:noise',settings='minecraft:'+n,biome_source=dict(type=t) if n=='end' else dict(type='minecraft:multi_noise',preset='minecraft:nether')))
    meta('world_gen_settings',dict(bonus_chest=b(0),generate_structures=b(0),seed=l(8117885),dimensions=dims))







STOPS={
 'home':SPAWN,'dock':(.5,57,203.5,180,-25),'hall':(.5,232,-35.5,180,-13),
 'fang':(-177.5,138,193.5,180,-12),'ying':(-374.5,61,513.5,180,-16),
 'tree':(304.5,181,172.5,180,-17),'lotus':(376.5,143,529.5,180,-14),
 'dragon':(367.5,229,-79.5,138,-8),'crane':(-604.5,201,39.5,180,-8),
 'ice':(602.5,140,78.5,180,-17),'sword':(-415.5,112,-144.5,-167,-29),
 'cave':(-24.5,64,652.5,180,-6),'deep':(509.5,66,-419.75,180,30),'sky':(.5,265,-341.5,180,-8),
 'spring':(-65.5,90,70.5,180,-12),'heart':(241.5,97,106.5,180,-14),
 'board':(-523.5,165,180.5,180,16),'jade':(376.5,122,445.5,180,-11),'ruin':(454.5,-49,-544.5,180,-4),
 'whale':(-223.5,229,-503.5,180,-12),'glen':(-51.5,69,589.5,150,-18),
 'starsroad':(.5,232,-76.5,180,9),'reef':(509.5,-20,-511.5,180,-15),
 'loft':(-306.5,110,171.5,180,-8),'cloudway':(-225.5,164,103.5,145,-15),
 'orchard':(-395.5,117,365.5,180,-42),'tea':(-424.5,60,485.5,180,-12)
}
DEST={'dock':'蓬莱仙山','fang':'方丈神洲','ying':'瀛洲桃源','tree':'扶桑神木','lotus':'瑶池圣境','dragon':'苍龙出海','crane':'白鹤云乡','ice':'广寒月境','sword':'昆仑剑境','cave':'洞天福地','deep':'归墟深渊','sky':'太虚仙阙'}
EXTRA={'home':'归舟','hall':'无极殿','spring':'帘后丹房','heart':'树心泉','board':'天地棋局','jade':'水晶宫','ruin':'沉璧宫','whale':'鲲背','glen':'灵泉','starsroad':'星河长桥','reef':'海祭坛','loft':'倒悬棋室','cloudway':'云栈','orchard':'仙桃','tea':'茶寮'}
TIMES={'dawn':('晨曦初照',DAWN),'day':('碧空万里',4600),'cloud':('云海苍茫',9000),'sunset':('金色黄昏',12600),'moon':('皓月当空',17800),'stars':('星河璀璨',4*24000+17100),'rain':('烟雨仙山',2500)}
VERSES=['东海之东，不知几万里，有山浮于沧溟之上。','其峰上接星汉，其根下临归墟。白云为阶，明月为灯，飞泉自九天而落，长桥横亘于虚空。','有神木焉，枝可栖日月，叶可覆山河。','有苍龙焉，出则万海翻涌，隐则群山寂然。','有仙宫十二重，白玉为阶，黄金为瓦，风过其间，万铃齐鸣。','山中桃花千年不谢，石上棋局万载未终。','世人乘舟而往，或终其一生，不得一见。','然偶有风清云散之时，遥见天海相接之处，万峰浮空，霞光万丈，白鹤数行，翩然而过。','世人谓之蓬莱。']
def show(root):
    p=root/'datapacks'/PACK
    def write(name,content):
        q=p/name;q.parent.mkdir(exist_ok=True,parents=True)
        q.write_text(content+'\n',encoding='utf8')
    def fn(name,*cmds):write('data/pl/function/'+name+'.mcfunction','\n'.join(cmds))
    def chat(s):return 'tellraw @s '+json.dumps(s,ensure_ascii=False)
    def line(items):
        return chat([dict(text='')]+[dict(text='〈'+n+'〉',color='aqua' if k%2==0 else 'gold',click_event=dict(action='run_command',command='/function pl:'+key)) for k,(key,n) in enumerate(items)])
    def menu(title,dest,n):
        items=list(dest.items())
        return [chat(dict(text='──  '+title+'  ──',color='white'))]+[line(items[k:k+n]) for k in range(0,len(items),n)]
    write('pack.mcmeta',json.dumps({'pack':dict(min_format=[129,0],max_format=[129,0],description='蓬莱 · 海上十二洲 | Java 26.4')},ensure_ascii=False,indent=2))
    for k in ('load','tick'):write('data/minecraft/tags/function/'+k+'.json',json.dumps({'values':['pl:'+k]}))
    fn('load','scoreboard objectives add pl_sea dummy','gamerule minecraft:advance_time false','gamerule minecraft:advance_weather false',
       'execute unless score #mist pl_sea matches 0..2 run scoreboard players set #mist pl_sea 1')
    for name,pt in STOPS.items():fn(name,'tp @s '+' '.join(map(str,pt)))
    fn('welcome','function pl:home','gamemode creative @s','tag @s add pl_arrived','title @s actionbar {text:"东海之东   ·   有山浮于沧溟之上       /function pl:guide",color:"gold"}')
    fn('guide',*menu('海 上 十 二 洲   ·   点 击 地 名',DEST,4),line([('home','归舟'),('more','访幽'),('weather','天象'),('poem','题记'),('next','下一站')]))
    fn('more',*menu('山 水 之 间',EXTRA,4),line([('guide','十二洲'),('boat','放舟'),('quiet','收雾'),('mist','起雾')]))
    fn('weather',*menu('朝 暮',dict((k,n) for k,(n,v) in TIMES.items()),4),line([('guide','返回'),('flow','昼夜流转')]))
    fn('poem',*[chat(dict(text=v,color='gold' if i in [0,8] else 'white')) for i,v in enumerate(VERSES)])
    fn('boat','tp @s 1.5 54 282.5 180 -16','summon minecraft:oak_boat 1.5 53 282.5 {Rotation:[180f,0f]}','ride @s mount @e[type=minecraft:oak_boat,distance=..3,sort=nearest,limit=1]')
    route=['dock','hall','ying','fang','cloudway','whale','crane','tree','dragon','lotus','ice','sword','cave','deep','starsroad','sky','home']
    fn('next','scoreboard players add @s pl_sea 1',f'execute if score @s pl_sea matches {len(route)+1}.. run scoreboard players set @s pl_sea 1',
       *[f'execute if score @s pl_sea matches {i} run function pl:{k}' for i,k in enumerate(route,1)])
    fn('quiet','scoreboard players set #mist pl_sea 0')
    fn('mist','scoreboard players set #mist pl_sea 1')
    fn('flow','gamerule minecraft:advance_time true')
    for name,(label,v) in TIMES.items():
        fn(name,'gamerule minecraft:advance_time false',f'time set {v}','weather rain' if name=='rain' else 'weather clear','scoreboard players set #mist pl_sea '+('2' if name=='cloud' else '1'))
    fn('tick','execute as @a[tag=!pl_arrived] at @s run function pl:welcome','scoreboard players add #clock pl_sea 1',
       'execute if score #clock pl_sea matches 6.. if score #mist pl_sea matches 1.. run function pl:air',
       'execute if score #clock pl_sea matches 6.. run scoreboard players set #clock pl_sea 0')
    air=[]
    for x,y,z,eff,n,dx,dz in [(-66,54,77,'cloud',13,5,3),(-49,54,133,'cloud',10,4,3),(74,54,40,'cloud',16,5,3),
        (-238,54,144,'cloud',15,5,4),(-288,54,53,'cloud',13,5,4),(376,164,435,'end_rod',5,18,17),
        (509,-26,-523,'glow',16,45,39),(-25,78,569,'glow',18,27,19),(-373,65,500,'cherry_leaves',9,23,23),
        (0,276,-397,'end_rod',18,26,23),(241,105,107,'end_rod',4,6,6),(324,209,-131,'end_rod',7,5,5),
        (-224,235,-518,'glow',8,15,10),(602,146,20,'end_rod',9,22,25)]:
        air.append(f'execute positioned {x} {y} {z} if entity @a[distance=..98] run particle minecraft:{eff} ~ ~ ~ {dx} 2 {dz} 0.012 {n} force @a[distance=..98]')
    fn('air',*air,'execute if score #mist pl_sea matches 2 as @a at @s run particle minecraft:cloud ~ ~-4 ~ 21 1.2 21 0.015 70 normal @s')



