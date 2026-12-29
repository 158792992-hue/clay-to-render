"""从 .blend 直接出白模图，不改原文件。
用法：blender -b 场景.blend -P clay_render.py -- 输出文件夹 [宽度，默认1920] [采样，默认64]
每个相机出一张。玻璃（按材质名或透明节点识别）保持透明，其余统一成浅灰；自带柔和环境光。"""
import bpy, os, sys
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not a: sys.exit('缺少输出文件夹')
out = os.path.abspath(a[0]); width = int(a[1]) if len(a) > 1 else 1920; samples = int(a[2]) if len(a) > 2 else 64
os.makedirs(out, exist_ok=True)

def is_glass(m):
    if not m: return False
    if 'glass' in m.name.lower() or '玻璃' in m.name or '白玻' in m.name: return True
    if not m.node_tree: return False
    for n in m.node_tree.nodes:
        if n.type in {'BSDF_GLASS', 'BSDF_TRANSPARENT'}: return True
        if n.type == 'BSDF_PRINCIPLED':
            s = n.inputs.get('Transmission Weight') or n.inputs.get('Transmission')
            if s and not s.is_linked and s.default_value > .5: return True
            al = n.inputs.get('Alpha')
            if al and not al.is_linked and al.default_value < .5: return True
    return False

clay = bpy.data.materials.new('clay'); clay.use_nodes = True
b = next(n for n in clay.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Base Color'].default_value = (.72, .72, .72, 1); b.inputs['Roughness'].default_value = .8

for o in bpy.data.objects:
    if o.type == 'LIGHT': o.hide_render = True
    if o.type not in {'MESH', 'CURVE', 'SURFACE', 'FONT', 'META'}: continue
    if not o.material_slots:
        if o.data.library is None: o.data.materials.append(clay)
        continue
    for s in o.material_slots:
        if not is_glass(s.material): s.link = 'OBJECT'; s.material = clay

sc = bpy.context.scene
w = bpy.data.worlds.new('clay_world'); w.use_nodes = True; sc.world = w
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .9
r = sc.render; ratio = r.resolution_y / r.resolution_x
r.engine = 'CYCLES'; r.resolution_x = width; r.resolution_y = round(width * ratio); r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'; r.use_compositing = False
sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
# 室内封闭空间照不进环境光，用近距离环境遮蔽补亮
sc.cycles.use_fast_gi = True; sc.cycles.fast_gi_method = 'REPLACE'; sc.cycles.ao_bounces_render = 1
w.light_settings.distance = 2.5
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0

cams = [o for o in sc.objects if o.type == 'CAMERA']
if not cams: sys.exit('场景里没有相机')
for c in cams:
    sc.camera = c; r.filepath = os.path.join(out, 'clay_' + bpy.path.clean_name(c.name) + '.png')
    bpy.ops.render.render(write_still=True); print('已保存', r.filepath)
