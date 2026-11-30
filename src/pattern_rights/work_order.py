CODE = '3203'
PROJECT = '服装花型版图库检索'
ROLE = '品牌面料开发员'
UI = False
MODULES = {'motif_brief': {'name': 'motif_brief',
                 'label': '花型采办单',
                 'purpose': '核验渠道地域、颜色和商业下单窗口',
                 'core': 'brief.py'},
 'pattern_versions': {'name': 'pattern_versions',
                      'label': '花型版次履历',
                      'purpose': '隔离未登记及同版有冲突的图样',
                      'core': 'register.py'},
 'palette_index': {'name': 'palette_index',
                   'label': '纹样关键词和色族召回',
                   'purpose': '按标题词、主题标签及粗色族索引找候选',
                   'core': 'postings.py'},
 'territory_rights': {'name': 'territory_rights',
                      'label': '销售地域授权裁决',
                      'purpose': '核验版次、授权冻结及覆盖全销售窗口',
                      'core': 'rights.py'},
 'swatch_distance': {'name': 'swatch_distance',
                     'label': '色卡感知距离',
                     'purpose': '将 sRGB 转 Lab 后做不同色位的最小匹配',
                     'core': 'color_difference.py'},
 'license_shortlist': {'name': 'license_shortlist',
                       'label': '授权采办建议',
                       'purpose': '排名去重复谱系并保留完整授权与色差证据',
                       'core': 'docket.py'}}
