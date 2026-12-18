import json
import re
from argparse import ArgumentParser
from root import root

shop_type = { # inconsistent (e.g. luoma_4 should be Summer, not RaceQueen; Bluray is unaccounted for)
    0: '_OTHER_0000',
    1: 'Christmas',
    2: 'New Year',
    3: 'Spring',
    4: 'School',
    6: 'Summer',
    7: 'Party',
    8: 'Halloween',
    9: 'Casual',
    10: 'Festival',
    11: 'Idol',
    12: 'Special Exercise',
    13: 'Sport',
    14: 'RaceQueen',
    15: 'Hospital',
    16: 'Bunny',
    17: 'Maid',
    18: 'Vampire',
    19: 'Fairy Tale',
    20: 'Home Relaxation',
    21: 'Dance',
    22: 'Hot Springs',
    23: 'Work',
    24: 'RPG',
    25: 'Wild West',
    26: 'Theme Park',
    27: 'Nile Colors',
    28: 'Ninja',
    29: 'Spooky',
    9997: 'Kai',
    9998: 'Wedding',
    9999: '_OTHER_9999', # other
}
ship_class = { # from SharedCfg/ship_data_by_type.json and SharedCfg/enemy_data_by_type.json
    1: 'DD', # Destroyer
    2: 'CL', # Light Cruiser
    3: 'CA', # Heavy Cruiser
    4: 'BC', # Battlecruiser
    5: 'BB', # Battleship
    6: 'CVL', # Light Carrier
    7: 'CV', # Aircraft Carrier
    8: 'SS', # Submarine
    9: 'Aviation Cruiser',
    10: 'BBV', # Aviation Battleship
    11: 'Torpedo Cruiser',
    12: 'AR', # Repair Ship
    13: 'BM', # Monitor
    14: 'Torpedo Ship',
    15: 'Cargo Ship',
    16: 'Bombing Ship',
    17: 'SSV', # Aviation Submarine
    18: 'CB', # Large Cruiser
    19: 'AE', # Munition Ship
    20: 'DD', # Guided-Missile Destroyer (Vanguard)
    21: 'DDG', # Guided-Missile Destroyer (Main)
    22: 'IXs', # Sailing Frigate (Submarine)
    23: 'IXv', # Sailing Frigate (Vanguard)
    24: 'IXm', # Sailing Frigate (Main)
    25: 'Unknown',
}

