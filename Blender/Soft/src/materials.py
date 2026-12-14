def surface(key,name,color,rough=.42,metal=0,spec=.33,coat=0,sheen=0,ink=False,glo=0,fuzz=0,micro=0,scale=1200,aniso=0,sss=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;mats[key]=m
    m.diffuse_color=(*col(color),1);m.roughness=rough;m.metallic=metal
    n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF')
    bs.location=(320,140);n.get('Material Output').location=(670,140)
    def v(x,val):
        if x in bs.inputs:bs.inputs[x].default_value=val
    v("Base Color",m.diffuse_color);v("Metallic",metal);v("Roughness",rough);v("Specular IOR Level",spec);v("Coat Weight",coat);v("Coat Roughness",rough*.62)
    v("Sheen Weight",sheen);v("Sheen Roughness",.45);v("Anisotropic IOR Level",aniso)
    v("Subsurface Weight",sss)
    if sss:
        v("Subsurface Scale",.004);v("Subsurface Radius",(.96,.38,.2))
    src=None
    if ink:
        at=n.new('ShaderNodeVertexColor');at.layer_name='Ink';at.location=(-490,280);src=at.outputs[0]
    if fuzz:
        layer=n.new('ShaderNodeLayerWeight');layer.location=(-520,60)
        layer.inputs[0].default_value=.30
        gain=n.new('ShaderNodeMath');gain.operation='MULTIPLY';gain.location=(-300,50)
        l.new(layer.outputs['Facing'],gain.inputs[0]);gain.inputs[1].default_value=fuzz
        blend=n.new('ShaderNodeMixRGB');blend.blend_type='SCREEN';blend.location=(40,275);blend.inputs[1].default_value=m.diffuse_color;blend.inputs[2].default_value=(*col('ffdae0'),1.)
        l.new(gain.outputs[0],blend.inputs[0])
        if src:l.new(src,blend.inputs[1])
        src=blend.outputs[0]
    if src:l.new(src,bs.inputs['Base Color'])
    if glo:
        v("Emission Color",m.diffuse_color);v("Emission Strength",glo)
        if src:l.new(src,bs.inputs['Emission Color'])
    if micro:
        co=n.new('ShaderNodeTexCoord');co.location=(-850,-210)
        no=n.new('ShaderNodeTexNoise');no.location=(-600,-200)
        no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=2
        l.new(co.outputs['Object'],no.inputs['Vector'])
        bu=n.new('ShaderNodeBump');bu.location=(50,-300)
        bu.inputs['Strength'].default_value=micro;bu.inputs["Distance"].default_value=.00023
        l.new(no.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs['Normal'],bs.inputs['Normal'])
    return m
SK='ffccbb'
surface('skin','桜肌 • Warm porcelain',SK,.435,spec=.30,sss=.045,glo=.028)
surface('makeup','化粧 • Hand tinted porcelain',SK,.431,spec=.313,sss=.04,ink=True,glo=.058)
surface('flush','朱 • Rosy shadow','de7a74',.46,spec=.22)
surface('tip','艶 • Nose glint','ffeadc',.36,spec=.34,glo=.20)
surface('nose','影 • Delicate contour','a54b4e',.64,spec=.11)
surface('lips','口紅 • Persimmon gloss','ed8586',.384,spec=.264,ink=True,coat=.094)
surface('rose','紅 • Rose sugar','dc5a65',.32,spec=.30,coat=.2)
surface('nails','紅玉 • Red camellia lacquer','ad1834',.245,.12,.38,coat=.42)
surface('mouth','口 • Vermilion shadow','651523',.66,spec=.08)
surface('white','白 • Warm ivory','fff1df',.36,spec=.31,glo=.15)
surface('black','墨 • Walnut kohl','250e1c',.61,spec=.11)
surface('line','薄墨 • Garnet liner','6a293a',.55,spec=.15)
surface('brow','眉 • Mauve ash','864b51',.49,spec=.17)
surface('sclera','白目 • Soft sclera','ffede5',.4,spec=.14,glo=.17,ink=True)
surface('iris','金燈 • Amber enamel','f5b55a',.31,spec=.072,ink=True,glo=.21)
surface('dark','瞳 • Blackberry lacquer','240f1a',.3,spec=.13)
surface('glint','星 • Two lights','fff8e9',.19,spec=.18,glo=1.36)
surface('amber','琥珀 • Amber sparks','ffcf56',.22,.12,glo=.42)
surface('shadow','蔭 • Baby hair','b8929c',.44,spec=.22)
surface('hair','雪 • Pearl & sakura','f3dfe4',.391,spec=.29,ink=True,coat=.038,sheen=.042,fuzz=.055,glo=.015)
surface('hairlite','銀 • Silver filament','fff6ee',.32,.07,spec=.365,glo=.07)
surface('hairrose','薄紅 • Rose filament','edabb9',.36,spec=.35)
surface('blush','蕾 • Powder pink','df8799',.37,spec=.3)
surface('fur','霞 • Silk plume','f6e2e4',.52,spec=.25,ink=True,sheen=.22,fuzz=.27,glo=.018)
surface('wisps','霜 • Frost tips','f9e9e8',.48,spec=.26,sheen=.18,fuzz=.23)
surface('gold','鈴 • Polished warm gold','ffcc7b',.302,.83,.36,coat=.065)
surface('gline','縁 • Gold leaf','ffdd9a',.281,.76,.36,coat=.09)
surface('antique','古金 • Aged gold','b4642d',.34,.79,.39)
surface('thread','繍 • Metallic thread','ffcb77',.36,.58,.32,sheen=.13,micro=.12,scale=1250)
surface('stitch','縫 • Amber silk thread','b96935',.342,.518,sheen=.112)
surface('crest','錦 • Mulberry ink','63202a',.392,.31,sheen=.092)
surface('thread2','淡金 • Silk inlay','fff0ba',.32,.45,.33,sheen=.1)
surface('copper','錆 • Old copper','973f24',.39,.65)
surface('cut','透 • Bell cutouts','280e13',.54,spec=.12)
surface('ruby','柘榴 • Pomegranate glass','bb0f27',.195,.4,coat=.5)
surface('cord','赤 • Crimson kumihimo','8d0e25',.38,.115,.29,coat=.10,sheen=.08,micro=.085)
surface('cherry','真紅 • Vermilion','be1e31',.355,.145,.32,coat=.10,sheen=.08)
surface('maroon','蘇芳 • Mulberry','610919',.395,.12,.29,sheen=.11)
surface('silk','絹 • Lacquered silk','980e23',.391,.13,.29,sheen=.11,ink=True,micro=.055,scale=1900)
surface('silkred','紅絹 • Ruby brocade','a90d21',.39,.085,.305,sheen=.13,micro=.073,scale=2050)
surface('liner','緋 • Red lining','770d21',.445,.08,.28,sheen=.14)
surface('aubergine','墨紫 • Shadow jacquard','291926',.41,.055,.27,sheen=.10,micro=.075,scale=1550)
surface('blackred','宵 • Silk dusk','2a1521',.425,.066,.3,ink=True,sheen=.11,micro=.08,scale=1730)
surface('pearl','真珠 • Pearl satin','fff1e7',.295,.12,.37,sheen=.13)
surface('silkblack','黒 • Satin ribbon','1b111c',.335,.16,.27,sheen=.06)
surface('stocking','羅 • Mulberry voile','4a3241',.402,.031,.308,ink=True,sheen=.168,micro=.115,scale=2700)
surface('heel','漆 • Sandal lacquer','21111c',.25,.27,.31,coat=.30)
surface('sole','木 • Cherrywood','42191c',.31,.08,.36)
surface('petal','花弁 • Spider lily','c21b28',.362,.067,.285,ink=True,sheen=.1)
surface('petallite','紅 • Filament','e12e36',.325,.115,.36)
surface('foil','金襴 • Gold obi damask','e8a046',.355,.58,.36,ink=True,micro=.15,scale=1790)
surface('lacquer','台 • Obsidian','200e1a',.275,.27,.31,coat=.115)
surface('lacquerred','赤漆 • Imperial red','691125',.266,.19,.3,coat=.18)


surface('glaze','玻璃 • Lilac glaze','c786a0',.24,spec=.28,glo=.36)
surface('honey','蜂蜜 • Amber dust','fff091',.24,spec=.25,glo=.82)
surface('water','泪 • Water line','ffd5bc',.4,spec=.22,glo=.091)
surface('hairink','藤墨 • Rose ink','a87588',.51,spec=.175)
surface('browfine','緋茶 • Brow tips','b67e80',.56,spec=.188)
surface('velvetfur','耳羽 • Cut velvet','f3dae0',.56,spec=.186,ink=True,sheen=.044,fuzz=.067,glo=.012)
surface('shell','貝 • Shell lacquer','c86669',.256,.12,spec=.38,ink=True,coat=.29)
surface('soot','蘇墨 • Velvet liner','341224',.60,spec=.104)
surface('crease','朱茶 • Smoky rose','bb6a64',.586,spec=.123)

# Soft contact shadows under the fringe, between layers of silk and around the knots.
def ink_shadow(mat,strength,distance):
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.location.x+=470;nt.nodes.get('Material Output').location.x+=470
    ao=nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.location=(236,435);ao.label='重なり • Contact'
    ao.samples=2;ao.inputs['Distance'].default_value=distance*M
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(450,480)
    ramp.color_ramp.elements[0].color=(*col('66314e'),1.)
    ramp.color_ramp.elements[1].color=(*col('ffffff'),1.)
    mixnode=nt.nodes.new('ShaderNodeMixRGB');mixnode.blend_type='MULTIPLY';mixnode.location=(520,125);mixnode.inputs[0].default_value=strength
    if bs.inputs['Base Color'].is_linked:
        nt.links.new(bs.inputs['Base Color'].links[0].from_socket,mixnode.inputs[1])
    else:mixnode.inputs[1].default_value=mat.diffuse_color
    nt.links.new(ao.outputs['AO'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],mixnode.inputs[2])
    nt.links.new(mixnode.outputs[0],bs.inputs['Base Color'])
if not os.getenv('NOAO'):
    for key,strength,distance in [('makeup',.415,20.),('hair',.457,23.),('velvetfur',.367,13.),('fur',.346,29.),
            ('petal',.375,9.),('silk',.34,11.),('silkred',.371,12.),('blackred',.404,23.),('stocking',.29,19.),('gold',.36,15.)]:
        ink_shadow(mats[key],strength,distance)

