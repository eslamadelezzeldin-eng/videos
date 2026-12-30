"""World-to-pixel matrices of the closing shot, for the light effects of finale.py.  logo_cam.py OUT.json"""
import sys,json; OUT=sys.argv[1]; sys.argv=['x']; from scene import *
from mathutils import Matrix
S.render.resolution_x=1920; S.render.resolution_y=1080; o={}
dg=bpy.context.evaluated_depsgraph_get()
for f in range(4008,4358):
    camset(f/24); bpy.context.view_layer.update(); P=co.calc_matrix_camera(dg,x=1920,y=1080)@co.matrix_world.inverted(); o[f]=[list(r) for r in P]
json.dump(o,open(OUT,'w')); print('cam ok')