fixes = {
    # painting: {'base': base name, 'type': suffix or shop type id}
    # base only
    'aerjiliya_hei': {'base': 'Algérie'},
    'ailunsamuna_hei': {'base': 'Allen M. Sumner'},
    'baolei1': {'base': 'MECHWar Protocol Fortress'},
    'changshehao_hei': {'base': 'Ormrinn Langi'},
    'dadouquan_dark_shadow': {'base': 'Bulldog'},
    'fumilulu': {'base': 'Fumiruiru'},
    'gaoxiong_dark': {'base': 'Takao META'},
    'gaoxiong_dark_shadow': {'base': 'Takao META'},
    'hdn101': {'base': 'Neptune (Neptunia)'},
    'hierophant': {'base': 'Arbiter: The Hierophant V'},
    'jinqu': {'base': 'Enterprise (Royal Navy)'},
    'jiuyuan': {'base': 'Kuon'},
    'jumeihuali': {'base': 'Miriella Angel ParatroopersMikari'}, # removed the /
    'jumeihuali_2': {'base': 'Miriella Angel ParatroopersMikari'}, # removed the /
    'leftchicheng_alter': {'base': 'Akagi META (Kaga)'},
    'lilisha': {'base': 'Liliel Angel ParatroopersRirisa'}, # removed the /
    'lilisha_2': {'base': 'Liliel Angel ParatroopersRirisa'}, # removed the /
    'lingyangzhe32_3': {'base': 'Navi'},
    'lingyangzhe3_2': {'base': 'Navi'},
    'lulutiye': {'base': 'Rurutie'},
    'machinemagician': {'base': 'MECHArbiter: The Magician I'},
    'maoyin': {'base': 'Nekone'},
    'midchicheng_alter': {'base': 'Akagi META (Akagi)'},
    'moon': {'base': 'Arbiter: The Moon XVIII'},
    'nichao_hei': {'base': 'nichao'}, # ??????
    'npckenisibao_alter': {'base': 'Königsberg META'},
    'npclingmin_alter': {'base': 'Soobrazitelny META'},
    'npcyibei_alter': {'base': 'Elbe META'},
    'qiye_dark': {'base': 'Enterprise META'}, # not shadow
    'qiye_dark_shadow': {'base': 'Enterprise META'},
    'rightchicheng_alter': {'base': 'Akagi META (Amagi)'},
    'ryouko_shallow': {'base': 'Ryouko Amahara'},
    'salana': {'base': 'Saraana'},
    'suweiaibeilaluosi_hei': {'base': 'Sovetskaya Belorussiya'},
    'tansuozhe32_3': {'base': 'Lora'},
    'tansuozhe_2': {'base': 'Lora'},
    'tbniang_hei': {'base': 'TB'},
    'unknown1': {'base': 'Tester'},
    'unknown1_xinshou': {'base': 'Tester'},
    'unknown2': {'base': 'Observer'},
    'unknown2_memory': {'base': 'Observer'},
    'unknown3': {'base': 'Purifier'},
    'unknown4': {'base': 'Observer Zero'},
    'unknown5': {'base': 'Compiler'},
    'unknown5_shadow': {'base': 'Compiler'},
    'unknown6': {'base': 'War Protocol Scythe'}, # originally Death's Shadow
    'unknownstar': {'base': 'Arbiter: The Star XVII'},
    'wululu': {'base': 'Uruuru'},
    'wuzang_younv': {'base': 'Musashi-chan'},
    'xia_doa': {'base': 'Kasumi (Venus Vacation)'},
    'xuebugui': {'base': 'Fubuki (Senran Kagura)'},
    'yuekecheng_alter_hei': {'base': 'Yorktown META'},
    'z1': {'base': 'Z1'},
    'z19': {'base': 'Z19'},
    'z20': {'base': 'Z20'},
    'z21': {'base': 'Z21'},
    'z46_alter': {'base': 'Z46 META'},
    # type only
    'adiliao_3': {'type': 7}, # Attilio Regolo
    'afuleer_2': {'type': 'Prison'}, # Avrora
    'aierdeliqi_7': {'type': 10}, # Eldridge
    'aijiang': {'type': 'WithoutRigging'}, # Kizuna AI NPC
    'aijiangdd_2': {'type': 'Kizuna'}, # Kizuna AI
    'aimudeng_3': {'type': 10}, # Emden
    'aisaikesi_6': {'type': 'Detective'}, # Essex
    'akasita_2': {'type': 4}, # Acasta
    'akasita_3': {'type': 'Misc'}, # Acasta
    'anshan_2': {'type': 'Navy'}, # An Shan
    'badan_2': {'type': 'Sleepy'}, # Bataan
    'bangkeshan_2': {'type': 9}, # Bunker Hill
    'beierfasite_5': {'type': 'Bluray'}, # Belfast
    'beierfasite_7': {'type': 'Pizza'}, # Belfast
    'biaoqiang_4': {'type': 'CoCo'}, # Javelin
    'biaoqiang_7': {'type': 'Bluray'}, # Javelin
    'birui_2': {'type': 'Sleepy'}, # Hiei
    'bominghan_2': {'type': 9}, # Birmingham
    'buli_super_2': {'type': 'Event'}, # Specialized Bulin Custom MKIII
    'bulvxieer_4': {'type': 4}, # Blücher
    'bushi_2': {'type': 9}, # Bush
    'buzhihuo_2': {'type': 'Event'}, # Shiranui
    'changdao_2': {'type': 'Bilibili'}, # Long Island
    'changmen_2': {'type': 'Sleepy'}, # Nagato
    'changmen_4': {'type': 9}, # Nagato
    'chuchun_2': {'type': 'Snow'}, # Hatsuharu
    'chuchun_4': {'type': 17}, # Hatsuharu
    'chuixue_4': {'type': 'Atre'}, # Fubuki
    'chuixue_6': {'type': 'Pizza'}, # Fubuki
    'dahuangfeng_3': {'type': 'Pizza'}, # Hornet
    'dahuangfeng_dark_shadow': {'type': 'OriginalShadow'}, # Hornet
    'deyizhi_2': {'type': 'Event'}, # Deutschland
    'dian_2': {'type': 'Tea Party'}, # Inazuma
    'dian_5': {'type': 17}, # Inazuma
    'dujiaoshou_2': {'type': 'Event'}, # Unicorn
    'dujiaoshou_7': {'type': 9}, # Unicorn
    'duli_6': {'type': 9}, # Independence
    'edu_2': {'type': 'Le Casual'}, # Malin
    'fengxiang_2': {'type': 10}, # Houshou
    'fuerban_2': {'type': 'Misc'}, # Forbin
    'fusang_3': {'type': 9}, # Fusou
    'gangute_2': {'type': 'Prison'}, # Gangut
    'gangute_3': {'type': 9}, # Gangut
    'gaoxiong_6': {'type': 28}, # Takao
    'gin_2': {'type': 'Event'}, # Universal Bulin
    'guanghui_2': {'type': 'Tea Party'}, # Illustrious
    'guanghui_4': {'type': 'Hanbok'}, # Illustrious
    'gufeng_2': {'type': 'Misc'}, # Tanikaze
    'haitian_3': {'type': 'Goddess'}, # Hai Tien
    'hdn102_2': {'type': 'Collab'}, # Purple Heart
    'hdn202_2': {'type': 'Collab'}, # Black Heart
    'hdn302_2': {'type': 'Collab'}, # White Heart
    'hdn402_2': {'type': 'Collab'}, # Green Heart
    'heianjie_2': {'type': 10}, # Erebus
    'hongliang_2': {'type': 9}, # Gromky
    'i19_3': {'type': 'Sleepy'}, # I-19
    'i404_3': {'type': 'NinjaEX'}, # I-404
    'jiangfeng_2': {'type': 'Event'}, # Kawakaze
    'jifeng_3': {'type': 11}, # Isokaze
    'jiluofu_2': {'type': 9}, # Kirov
    'jingang_2': {'type': 10}, # Kongou
    'jinluhao_3': {'type': 29}, # Golden Hind; swapped, currently Form2 in game
    'jinluhao_4': {'type': 'SpookyForm2'}, # Golden Hind; swapped, currently Form1 in game
    'kaisa_2': {'type': 9}, # Giulio Cesare
    'kebu_3': {'type': 'Le Casual'}, # Terrible
    'kelifulan_4': {'type': 'Roadtrip'}, # Cleveland
    'kin_2': {'type': 'Event'}, # Prototype Bulin MKII
    'lafei_11': {'type': 'KFC'}, # Laffey
    'lafei_5': {'type': 'CoCo'}, # Laffey
    'lafei_8': {'type': 'Bluray'}, # Laffey
    'lafei_9': {'type': 'Bluray2'}, # Laffey
    'lei_2': {'type': 'Tea Party'}, # Ikazuchi
    'leiming_2': {'type': 9}, # Gremyashchy
    'lingbo_11': {'type': 'Bluray2'}, # Ayanami
    'lingbo_14': {'type': 'KFC'}, # Ayanami
    'lingbo_4': {'type': 'Rock'}, # Ayanami
    'lingbo_6': {'type': 'CoCo'}, # Ayanami
    'lingbo_9': {'type': 'Bluray'}, # Ayanami
    'linghangyuan1_1': {'type': 'Baby'}, # TB
    'lituoliao_4': {'type': 9}, # Littorio
    'longxiang_2': {'type': 'Sleepy'}, # Ryuujou
    'luao_2': {'type': 'Event'}, # Mutsu
    'lumang_3': {'type': 'Le Casual'}, # Téméraire
    'luoen_3': {'type': 'Crosswave'}, # Roon
    'luoma_4': {'type': 6}, # Roma
    'mabuerheide_4': {'type': 10}, # Marblehead
    'maoyue_2': {'type': 'Sleepy'}, # Uzuki
    'mayebuleize_3': {'type': 9}, # Maillé Brézé
    'mingshi_4': {'type': 'Event'}, # Akashi
    'mingshi_5': {'type': 'Sofmap'}, # Akashi
    'mingsike_2': {'type': 'Prison'}, # Minsk
    'missr': {'type': 4}, # Bon Homme Richard
    'moermansike_2': {'type': 9}, # Murmansk
    'nengdai_5': {'type': 9}, # Noshiro
    'nigulasi_2': {'type': 'Nurse'}, # Nicholas
    'ninghai_3': {'type': 10}, # Ning Hai
    'niukasier_2': {'type': 'Flower'}, # Newcastle
    'npcaersasi_3': {'type': 28}, # Alsace
    'npcbulunnusi_3': {'type': 10}, # Brennus
    'npcfeiteliekaer_3': {'type': 6}, # Friedrich Carl
    'npcguandao_3': {'type': 28}, # Guam
    'npcjiasikenie_3': {'type': 10}, # Gascogne
    'npcjunzhu_5': {'type': 6}, # Monarch
    'npckewei_6': {'type': 'Party2'}, # Formidable
    'npclafeiii_4': {'type': 10}, # Laffey II
    'npcyanzhan_4': {'type': 28}, # Warspite
    'npcyunxian_3': {'type': 28}, # Unzen
    'ouruola_4': {'type': 'Collab'}, # Aurora
    'pinghai_3': {'type': 10}, # Ping Hai
    'pubo_2': {'type': 'Misc'}, # Uranami
    'qiabayefu_2': {'type': 'Prison'}, # Chapayev
    'qiabayefu_3': {'type': 9}, # Chapayev
    'qian_2': {'type': 9}, # Akane Shinjo
    'qiubite_2': {'type': 9}, # Jupiter
    'qiye_4': {'type': 'Roadtrip'}, # Enterprise
    'qiye_5': {'type': 'Bluray'}, # Enterprise
    'salatuojia_3': {'type': 'Hanbok'}, # Saratoga
    'salatuojia_4': {'type': 'Kizuna'}, # Saratoga
    'salatuojia_5': {'type': 'Event'}, # Saratoga
    'salatuojia_9': {'type': 'Food'}, # Saratoga
    'sanli_2': {'type': 4}, # Mikasa
    'sanli_4': {'type': 2}, # Mikasa
    'sanli_5': {'type': 9}, # Mikasa
    'shancheng_7': {'type': 'Atre'}, # Yamashiro
    'shancheng_8': {'type': 'Beach'}, # Yamashiro
    'shensu_2': {'type': 9}, # Stremitelny
    'shuixingjinian_2': {'type': 'Prison'}, # Pamiat' Merkuria
    'shuixingjinian_4': {'type': 9}, # Pamiat' Merkuria
    'shuixingjinian_6': {'type': 'Event'}, # Pamiat' Merkuria
    'sipeibojue_2': {'type': 'Event'}, # Admiral Graf Spee
    'suweiaibeilaluosi_2': {'type': 9}, # Sovetskaya Belorussiya
    'suweiailuoxiya_2': {'type': 'Prison'}, # Sovetskaya Rossiya
    'suweiaitongmeng': {'type': 'Original2'}, # Sovetsky Soyuz
    'talin_3': {'type': 9}, # Tallinn
    'tashigan_2': {'type': 'Prison'}, # Tashkent
    'tashigan_3': {'type': 9}, # Tashkent
    'u110_3': {'type': 9}, # U-110
    'u47_2': {'type': 'Bike'}, # U-47
    'u81_3': {'type': 10}, # U-81
    'u96_2': {'type': 9}, # U-96
    'vtuber_aqua_2': {'type': 17}, # Minato Aqua
    'vtuber_matsuri_2': {'type': 6}, # Natsuiro Matsuri
    'vtuber_shion_2': {'type': 'Magician'}, # Murasaki Shion
    'weixi_5': {'type': 17}, # Weser
    'weiyan_2': {'type': 'Prison'}, # Grozny
    'weiyan_3': {'type': 9}, # Grozny
    'wensensi_3': {'type': 'Sleepy'}, # Vincennes
    'wenyue_2': {'type': 'Sleepy'}, # Fumizuki
    'wudao_2': {'type': 'Event'}, # Kirishima
    'xianggelila_3': {'type': 'Misc'}, # Shangri-La
    'xiao_2': {'type': 'Camp'}, # Akatsuki
    'xiao_5': {'type': 'Travel'}, # Akatsuki
    'xiaoyue_2': {'type': 4}, # Yoizuki
    'xiefeierde_2': {'type': 'Misc'}, # Sheffield
    'xiongye_3': {'type': 9}, # Kumano
    'xixuegui_3': {'type': 'Nurse'}, # Vampire
    'xuefeng_2': {'type': 'Event'}, # Yukikaze
    'xufulun_3': {'type': 7}, # Suffren
    'yamaijia_2': {'type': 'Bike'}, # Jamaica
    'yamaijia_3': {'type': 'Roadtrip'}, # Jamaica
    'yichui_5': {'type': 9}, # Ibuki
    'yilishabai_7': {'type': 'Bluray'}, # Queen Elizabeth
    'z23_2': {'type': 'Bilibili'}, # Z23
    'z23_4': {'type': 'CoCo'}, # Z23
    'z23_6': {'type': 'Kinokuniya'}, # Z23
    'z23_8': {'type': 'Bluray'}, # Z23
    'z23_9': {'type': 'Bluray'}, # Z23
    'z26_2': {'type': 9}, # Z26
    # base and type
    'abeikelongbi_2_dark_shadow': {'base': 'Abercrombie', 'type': 'HalloweenShadow'},
    'biaoqiang_2': {'base': 'Javelin', 'type': 'Bilibili'},
    'congmang_2_hei': {'base': 'Hasty', 'type': 'SpookyShadow'},
    'fumilulu_2': {'base': 'Fumiruiru', 'type': 'Collab'},
    'gangute_dark': {'base': 'Gangut', 'type': 'Shadow'},
    'gezi_2': {'base': 'Götz von Berlichingen', 'type': 6},
    'jiuyuan_2': {'base': 'Kuon', 'type': 'Collab'},
    'keluoladuo_2': {'base': 'Colorado', 'type': 'Original'},
    'lafei_2': {'base': 'Laffey', 'type': 'Bilibili'},
    'ligen': {'base': 'Chikuma', 'type': 'Original'}, # not Tone??? at least for the chibi
    'linghangyuan1_1': {'base': 'TB', 'type': 'Baby'},
    'linghangyuan1_2': {'base': 'TB', 'type': 'BabyCasual'},
    'linghangyuan1_3': {'base': 'TB', 'type': 'BabySport'},
    'linghangyuan1_4': {'base': 'TB', 'type': 'BabySchool'},
    'linghangyuan1_5': {'base': 'TB', 'type': 'BabyPlushie'},
    'linghangyuan1_6': {'base': 'TB', 'type': 'BabySchool2'},
    'linghangyuan2_1': {'base': 'TB', 'type': 'Teen'},
    'linghangyuan2_2': {'base': 'TB', 'type': 'TeenCasual'},
    'linghangyuan2_3': {'base': 'TB', 'type': 'TeenSport'},
    'linghangyuan2_4': {'base': 'TB', 'type': 'TeenSchool'},
    'linghangyuan2_5': {'base': 'TB', 'type': 'TeenCasual2'},
    'linghangyuan31_1': {'base': 'TB', 'type': 'Kind'},
    'linghangyuan31_2': {'base': 'TB', 'type': 'KindSchool'},
    'linghangyuan32_1': {'base': 'TB', 'type': 'Quiet'},
    'linghangyuan32_2': {'base': 'TB', 'type': 'QuietSchool'},
    'linghangyuan33_1': {'base': 'TB', 'type': 'Peppy'},
    'linghangyuan33_2': {'base': 'TB', 'type': 'PeppySchool'},
    'linghangyuan3_2': {'base': 'TB', 'type': 'Misc'},
    'lingyangzhe1_1': {'base': 'Navi', 'type': 'Baby'},
    'lingyangzhe1_2': {'base': 'Navi', 'type': 'BabySchool'},
    'lingyangzhe21_1': {'base': 'Navi', 'type': 'MildTeen'},
    'lingyangzhe22_1': {'base': 'Navi', 'type': 'RebelliousTeen'},
    'lingyangzhe22_2': {'base': 'Navi', 'type': 'Teen'}, # RebelliousTeenCasual
    'lingyangzhe31_1': {'base': 'Navi', 'type': 'Mild'},
    'lingyangzhe31_2': {'base': 'Navi', 'type': 'MildCasual'},
    'lingyangzhe32_1': {'base': 'Navi', 'type': 'Rebellious'},
    'lingyangzhe32_2': {'base': 'Navi', 'type': 'RebelliousCasual'},
    'lulutiye_2': {'base': 'Rurutie', 'type': 'Collab'},
    'luodeni_3': {'base': 'Rodney', 'type': 'Lawson'},
    'luoen_5': {'base': 'Roon', 'type': 9},
    'malilan_2': {'base': 'Maryland', 'type': 'Original'},
    'maoyin_2': {'base': 'Nekone', 'type': 'Collab'},
    'mojiaduoer_4': {'base': 'Mogador', 'type': 'Summer2'},
    'mojiaduoer_5': {'base': 'Mogador', 'type': 'Summer2Form2'},
    'molici_2': {'base': 'Prinz Moritz', 'type': 6},
    'npcaimudeng_5': {'base': 'Emden', 'type': 6},
    'npcaogusite_4': {'base': 'August von Parseval', 'type': 7},
    'npcchuyue_3': {'base': 'Hatsuzuki', 'type': 'Travel'},
    'npcjinluhao_3': {'base': 'Golden Hind', 'type': 'SpookyShadow'}, # swapped; currently Form2 in game
    'npclingyangzhe3_2': {'base': 'Navi', 'type': 'Home RelaxationWithoutBG'},
    'npcluyijiushi_4': {'base': 'Saint Louis', 'type': 6},
    'npcmalilan_3': {'base': 'Maryland', 'type': 6},
    'npcnuomandi': {'base': 'Normandie', 'type': 'Shadow'},
    'npcqiaozhilaige': {'base': 'Georges Leygues', 'type': 'Shadow'},
    'npcshi_3': {'base': 'Lion', 'type': 'SpookyShadow'},
    'npcyanusi_7': {'base': 'Janus', 'type': 6},
    'npcz46_alter': {'base': 'Z46 META', 'type': 'Shadow'},
    'qiabayefu_dark': {'base': 'Chapayev', 'type': 'Shadow'},
    'salana_2': {'base': 'Saraana', 'type': 'Collab'},
    'shuixingjinian_dark': {'base': 'Pamiat\' Merkuria', 'type': 'Shadow'},
    'suweiailuoxiya_dark': {'base': 'Sovetskaya Rossiya', 'type': 'Shadow'},
    'suweiaitongmeng_dark': {'base': 'Sovetsky Soyuz', 'type': 'Shadow'},
    'tansuozhe1_1': {'base': 'Lora', 'type': 'Baby'},
    'tansuozhe1_2': {'base': 'Lora', 'type': 'BabyCasual'},
    'tansuozhe21_1': {'base': 'Lora', 'type': 'ShyTeen'},
    'tansuozhe21_2': {'base': 'Lora', 'type': 'ShyTeenSchool'},
    'tansuozhe22_1': {'base': 'Lora', 'type': 'OutgoingTeen'},
    'tansuozhe22_2': {'base': 'Lora', 'type': 'OutgoingTeenSchool'},
    'tansuozhe31_1': {'base': 'Lora', 'type': 'Shy'},
    'tansuozhe31_2': {'base': 'Lora', 'type': 'ShySchool'},
    'tansuozhe32_1': {'base': 'Lora', 'type': 'Outgoing'},
    'tansuozhe32_2': {'base': 'Lora', 'type': 'OutgoingSchool'},
    'tashigan_dark': {'base': 'Tashkent', 'type': 'Shadow'},
    'tiancheng_cv_3': {'base': 'Amagi(CV)', 'type': 6},
    'u2501_2': {'base': 'U-2501', 'type': 6},
    'weiyan_dark': {'base': 'Grozny', 'type': 'Shadow'},
    'wululu_2': {'base': 'Uruuru', 'type': 'Collab'},
    'xifujiniya_2': {'base': 'West Virginia', 'type': 'Original'},
    'xili_3': {'base': 'Yuudachi', 'type': 'Lawson'},
    'xipeierhaijunshangjiang_g': {'base': 'Admiral Hipper', 'type': 9997},
    'z14_2': {'base': 'Z14', 'type': 6},
    'z15_2': {'base': 'Z15', 'type': 6},
    'z23_11': {'base': 'Z23', 'type': 'KFC'},
    'z52_3': {'base': 'Z52', 'type': 6},
}

