"""Frame map for the Blender sets. All end frames are exclusive.
spp is a recommended setting for a new render. It is not an archival log.
Code, script, Blender, plate, start, end, mode, packing, samples.
"""
from pathlib import Path
import json
TABLE=[
('Sorter','sorter','01_Sorter','01_Sorter',0,358,'Night','alpha',48),
('FirstStep','night_walk','02_Footfall','02_Footfall',958,1200,'Night','full',128),
('Round','carousel','04_Theatre','04_Theatre',2951,3838,'Night','hq',40),
('Archive','archive','06_Archive','06_Archive',4725,6164,'Night','hq',48),
('Depth','archive','06_Depth','06_Depth',4725,6164,'Plates','avc',12),
('Knot','ribbonrail','09_Trefoil','09_Trefoil',7465,8240,'Night','hq',48),
('Loops','ribbonrail','09_Occlusion','09_Loops',7465,8240,'Plates','avc',12),
('Anamorph','paperbeast','10_Anamorph','10_Anamorph',8403,8712,'Night','alpha',48),
('Lamps','highlight','10_Highlight','10_Highlight',8712,9044,'Night','hq',48),
('Cylinder','scorebox','11_Cylinder','11_Cylinder',9154,9597,'Night','hq',72),
('Chimes','scorebox','11_Chimes','11_Chimes',9154,9597,'Plates','avc',16),
('Staff','parallel','11_Parallel','11_Clouds',9597,10040,'Night','hq',48),
('Planes','parallel','11_Planes','11_Planes',9597,10040,'Plates','avc',12),
('Rail','railway','12_NightPost','12_Rail',10040,10926,'Night','hq',40),
('Clock','escapement','13_Escapement','13_Escapement',10926,11814,'Night','hq',48),
('ClockKey','escapement','13_Separation','13_Separation',10926,11814,'Plates','avc',12),
('Glass','mirror','14_Mirror','14_Mirror',11935,12699,'Night','hq',64),
('DropR','capillary','15a_Capillary','15_Capillary',12699,12803,'Night','hq',192),
('Dart','message','15b_Dart','15_Dart',13319,13586,'Night','alpha',64),
('WorksR','overflight','16_LastFlight','16_LastFlight',13586,14236,'Night','hq',52),
('NavigationR','overflight','16_Beacons','16_Beacons',13586,14236,'Keys','avc',10),
('Nimbus','nimbus','17_Halo','17_Halo',14692,15377,'Night','alpha',64)]
def rows():
    for code,script,blend,plate,first,end,mode,packing,samples in TABLE:
        yield dict(code=code,script=script+'.py',scene=blend+'.blend',plate=plate+('.mp4'if packing=='avc'else'.mov'),
            start=first,end=end,mode=mode,packing=packing,spp=samples,
            intervals=[[0,84,0],[684,958,84]]if code=='Sorter'else[[first,end,first]])
if __name__=='__main__':print(json.dumps(list(rows()),indent=1,ensure_ascii=False))
