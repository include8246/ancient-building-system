"""
python manage.py seed_data
一键填充演示数据：用户 → 建筑 → 构件 → 病害 → 修缮
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from apps.user.models import User
from apps.building.models import Building
from apps.component.models import Component
from apps.disease.models import Disease
from apps.repair.models import Repair
import datetime


class Command(BaseCommand):
    help = '填充古建筑管理系统演示数据'

    def handle(self, *args, **kwargs):
        self.stdout.write('开始填充数据...')

        # ── 1. 用户 ──────────────────────────────────────────
        users_data = [
            {'username': 'admin',    'password': make_password('admin123'),  'role': 'admin', 'phone': '13800000001'},
            {'username': 'zhang_wei','password': make_password('pass1234'),  'role': 'user',  'phone': '13901234567'},
            {'username': 'li_fang',  'password': make_password('pass1234'),  'role': 'user',  'phone': '13612345678'},
            {'username': 'wang_jun', 'password': make_password('pass1234'),  'role': 'user',  'phone': '15823456789'},
            {'username': 'chen_mei', 'password': make_password('pass1234'),  'role': 'admin', 'phone': '18734567890'},
        ]
        users = {}
        for u in users_data:
            obj, _ = User.objects.get_or_create(username=u['username'], defaults=u)
            users[u['username']] = obj
        self.stdout.write(f'  用户: {len(users)} 条')

        # ── 2. 建筑 ──────────────────────────────────────────
        buildings_data = [
            {
                'name': '北京故宫太和殿',
                'era': '明',
                'type': '宫殿',
                'address': '北京市东城区景山前街4号',
                'description': '太和殿俗称"金銮殿"，是故宫中面积最大的殿堂，也是中国现存最大的木结构古建筑之一。始建于明永乐十八年（1420年），清康熙三十四年（1695年）重建。面阔十一间，进深五间，建筑面积2381平方米，重檐庑殿顶，覆黄色琉璃瓦，是皇帝举行大典的场所。国家重点文物保护单位，世界文化遗产。',
            },
            {
                'name': '苏州拙政园远香堂',
                'era': '明',
                'type': '园林',
                'address': '江苏省苏州市姑苏区东北街178号',
                'description': '远香堂是拙政园中部的主体建筑，四面厅形式，四壁皆窗，外可观荷花池，取宋周敦颐《爱莲说》"香远益清"之意命名。建于明正德年间，现存建筑为清代重修。面阔三间，单檐歇山顶，建筑精巧秀雅。列入世界文化遗产"苏州古典园林"。',
            },
            {
                'name': '山西应县木塔',
                'era': '宋',
                'type': '塔',
                'address': '山西省朔州市应县城内西北隅',
                'description': '应县木塔全称佛宫寺释迦塔，建于辽清宁二年（1056年），是中国现存最高最古的纯木结构楼阁式建筑。塔高67.31米，底层直径30.27米，全塔耗材红松木料3000立方米，纯木结构，无钉无铆，历经近千年风雨地震仍屹立不倒。国家重点文物保护单位。',
            },
            {
                'name': '西安大雁塔',
                'era': '唐',
                'type': '塔',
                'address': '陕西省西安市雁塔区大慈恩寺内',
                'description': '大雁塔始建于唐永徽三年（652年），由唐代高僧玄奘法师主持修建，用于存放从印度带回的经卷、佛像和舍利。现存塔建于武则天长安年间（701-704年），共七层，高64.5米，是一座方形楼阁式砖塔。为全国重点文物保护单位，世界文化遗产。',
            },
            {
                'name': '福建土楼承启楼',
                'era': '清',
                'type': '民居',
                'address': '福建省龙岩市永定区高头乡高北村',
                'description': '承启楼建于清康熙四十八年（1709年），直径73米，高四层，共四圈环形结构，内外四圈相套，共有房间384间，可住600余人。是福建土楼中规模最大、居住人口最多的圆形土楼，被称为"土楼王"。2008年列入世界文化遗产名录。',
            },
            {
                'name': '北京天坛祈年殿',
                'era': '明',
                'type': '庙宇',
                'address': '北京市东城区天坛路1号',
                'description': '祈年殿始建于明永乐十八年（1420年），是天坛的主体建筑，明清两代皇帝每年正月上辛日举行祈谷礼的场所。三重檐攒尖顶圆形建筑，通高38米，直径32.72米，以木结构为主，不用大梁长檩，全靠28根楠木大柱和36根枋桷支撑。世界文化遗产。',
            },
            {
                'name': '广州陈家祠',
                'era': '清',
                'type': '庙宇',
                'address': '广东省广州市荔湾区中山七路陈家祠堂',
                'description': '陈家祠又称陈氏书院，建于清光绪十六至二十年（1890-1894年），是广东规模最大、保存最完好的传统岭南祠堂式建筑。占地面积1.5万平方米，主体建筑面积6400平方米，以雕刻精巧著称，融木雕、砖雕、石雕、灰塑、陶塑、铜铁铸和彩绘"七绝"于一体。',
            },
            {
                'name': '湖南岳阳楼',
                'era': '宋',
                'type': '城楼',
                'address': '湖南省岳阳市岳阳楼区洞庭北路',
                'description': '岳阳楼始建于东汉建安二十年（215年），历代屡毁屡建，现存建筑为清同治六年（1867年）重修。主楼高21.35米，三层四柱，纯木结构，盔顶式屋面，不用钉铆，以400余根柏木立柱支撑。因范仲淹《岳阳楼记》"先天下之忧而忧，后天下之乐而乐"名扬天下。国家重点文物保护单位。',
            },
        ]
        buildings = {}
        for b in buildings_data:
            obj, _ = Building.objects.get_or_create(name=b['name'], defaults=b)
            buildings[b['name']] = obj
        self.stdout.write(f'  建筑: {len(buildings)} 条')

        # ── 3. 构件 ──────────────────────────────────────────
        TH = buildings['北京故宫太和殿']
        YX = buildings['苏州拙政园远香堂']
        MT = buildings['山西应县木塔']
        DY = buildings['西安大雁塔']
        CQ = buildings['福建土楼承启楼']
        QN = buildings['北京天坛祈年殿']
        CJ = buildings['广州陈家祠']
        YL = buildings['湖南岳阳楼']

        components_data = [
            # 太和殿
            {'building': TH, 'code': 'TH-ZHU-01', 'name': '明间东一檐柱', 'type': '柱', 'material': '木',
             'size_info': '{"height": 6.44, "diameter": 0.72, "unit": "m"}', 'coord_xyz': '2.50,0.00,0.00'},
            {'building': TH, 'code': 'TH-ZHU-02', 'name': '明间西一檐柱', 'type': '柱', 'material': '木',
             'size_info': '{"height": 6.44, "diameter": 0.72, "unit": "m"}', 'coord_xyz': '-2.50,0.00,0.00'},
            {'building': TH, 'code': 'TH-ZHU-03', 'name': '前檐明间金柱（东）', 'type': '柱', 'material': '木',
             'size_info': '{"height": 12.70, "diameter": 0.96, "unit": "m"}', 'coord_xyz': '3.80,5.00,0.00'},
            {'building': TH, 'code': 'TH-LIANG-01', 'name': '明间大梁', 'type': '梁', 'material': '木',
             'size_info': '{"length": 9.6, "width": 0.55, "height": 0.72, "unit": "m"}', 'coord_xyz': '0.00,5.00,13.20'},
            {'building': TH, 'code': 'TH-DOUGONG-01', 'name': '明间檐下斗拱（东一攒）', 'type': '斗拱', 'material': '木',
             'size_info': '{"width": 1.20, "height": 0.85, "unit": "m"}', 'coord_xyz': '2.50,0.00,6.44'},
            {'building': TH, 'code': 'TH-WUMIAN-01', 'name': '上檐琉璃瓦屋面（南坡东段）', 'type': '屋面', 'material': '琉璃',
             'size_info': '{"area": 320.0, "unit": "m2"}', 'coord_xyz': '5.00,0.00,22.00'},
            {'building': TH, 'code': 'TH-TAIJI-01', 'name': '汉白玉三层台基', 'type': '台基', 'material': '石',
             'size_info': '{"length": 64.0, "width": 37.2, "height": 2.12, "unit": "m"}', 'coord_xyz': '0.00,-2.12,0.00'},
            # 远香堂
            {'building': YX, 'code': 'YX-ZHU-01', 'name': '东南角檐柱', 'type': '柱', 'material': '木',
             'size_info': '{"height": 4.20, "diameter": 0.32, "unit": "m"}', 'coord_xyz': '4.80,0.00,0.00'},
            {'building': YX, 'code': 'YX-ZHU-02', 'name': '西北角檐柱', 'type': '柱', 'material': '木',
             'size_info': '{"height": 4.20, "diameter": 0.32, "unit": "m"}', 'coord_xyz': '-4.80,7.20,0.00'},
            {'building': YX, 'code': 'YX-MENCHUANG-01', 'name': '南面落地长窗（东一扇）', 'type': '门窗', 'material': '木',
             'size_info': '{"width": 0.72, "height": 3.60, "unit": "m"}', 'coord_xyz': '3.60,0.00,0.00'},
            {'building': YX, 'code': 'YX-LIANG-01', 'name': '东西向月梁', 'type': '梁', 'material': '木',
             'size_info': '{"length": 9.6, "width": 0.28, "height": 0.42, "unit": "m"}', 'coord_xyz': '0.00,3.60,4.20'},
            # 应县木塔
            {'building': MT, 'code': 'MT-ZHU-01', 'name': '底层内槽中心柱（南）', 'type': '柱', 'material': '木',
             'size_info': '{"height": 9.80, "diameter": 1.05, "unit": "m"}', 'coord_xyz': '0.00,5.00,0.00'},
            {'building': MT, 'code': 'MT-ZHU-02', 'name': '二层外檐柱（东一）', 'type': '柱', 'material': '木',
             'size_info': '{"height": 4.40, "diameter": 0.68, "unit": "m"}', 'coord_xyz': '12.60,0.00,9.80'},
            {'building': MT, 'code': 'MT-DOUGONG-01', 'name': '底层外檐斗拱（东南角）', 'type': '斗拱', 'material': '木',
             'size_info': '{"width": 1.60, "height": 1.10, "unit": "m"}', 'coord_xyz': '15.00,0.00,9.80'},
            {'building': MT, 'code': 'MT-CHEN-01', 'name': '二层飞椽（南侧第三根）', 'type': '椽', 'material': '木',
             'size_info': '{"length": 1.80, "diameter": 0.12, "unit": "m"}', 'coord_xyz': '1.20,0.00,14.20'},
            # 大雁塔
            {'building': DY, 'code': 'DY-QIANG-01', 'name': '底层南壁外墙（东段）', 'type': '墙体', 'material': '砖',
             'size_info': '{"length": 5.5, "height": 9.2, "thickness": 2.4, "unit": "m"}', 'coord_xyz': '5.00,0.00,0.00'},
            {'building': DY, 'code': 'DY-QIANG-02', 'name': '三层西壁内墙', 'type': '墙体', 'material': '砖',
             'size_info': '{"length": 4.8, "height": 3.5, "thickness": 1.8, "unit": "m"}', 'coord_xyz': '-7.20,0.00,27.60'},
            {'building': DY, 'code': 'DY-TAIJI-01', 'name': '底层台基（南侧）', 'type': '台基', 'material': '石',
             'size_info': '{"length": 25.0, "width": 3.6, "height": 0.8, "unit": "m"}', 'coord_xyz': '0.00,-0.80,0.00'},
            # 承启楼
            {'building': CQ, 'code': 'CQ-QIANG-01', 'name': '外圈东南段外墙', 'type': '墙体', 'material': '其他',
             'size_info': '{"arc_length": 15.0, "height": 16.0, "thickness": 1.8, "unit": "m"}', 'coord_xyz': '25.00,0.00,0.00'},
            {'building': CQ, 'code': 'CQ-ZHU-01', 'name': '内圈厅堂中心柱（北）', 'type': '柱', 'material': '木',
             'size_info': '{"height": 5.20, "diameter": 0.38, "unit": "m"}', 'coord_xyz': '0.00,8.00,0.00'},
            # 祈年殿
            {'building': QN, 'code': 'QN-ZHU-01', 'name': '内圈龙井柱（东一）', 'type': '柱', 'material': '木',
             'size_info': '{"height": 19.20, "diameter": 1.06, "unit": "m"}', 'coord_xyz': '4.20,0.00,0.00'},
            {'building': QN, 'code': 'QN-WUMIAN-01', 'name': '上层蓝色琉璃瓦屋面', 'type': '屋面', 'material': '琉璃',
             'size_info': '{"area": 210.0, "unit": "m2"}', 'coord_xyz': '0.00,0.00,32.00'},
            {'building': QN, 'code': 'QN-DOUGONG-01', 'name': '下檐转角斗拱（西南）', 'type': '斗拱', 'material': '木',
             'size_info': '{"width": 1.35, "height": 0.92, "unit": "m"}', 'coord_xyz': '-11.20,0.00,8.40'},
            # 陈家祠
            {'building': CJ, 'code': 'CJ-QIANG-01', 'name': '正门外墙砖雕（东段）', 'type': '墙体', 'material': '砖',
             'size_info': '{"length": 6.0, "height": 3.8, "thickness": 0.5, "unit": "m"}', 'coord_xyz': '6.00,0.00,0.00'},
            {'building': CJ, 'code': 'CJ-MENCHUANG-01', 'name': '头门正面木雕隔扇（东一）', 'type': '门窗', 'material': '木',
             'size_info': '{"width": 0.88, "height": 3.20, "unit": "m"}', 'coord_xyz': '2.20,0.00,0.00'},
            # 岳阳楼
            {'building': YL, 'code': 'YL-ZHU-01', 'name': '底层中心楠木柱（东）', 'type': '柱', 'material': '木',
             'size_info': '{"height": 21.35, "diameter": 0.50, "unit": "m"}', 'coord_xyz': '1.80,0.00,0.00'},
            {'building': YL, 'code': 'YL-FANG-01', 'name': '二层南向额枋', 'type': '枋', 'material': '木',
             'size_info': '{"length": 5.2, "width": 0.24, "height": 0.36, "unit": "m"}', 'coord_xyz': '0.00,0.00,7.50'},
        ]
        components = {}
        for c in components_data:
            obj, _ = Component.objects.get_or_create(code=c['code'], defaults=c)
            components[c['code']] = obj
        self.stdout.write(f'  构件: {len(components)} 条')

        # ── 4. 病害 ──────────────────────────────────────────
        diseases_data = [
            # 太和殿
            {
                'component': components['TH-ZHU-01'], 'type': '腐朽', 'severity': '一般',
                'check_date': datetime.date(2023, 4, 15),
                'detail': '柱脚距地面约0-60cm处出现腐朽，腐朽面积约占截面周长30%，木质变软呈褐色，推测因历年雨水侵蚀及地面积水所致。',
            },
            {
                'component': components['TH-ZHU-01'], 'type': '开裂', 'severity': '轻微',
                'check_date': datetime.date(2024, 3, 10),
                'detail': '柱身中部出现顺纹干缩裂缝，长约120cm，最宽处约8mm，为木材自然干缩所致，暂未见延伸趋势。',
            },
            {
                'component': components['TH-ZHU-03'], 'type': '变形', 'severity': '一般',
                'check_date': datetime.date(2023, 9, 20),
                'detail': '金柱柱顶向内倾斜约12mm，超出规范允许偏差，推测与上部梁架长期荷载导致的蠕变有关，需进行监测。',
            },
            {
                'component': components['TH-LIANG-01'], 'type': '开裂', 'severity': '严重',
                'check_date': datetime.date(2023, 6, 8),
                'detail': '大梁跨中位置出现横纹裂缝2处，最大裂缝长35cm、宽4mm、深约60mm，受弯区域明显，承载力存在隐患，建议尽快加固处理。',
            },
            {
                'component': components['TH-DOUGONG-01'], 'type': '腐朽', 'severity': '一般',
                'check_date': datetime.date(2024, 5, 18),
                'detail': '斗拱栌斗及部分散斗出现腐朽，腐朽层深约15mm，表面有白色菌丝，与长期防雨措施不到位有关。',
            },
            {
                'component': components['TH-WUMIAN-01'], 'type': '脱落', 'severity': '一般',
                'check_date': datetime.date(2024, 8, 22),
                'detail': '南坡东段琉璃瓦约23块出现位移或脱落，勾头滴水釉面剥落约40块，台风过境后损坏明显加重。',
            },
            {
                'component': components['TH-TAIJI-01'], 'type': '风化', 'severity': '轻微',
                'check_date': datetime.date(2023, 11, 5),
                'detail': '台基汉白玉石面普遍出现浅层风化，部分构件棱角圆化，表面鳞片状剥落，与酸雨侵蚀及冻融循环有关。',
            },
            # 远香堂
            {
                'component': components['YX-ZHU-01'], 'type': '虫蛀', 'severity': '一般',
                'check_date': datetime.date(2023, 7, 14),
                'detail': '柱脚南侧发现白蚁蛀蚀，蛀蚀深度约25mm，柱脚周围有细碎木屑，需立即进行白蚁防治处理。',
            },
            {
                'component': components['YX-MENCHUANG-01'], 'type': '腐朽', 'severity': '一般',
                'check_date': datetime.date(2024, 2, 28),
                'detail': '长窗下槛及榫卯节点处腐朽，窗格彩绘褪色严重，多处开裂，整体结构尚稳定但装饰价值损失明显。',
            },
            {
                'component': components['YX-LIANG-01'], 'type': '开裂', 'severity': '轻微',
                'check_date': datetime.date(2023, 10, 30),
                'detail': '月梁表面油漆层大面积起翘剥落，露出木质本体，局部有浅层干缩裂缝，需做表面保护处理。',
            },
            # 应县木塔
            {
                'component': components['MT-ZHU-01'], 'type': '变形', 'severity': '严重',
                'check_date': datetime.date(2022, 8, 12),
                'detail': '底层中心柱受历次地震累积损伤，柱身已出现明显弯曲变形，偏斜量达38mm，木纤维受压破损，是木塔结构安全的重大隐患。',
            },
            {
                'component': components['MT-ZHU-02'], 'type': '腐朽', 'severity': '一般',
                'check_date': datetime.date(2023, 5, 20),
                'detail': '二层外檐柱柱头节点腐朽，与屋面漏水长期浸润有关，腐朽范围向下延伸约40cm，需尽快采取防腐修缮措施。',
            },
            {
                'component': components['MT-DOUGONG-01'], 'type': '缺失', 'severity': '严重',
                'check_date': datetime.date(2022, 11, 3),
                'detail': '东南角斗拱有2件散斗和1件耍头已完全缺失，其余构件多处开裂，整攒斗拱受力体系破坏，需补配原制构件并加固。',
            },
            {
                'component': components['MT-CHEN-01'], 'type': '腐朽', 'severity': '轻微',
                'check_date': datetime.date(2024, 4, 6),
                'detail': '飞椽端部出现浅层腐朽，腐朽深度约10mm，表面有黑色霉斑，与端部未做防水处理有关，建议做防腐涂刷处理。',
            },
            # 大雁塔
            {
                'component': components['DY-QIANG-01'], 'type': '开裂', 'severity': '一般',
                'check_date': datetime.date(2023, 3, 25),
                'detail': '底层南壁东段出现多条竖向裂缝，最长裂缝达160cm，宽约3mm，部分砖块出现位移，与地基不均匀沉降有关。',
            },
            {
                'component': components['DY-QIANG-02'], 'type': '渗水', 'severity': '一般',
                'check_date': datetime.date(2023, 9, 15),
                'detail': '三层西壁内墙出现大面积渗水痕迹，面积约4.2㎡，砖缝灰浆脱落，墙面有白色盐碱析出，长期渗水已导致砖体酥化。',
            },
            {
                'component': components['DY-TAIJI-01'], 'type': '风化', 'severity': '轻微',
                'check_date': datetime.date(2024, 1, 18),
                'detail': '台基南侧石构件表面风化，棱角剥落，表面蜂窝状孔洞增多，与城市酸雨侵蚀及温差变化有关，建议做加固保护。',
            },
            # 承启楼
            {
                'component': components['CQ-QIANG-01'], 'type': '开裂', 'severity': '危急',
                'check_date': datetime.date(2022, 6, 10),
                'detail': '外圈东南段外墙出现多条贯穿性竖向裂缝，最宽处达18mm，墙体局部外倾约25mm，土夯层内部有空鼓，存在坍塌风险，建议立即采取临时支撑措施。',
            },
            {
                'component': components['CQ-ZHU-01'], 'type': '腐朽', 'severity': '严重',
                'check_date': datetime.date(2023, 4, 2),
                'detail': '内圈厅堂北侧中心柱柱脚腐朽严重，腐朽段长约80cm，木材已呈海绵状，轻触即碎，柱身下部承载力严重不足。',
            },
            # 祈年殿
            {
                'component': components['QN-ZHU-01'], 'type': '开裂', 'severity': '轻微',
                'check_date': datetime.date(2024, 6, 5),
                'detail': '龙井柱柱身中上部出现顺纹裂缝，长约90cm，宽约5mm，为干缩裂缝，表面油饰层有起翘，需做防裂填缝处理。',
            },
            {
                'component': components['QN-WUMIAN-01'], 'type': '脱落', 'severity': '一般',
                'check_date': datetime.date(2023, 12, 20),
                'detail': '上层蓝色琉璃瓦约35块出现松动，其中12块已脱落，釉面普遍出现细裂纹，建议全面检查并更换受损瓦件。',
            },
            {
                'component': components['QN-DOUGONG-01'], 'type': '腐朽', 'severity': '一般',
                'check_date': datetime.date(2024, 3, 28),
                'detail': '西南角转角斗拱外侧构件因漏雨侵蚀腐朽，斗耳折断1处，彩绘地仗层大面积脱落，需修复加固。',
            },
            # 陈家祠
            {
                'component': components['CJ-QIANG-01'], 'type': '污染', 'severity': '一般',
                'check_date': datetime.date(2023, 8, 10),
                'detail': '正门东段砖雕墙面表层有黑色生物污垢和烟熏痕迹，部分浮雕细节模糊，城市空气污染是主要成因，需专业清洁处理。',
            },
            {
                'component': components['CJ-MENCHUANG-01'], 'type': '腐朽', 'severity': '轻微',
                'check_date': datetime.date(2024, 7, 15),
                'detail': '木雕隔扇下槛及门框底部腐朽，腐朽深度约8mm，木雕纹饰部分细节缺损，需做防腐处理及局部复原。',
            },
            # 岳阳楼
            {
                'component': components['YL-ZHU-01'], 'type': '开裂', 'severity': '一般',
                'check_date': datetime.date(2023, 5, 8),
                'detail': '底层楠木柱东侧出现顺纹裂缝，长约200cm，最宽处约12mm，深约35mm，位于受拉侧，需填缝加固处理。',
            },
            {
                'component': components['YL-FANG-01'], 'type': '腐朽', 'severity': '轻微',
                'check_date': datetime.date(2024, 4, 18),
                'detail': '南向额枋东段端头卯口处出现腐朽，腐朽深度约20mm，彩绘层脱落，已影响榫卯连接强度。',
            },
        ]
        # 修复上面的typo (documents -> datetime)
        disease_objs = []
        for d in diseases_data:
            obj, _ = Disease.objects.get_or_create(
                component=d['component'],
                type=d['type'],
                check_date=d['check_date'],
                defaults=d,
            )
            disease_objs.append(obj)
        self.stdout.write(f'  病害: {len(disease_objs)} 条')

        # ── 5. 修缮 ──────────────────────────────────────────
        def get_disease(comp_code, dtype, ddate):
            try:
                return Disease.objects.get(component=components[comp_code], type=dtype, check_date=ddate)
            except Disease.DoesNotExist:
                return None

        op_admin  = users['admin']
        op_zhang  = users['zhang_wei']
        op_li     = users['li_fang']
        op_wang   = users['wang_jun']
        op_chen   = users['chen_mei']

        repairs_data = [
            {
                'component': components['TH-ZHU-01'],
                'disease': get_disease('TH-ZHU-01', '腐朽', datetime.date(2023, 4, 15)),
                'method': '防腐处理',
                'operator': op_zhang,
                'date': datetime.date(2023, 5, 20),
                'remark': '对腐朽部位进行清除，涂刷环保型硼类防腐剂两遍，外包桐油麻布防护。施工期间对周边区域临时封闭。验收合格。',
            },
            {
                'component': components['TH-ZHU-01'],
                'disease': get_disease('TH-ZHU-01', '开裂', datetime.date(2024, 3, 10)),
                'method': '填补',
                'operator': op_li,
                'date': datetime.date(2024, 4, 5),
                'remark': '采用环氧树脂胶泥填充裂缝，表面用木质腻子找平，按原彩绘图案补绘。材料经文物部门审批。',
            },
            {
                'component': components['TH-LIANG-01'],
                'disease': get_disease('TH-LIANG-01', '开裂', datetime.date(2023, 6, 8)),
                'method': '加固',
                'operator': op_admin,
                'date': datetime.date(2023, 8, 15),
                'remark': '裂缝两端钻孔注射环氧树脂，安装钢箍2道，外包碳纤维布加固。施工由中国文物保护技术协会认证单位承担，全程监理。',
            },
            {
                'component': components['TH-WUMIAN-01'],
                'disease': get_disease('TH-WUMIAN-01', '脱落', datetime.date(2024, 8, 22)),
                'method': '替换',
                'operator': op_wang,
                'date': datetime.date(2024, 9, 10),
                'remark': '按原制规格补配黄色琉璃瓦35块，更换松动瓦件，重新勾缝，台风季前完成验收。瓦件由故宫专用窑口烧制。',
            },
            {
                'component': components['TH-DOUGONG-01'],
                'disease': get_disease('TH-DOUGONG-01', '腐朽', datetime.date(2024, 5, 18)),
                'method': '防腐处理',
                'operator': op_li,
                'date': datetime.date(2024, 6, 25),
                'remark': '清除腐朽层，用ACQ防腐剂处理后以环氧树脂填补，表面重新施地仗彩绘。所用材料及工艺经专家委员会论证。',
            },
            {
                'component': components['YX-ZHU-01'],
                'disease': get_disease('YX-ZHU-01', '虫蛀', datetime.date(2023, 7, 14)),
                'method': '防虫处理',
                'operator': op_zhang,
                'date': datetime.date(2023, 8, 5),
                'remark': '白蚁防治：使用灭蚁灵饵剂法，在柱周围埋置10个饵站，同时对蛀蚀部位注射吡虫啉药液。处理后3个月复查未见活蚁。',
            },
            {
                'component': components['YX-MENCHUANG-01'],
                'disease': get_disease('YX-MENCHUANG-01', '腐朽', datetime.date(2024, 2, 28)),
                'method': '替换',
                'operator': op_li,
                'date': datetime.date(2024, 4, 10),
                'remark': '拆除腐朽下槛及受损窗格，按原制以上等红木重新制作安装，彩绘工艺参照历史档案修复，新构件经做旧处理与原貌协调。',
            },
            {
                'component': components['MT-ZHU-01'],
                'disease': get_disease('MT-ZHU-01', '变形', datetime.date(2022, 8, 12)),
                'method': '加固',
                'operator': op_chen,
                'date': datetime.date(2023, 7, 1),
                'remark': '此次修缮属国家文物局重点项目。采用预应力碳纤维绑扎加固，内注环氧树脂，在柱外侧安装可逆性钢制支撑架。施工全程三维监测。',
            },
            {
                'component': components['MT-DOUGONG-01'],
                'disease': get_disease('MT-DOUGONG-01', '缺失', datetime.date(2022, 11, 3)),
                'method': '替换',
                'operator': op_wang,
                'date': datetime.date(2023, 9, 20),
                'remark': '依据辽代建筑规制及同类遗存图样，以东北红松补配散斗2件、耍头1件，并对其余开裂构件进行填补加固。构件制作由木作专家全程指导。',
            },
            {
                'component': components['CQ-QIANG-01'],
                'disease': get_disease('CQ-QIANG-01', '开裂', datetime.date(2022, 6, 10)),
                'method': '加固',
                'operator': op_admin,
                'date': datetime.date(2022, 7, 15),
                'remark': '一期紧急加固：外侧安装型钢临时支撑框架，裂缝注浆处理。二期将在勘察设计方案审批后进行夯土墙整体修缮。',
            },
            {
                'component': components['CQ-ZHU-01'],
                'disease': get_disease('CQ-ZHU-01', '腐朽', datetime.date(2023, 4, 2)),
                'method': '替换',
                'operator': op_zhang,
                'date': datetime.date(2023, 6, 30),
                'remark': '对柱脚腐朽段约80cm进行墩接处理，新材选用同规格进口橡木并做防腐预处理，墩接采用传统燕尾榫工艺，外以铁箍加固。',
            },
            {
                'component': components['DY-QIANG-01'],
                'disease': get_disease('DY-QIANG-01', '开裂', datetime.date(2023, 3, 25)),
                'method': '填补',
                'operator': op_wang,
                'date': datetime.date(2023, 5, 12),
                'remark': '裂缝清理后注入水硬性石灰砂浆，采用传统工艺配方，与原砖材色泽相近。施工后进行为期6个月的监测，裂缝无扩展趋势。',
            },
            {
                'component': components['DY-QIANG-02'],
                'disease': get_disease('DY-QIANG-02', '渗水', datetime.date(2023, 9, 15)),
                'method': '防水处理',
                'operator': op_li,
                'date': datetime.date(2023, 11, 8),
                'remark': '查明渗水根源为上层排水沟堵塞，疏通排水后对内墙面做防水砂浆粉刷，表面涂憎水剂。清除盐碱析出物后重新勾缝。',
            },
            {
                'component': components['QN-WUMIAN-01'],
                'disease': get_disease('QN-WUMIAN-01', '脱落', datetime.date(2023, 12, 20)),
                'method': '替换',
                'operator': op_chen,
                'date': datetime.date(2024, 2, 18),
                'remark': '更换脱落及松动蓝色琉璃瓦47块，新瓦由专用窑口按清代规制烧制，釉色经色差仪比对验收。全面清理瓦垄，重新铺设防水层。',
            },
            {
                'component': components['CJ-QIANG-01'],
                'disease': get_disease('CJ-QIANG-01', '污染', datetime.date(2023, 8, 10)),
                'method': '清洁',
                'operator': op_zhang,
                'date': datetime.date(2023, 10, 5),
                'remark': '使用软毛刷配合中性清洗液对砖雕表面进行逐层清洁，严禁使用酸碱性清洗剂，清洗后涂刷微晶蜡保护层，修复效果良好。',
            },
            {
                'component': components['YL-ZHU-01'],
                'disease': get_disease('YL-ZHU-01', '开裂', datetime.date(2023, 5, 8)),
                'method': '填补',
                'operator': op_wang,
                'date': datetime.date(2023, 7, 22),
                'remark': '楠木柱裂缝填充：先以桐油麻刀灰打底，再以木质腻子分层填补，表面重新涂刷传统大漆，颜色与周边一致。验收合格。',
            },
            # 预防性修缮（无关联病害）
            {
                'component': components['TH-TAIJI-01'],
                'disease': None,
                'method': '清洁',
                'operator': op_zhang,
                'date': datetime.date(2024, 10, 1),
                'remark': '国庆前例行清洁维护：清洗台基汉白玉石面，清除苔藓及污垢，对轻微风化区域涂刷有机硅防水剂，属于预防性保养措施。',
            },
            {
                'component': components['MT-CHEN-01'],
                'disease': None,
                'method': '防腐处理',
                'operator': op_li,
                'date': datetime.date(2024, 5, 30),
                'remark': '对飞椽端部进行防腐涂刷，材料使用环保水性防腐剂，并在端部包裹铜皮防水帽，属于预防性维护措施。',
            },
        ]

        repair_count = 0
        for r in repairs_data:
            _, created = Repair.objects.get_or_create(
                component=r['component'],
                method=r['method'],
                date=r['date'],
                defaults=r,
            )
            if created:
                repair_count += 1
        self.stdout.write(f'  修缮: {repair_count} 条（已存在的跳过）')

        self.stdout.write(self.style.SUCCESS('\n[OK] 数据填充完成！'))
        self.stdout.write(f'  管理员账号: admin / admin123')