book = {}

def init_book(lang='EN'):
    '''Initializes `child` object with JSON files downloaded from AzurLaneData repo.'''
    files = {
        'ShareCfg/ship_skin_template': 'skin',
        'ShareCfg/name_code': 'code',
        'sharecfgdata/ship_skin_template': 'skin2',
        'sharecfgdata/ship_data_statistics': 'stat',
        'sharecfgdata/shop_template': 'shop',
        'sharecfgdata/gametip': 'tip'
    }
    for file in files:
        path = '{}/{}.json'.format(lang, file)
        with open(root + path, 'r', encoding='utf-8') as fp:
            cat = files[file]
            book[cat] = json.load(fp)
    for key in book['skin2']: # seems like skin2 is updated while skin is not
        book['skin'][key] = book['skin2'][key]

def get_decoded_name(skin):
    if 'namecode' in skin['name']:
        matches = re.match('{namecode:(\d+)}', skin['name'])
        if matches == None: # for non-EN
            return 'NAME_ERROR'
        cid = matches[1]
        return book['code'][cid]['name'].strip()
    name = re.sub(r'\s+', ' ', skin['name']) # only affects Reisalin Stout
    return name.strip()

def export_namecode():
    ncs = {}
    for cid in book['code']:
        if cid.isdigit():
            nc = book['code'][cid]['name'].strip()
            nc = re.sub(r'Grosse', 'Große', nc) # for Friedrich der Große
            nc = re.sub(r'\s+', ' ', nc) # for Reisalin Stout
            ncs[cid] = nc
    with open('output/namecode.json', 'w', encoding='utf-8') as fp:
        json.dump(ncs, fp, ensure_ascii=False, indent=4)

