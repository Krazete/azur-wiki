import os
import json
import UnityPy
from root import root

images = {
    'Sprite': {},
    'Texture2D': {}
}

for dirname in os.listdir('input'):
    path = 'input/{}'.format(dirname)
    if os.path.isdir(path) and dirname.startswith('educate'):
        educate = UnityPy.load(path)
        for obj in educate.objects:
            if obj.type.name in ['Sprite', 'Texture2D']:
                im = obj.read()
                # if texture.m_Name in textures:
                #     if texture.image != textures[texture.m_Name]:
                #         print('DUPLICATE:', texture.m_Name)
                #         os.makedirs('output', exist_ok=True)
                #         texture.image.save('output/{} (1).png'.format(texture.m_Name))
                #         textures[texture.m_Name].save('output/{} (2).png'.format(texture.m_Name))
                images[obj.type.name][im.m_Name] = im.image

with open(root + 'EN/ShareCfg/child2_attr.json', 'r') as fp:
    attr = json.load(fp)

os.makedirs('output/prid', exist_ok=True)
for aid in attr:
    if isinstance(attr[aid], list):
        continue
    icon = 'attr_' + str(attr[aid]['id'])
    name = attr[aid]['name']
    item = attr[aid]['icon']
    images['Sprite'][icon].save('output/prid/{}.png'.format(name))
    if item in images['Texture2D']:
        images['Texture2D'][item].save('output/prid/{} Token.png'.format(name))

resource = {}
with open(root + 'EN/ShareCfg/child2_resource.json', 'r') as fp:
    resource.update(json.load(fp))
with open(root + 'EN/ShareCfg/child_resource.json', 'r') as fp:
    resource.update(json.load(fp))

os.makedirs('output/prid', exist_ok=True)
for aid in resource:
    if isinstance(resource[aid], list):
        continue
    icon = 'res_' + str(resource[aid]['id'])
    name = resource[aid]['name']
    item = resource[aid]['icon']
    images['Sprite'][icon].save('output/prid/{} Stat.png'.format(name))
    if item in images['Texture2D']:
        images['Texture2D'][item].save('output/prid/{} Token.png'.format(name))
    print(item)
