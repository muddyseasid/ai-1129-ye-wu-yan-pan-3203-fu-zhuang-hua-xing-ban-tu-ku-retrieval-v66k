# 服装花型版图库检索深度登记

- 领域：AI/ML - 搜索与推荐
- 规模：小型
- 使用者与场景：品牌面料开发员寻找可在指定地区和档期投产的历史花型。

## 功能模块

| 模块 | 使用者动作 | 入口 | 核心文件 | 测试 |
|---|---|---|---|---|
| M1 花型采办单 | 核验渠道地域、颜色和商业下单窗口 | `GET /api/module/motif_brief` | `src/pattern_rights/motif_brief/brief.py` `src/pattern_rights/motif_brief/service.py` `src/pattern_rights/motif_brief/contracts.py` | `tests/test_motif_brief.py` |
| M2 花型版次履历 | 隔离未登记及同版有冲突的图样 | `GET /api/module/pattern_versions` | `src/pattern_rights/pattern_versions/register.py` `src/pattern_rights/pattern_versions/service.py` `src/pattern_rights/pattern_versions/contracts.py` | `tests/test_pattern_versions.py` |
| M3 纹样关键词和色族召回 | 按标题词、主题标签及粗色族索引找候选 | `GET /api/module/palette_index` | `src/pattern_rights/palette_index/postings.py` `src/pattern_rights/palette_index/service.py` `src/pattern_rights/palette_index/contracts.py` | `tests/test_palette_index.py` |
| M4 销售地域授权裁决 | 核验版次、授权冻结及覆盖全销售窗口 | `GET /api/module/territory_rights` | `src/pattern_rights/territory_rights/rights.py` `src/pattern_rights/territory_rights/service.py` `src/pattern_rights/territory_rights/contracts.py` | `tests/test_territory_rights.py` |
| M5 色卡感知距离 | 将 sRGB 转 Lab 后做不同色位的最小匹配 | `GET /api/module/swatch_distance` | `src/pattern_rights/swatch_distance/color_difference.py` `src/pattern_rights/swatch_distance/service.py` `src/pattern_rights/swatch_distance/contracts.py` | `tests/test_swatch_distance.py` |
| M6 授权采办建议 | 排名去重复谱系并保留完整授权与色差证据 | `GET /api/module/license_shortlist` | `src/pattern_rights/license_shortlist/docket.py` `src/pattern_rights/license_shortlist/service.py` `src/pattern_rights/license_shortlist/contracts.py` | `tests/test_license_shortlist.py` |
| M7 同季打样排程 | 按打样截止日在共享授权额度上排多订单，冻结已发布单并给出暂缓理由 | `GET /api/schedule/replay/{case_key}` `POST /api/schedule/run` | `src/pattern_rights/proofing_schedule/planner.py` `src/pattern_rights/proofing_schedule/ledger.py` `src/pattern_rights/proofing_schedule/contracts.py` `src/pattern_rights/schedule_pipeline.py` | `tests/test_proofing_schedule.py` `tests/test_schedule_api.py` |

## 陷阱登记

| TRAP | 现象 | 朴素实现会怎样 | 本项目处理 | 处理位置 | 测试 |
|---|---|---|---|---|---|
| TRAP-42 | 在查询之后才补登图样 | 使用未来版本或未来授权 | 冻结图样核准和登记时间 | `src/pattern_rights/pattern_versions/register.py` | `tests/test_pattern_versions.py::test_pending_swatch_revision_not_ranked` |
| TRAP-25 | 两个花型同版报价冲突 | 按导入顺序任选一份 | 隔离该版图样及证据 | `src/pattern_rights/pattern_versions/register.py` | `tests/test_pattern_versions.py::test_colour_library_conflict_is_explicit` |
| TRAP-50 | 颜色分和词匹配分尺度不同 | 分数直接拼接被大尺度字段主导 | 双路倒数秩独立融合 | `src/pattern_rights/palette_index/postings.py` | `tests/test_palette_index.py::test_fusion_stable_when_text_scale_changes` |
| TRAP-52 | 供应商重排色板编号 | 按数组位置比较制造虚假的色差 | 用无重复的最小和匹配消除标号影响 | `src/pattern_rights/swatch_distance/color_difference.py` | `tests/test_swatch_distance.py::test_reversing_order_of_swatch_ids_preserves_colour_distance` |
| TRAP-43 | 未提交明确的样色 | 空色向量会除零或产生虚假完全匹配 | 平均色差明确返回未定义状态 | `src/pattern_rights/swatch_distance/color_difference.py` | `tests/test_swatch_distance.py::test_empty_palette_returns_undefined_distance_not_nan` |
| TRAP-53 | 另一市场采办单使用不同色板 | 跨请求共享归一统计会让第一单排名变化 | 请求时单独构建词与颜色证据 | `src/pattern_rights/license_shortlist/docket.py` | `tests/test_license_shortlist.py::test_unrelated_order_does_not_change_pattern_ranks` |
| TRAP-61 | 临近截止的先接单耗光后面单唯一可用的授权 | 纯按截止日先到先得，后续单无解 | 前瞻标记后续单唯一授权为受保护；紧迫单有替代时让出，走投无路才占用并留痕 | `src/pattern_rights/proofing_schedule/planner.py` | `tests/test_proofing_schedule.py::test_urgent_order_with_alternatives_yields_protected_license` `tests/test_proofing_schedule.py::test_urgent_order_with_no_alternative_consumes_protected_license` |
| TRAP-62 | 一张单跨多市场复用同一授权 | 按销售组合逐条扣额度导致重复占用 | 同单内授权去重，按订单用量只扣一次 | `src/pattern_rights/proofing_schedule/planner.py` | `tests/test_proofing_schedule.py::test_normal_batch_arranges_every_order_within_shared_quota` |
| TRAP-63 | 重算时授权已失效 | 收回已发布布厂单的额度或继续向新单开放失效授权 | 已发布单冻结保留占用，失效授权移出可分配池，仅重算未发单 | `src/pattern_rights/proofing_schedule/ledger.py` | `tests/test_proofing_schedule.py::test_expired_license_is_recomputed_but_dispatched_order_is_frozen` |
| TRAP-64 | 同一批反复重跑 | 每次重跑叠加扣减，额度被成倍占用 | 每轮从空台账加历史冻结占用重建，规范化 JSON 决定 run_id，重放幂等 | `src/pattern_rights/schedule_pipeline.py` `src/pattern_rights/proofing_schedule/planner.py` | `tests/test_proofing_schedule.py::test_rerun_same_batch_is_idempotent_and_does_not_double_book` |
| TRAP-65 | 授权未覆盖整段销售期 | 只要授权与窗口有交集就排产 | 复用全窗口覆盖裁决，覆盖不全的版次不进可选项，无选项则暂缓 | `src/pattern_rights/proofing_schedule/planner.py` | `tests/test_proofing_schedule.py::test_version_without_full_window_license_is_never_offered` |