def get_painting_lower(skin):
    return skin['painting'].lower()

def build_skinnames():
    datafile = []
    txtfile = ['{:>8s} {:>4s} {:>4s} {:>4s} {:32s} {}'.format('SkinID', 'Shop', 'BG', 'NPC', 'Painting', 'Filename / Title')]
    jsonfile = {}
    wikifile = []

    suffix_incrementor = {}
    for skid in book['skin']:
        if not skid.isdigit():
            continue
        skin = book['skin'][skid]
        paint = get_painting_lower(skin) # todo: skip paintings starting with 'npc'; afterwards, use non-npc names to fill in npc data
        tyid = skin['shop_type_id']
        bg = skin['bg'] or 0

        skinname = get_decoded_name(skin)
        basename = skinname
        suffix = ''
        npc = False

        dual = False
        l2d = skin['ship_l2d_id']
        dyn = skin['spine_offset']

        soup = skin['ship_group']
        base = book['skin'].get(str(soup * 10))
        if base:
            basename = get_decoded_name(base)
            basepaint = get_painting_lower(base)
            if basepaint in fixes and fixes[basepaint].get('base'):
                basename = fixes[basepaint]['base']
            if skin['skin_type'] < 0: # default
                if skin != base:
                    print('WARNING: Skin "{}" incorrectly detected as {}\'s default.'.format(skin['name'], base['name']))
            else:
                suffix = shop_type[tyid]
                for tid in book['tip']: # detect if skin is in Cruise Pass
                    if 'battlepass_main_help' in tid:
                        for tip in book['tip'][tid].get('tip', []):
                            if '_' in paint and '"' + skin['name'] in tip['info']:
                                suffix = 'Travel'
            if isinstance(skin['change_skin'], dict): # detect if skin is dual-form or asmr
                form = skin['change_skin']['index']
                if skin['change_skin'].get('asmr'):
                    suffix += 'ASMR' # so far, asmr skins have the same sprite as default
                elif form > 1:
                    suffix += 'Form{}'.format(form)
                    dual = True
                elif skin['change_skin'].get('action') != 'changeAsmr':
                    dual = True
        else: # likely an enemy or npc
            npc = True
            if paint in fixes and fixes[paint].get('base'):
                basename = fixes[paint]['base']
                if tyid > 0:
                    suffix = shop_type[tyid]

        miscat = []
        extra_fixes = {
            r'^\w+?_alter$': ('META', 0),
            r'^\w+?_hei$': ('Shadow', 1),
            r'^\w+?_shadow$': ('Shadow', 1),
            r'^\w+?_shallow$': ('Shadow', 1),
            r'^\w+?_memory$': ('Memory', 1),
            r'^\w+?_ghost$': ('Ghost', 1),
            r'^\w+?-ui$': ('UI', 1),
            r'^\w+?_xinshou$': ('CN', 1),
            r'^\w+?_wjz$': ('WithoutRigging', 1),
            r'^\w+?_idolns$': ('WithoutRigging', 1),
            r'^\w+?_s$': ('WithoutRigging', 1),
            r'^\w+?_n$': ('WithoutBG', 1),
        }
        for cat in extra_fixes:
            if re.match(cat, paint) and extra_fixes[cat][0] not in basename:
                miscat.append(extra_fixes[cat])
        for cat in miscat:
            if cat[1] == 0:
                basename += ' ' + cat[0]
            elif cat[1] == 1:
                suffix = cat[0]
        # if len(miscat):
        #     print('WARNING: {} ({}) has been automatically amended: {}'.format(basename, paint, ', '.join([cat[0] for cat in miscat])))

        if paint in fixes and fixes[paint].get('type'):
            typefix = fixes[paint]['type']
            if isinstance(typefix, int):
                suffix = shop_type[typefix]
            else:
                suffix = typefix
        if 'npc' in paint:
            suffix += ' NPC'

        if not npc:
            suffix_incrementor.setdefault(basename + suffix, 0)
            suffix_incrementor[basename + suffix] += 1
        n = suffix_incrementor.get(basename + suffix, 0)
        suffix_n = '{}{}'.format(suffix, n) if n > 1 else suffix
        wikiname = '{}{}'.format(basename, suffix_n)
        slashname = '{}/{}'.format(basename, suffix_n) if suffix_n else basename

        classification = ''
        rarities = {} # histogram of rarities; lower count = npc (usually)
        for stid in book['stat']:
            if not stid.isdigit():
                continue
            stskid = book['stat'][stid]['skin_id']
            if stskid == int(skid) or stskid // 10 == soup:
                classification = ship_class[book['stat'][stid]['type']]
                r = str(book['stat'][stid]['rarity'])
                rarities.setdefault(r, 0)
                rarities[r] += 1
        rarity = ''
        if not npc and len(rarities) > 0:
            maxrcount = max(rarities.values())
            maxr = [r for r in rarities if rarities[r] == maxrcount] # prefers first recorded rarity
            rarity = maxr[0]
            # if len(maxr) > 1: # note if tiebreaker was used
            #     print('WARNING: Skin {} ({}) has multiple rarities ({})'.format(skid, wikiname, ', '.join(maxr)))

        listing = book['shop'].get(str(skin['shop_id']), {})
        price = listing.get('resource_num', 0)

        dataline = [
            int(skid),
            int(tyid),
            int(bg),
            'NPC' if npc else '',
            paint,
            wikiname # + ('' if wikiname == skinname else ' / {}'.format(skinname))
        ]
        datafile.append(dataline)
        txtfile.append('{:8d} {:4d} {:4d} {:4s} {:32s} {}'.format(*dataline))
        if paint in jsonfile:
            if jsonfile[paint][0]:
                jsonfile[paint] = (npc, wikiname, slashname)
            elif jsonfile[paint][1] != wikiname and not npc:
                print('WARNING: Skin {} ({}) has extra name ({})'.format(skid, jsonfile[paint][1], wikiname))
        else:
            jsonfile[paint] = (npc, wikiname, slashname)
        if suffix == '' and basename == wikiname:
            wikifile.append('{{{{{}}}}}'.format('|'.join([
                'ShipDisplay',
                rarity,
                basename,
                classification,
                suffix,
                '' if npc else '\'\'\'Construction\'\'\''
            ])))
        else:
            wikifile.append('{{{{{}}}}}'.format('|'.join([
                'ShipDisplay',
                rarity,
                basename,
                classification,
                suffix_n,
                skinname,
                '{{{{Gem}}}} {}'.format(price) if price else '', # notes
                '' if listing.get('time') == 'always' else '1', # limited
                'DUAL' if dual else 'L2D' if l2d else 'DYN' if dyn else '', # live2d
                str(bg) if bg else ''
            ])))
        wikifile[-1] = re.sub(r'\|+?\}\}$', '}}', wikifile[-1]) # strip end
    for paint in fixes: # add missing name fixes for abextract
        if paint not in jsonfile:
            fixbase = fixes[paint].get('base', 'UNKNOWN')
            fixtype = fixes[paint].get('type', '')
            if isinstance(fixtype, int):
                fixtype = shop_type.get(fixtype, '_UNKNOWN')
            if 'npc' in paint:
                fixtype += ' NPC'
            jsonfile[paint] = (
                True,
                '{}{}'.format(fixbase, fixtype),
                '{}/{}'.format(fixbase, fixtype) if fixtype else fixbase
            )
    with open('output/skindata.json', 'w', encoding='utf-8') as fp:
        json.dump(datafile, fp, ensure_ascii=False, indent=4)
    with open('output/skindata.txt', 'w', encoding='utf-8') as fp:
        fp.write('\n'.join(txtfile))
    with open('output/skinname.json', 'w', encoding='utf-8') as fp:
        json.dump({x: jsonfile[x][1] for x in jsonfile}, fp, ensure_ascii=False, indent=4)
    with open('output/slashname.json', 'w', encoding='utf-8') as fp:
        json.dump({x: jsonfile[x][2] for x in jsonfile}, fp, ensure_ascii=False, indent=4, sort_keys=True)
    with open('output/skintemplate.wiki', 'w', encoding='utf-8') as fp:
        fp.write('\n'.join(wikifile))

    # detect duplicates; overwrites could happen otherwise
    dump = {x: jsonfile[x][1] for x in jsonfile}
    dupes = set()
    for id in dump:
        dump[id] = re.sub(r'[<>:"/\\|?*]+', '', dump[id])
        shipname = dump[id]
        if shipname in dupes:
            print('WARNING: Duplicate ship name: {}'.format(shipname))
        dupes.add(shipname)

def main(dl, lang='EN'):
    if dl:
        from downloader import update
        update([lang], [
            'ShareCfg/ship_skin_template',
            'ShareCfg/name_code',
            'sharecfgdata/ship_skin_template',
            'sharecfgdata/ship_data_statistics',
            'sharecfgdata/shop_template',
            'sharecfgdata/gametip'
        ])
    init_book(lang)
    build_skinnames()
    export_namecode()

if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('-d', '--download', action='store_true', help='download data files')
    parser.add_argument('-l', '--lang', default='EN', help='language code: EN, CN, JP')
    args = parser.parse_args()
    main(args.download, args.lang)
