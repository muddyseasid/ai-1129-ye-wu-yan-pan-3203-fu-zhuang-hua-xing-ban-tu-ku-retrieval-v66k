# 服装花型版图库检索

品牌面料开发员用它寻找可在指定地区和档期投产的历史花型。标签召回与感知颜色距离，授权地域、渠道与发行窗口裁剪。内置单据为确定性模拟数据，包含常规单据、边界单据和零结果单据。

```sh
docker compose up --build -d
docker compose exec -T app python -m pattern_rights.cli replay normal
docker compose exec -T app python -m pattern_rights.cli inspect palette_index --case edge
docker compose exec -T app pytest -q
```

提供命令行及 HTTP 接口。 `http://127.0.0.1:18242/docs` 可查看离线接口索引，`/openapi.json` 提供完整接口描述。

- `GET /api/replay/normal` 回放默认单据。`edge` 和 `empty` 分别用于验证异常和零结果。
- `GET /api/module/<模块目录名>` 返回模块证据。通过 `case_key` 指定样例。
- `POST /api/run` 接受与 `sample_data/cases.json` 任一单据同形的 JSON。
- `GET /api/export/normal.csv` 导出候选，`.json` 下载全链路证据，`.jsonl` 导出逐项决策。

同季打样排程在共享授权额度上为多张订单安排版次（M7），样例见 `sample_data/schedules.json`：

```sh
python -m pattern_rights.cli schedule normal     # 回放排程批次：安排/暂缓/冻结台账
python -m pattern_rights.cli schedule edge       # 紧迫单与后续单争抢唯一授权
python -m pattern_rights.cli schedule empty      # 授权失效重算，已发布厂单冻结
python -m pattern_rights.cli schedule-run batch.json
```

- `GET /api/schedule/cases` 列出排程批次。
- `GET /api/schedule/replay/normal` 回放排程，`edge`、`empty` 同理。
- `POST /api/schedule/run` 接受完整排程批次（`orders`/`licenses`/`dispatched`）。
- 响应含 `arranged`（已排，附版次与授权证明）、`held`（暂缓理由与考虑过的版次）、`frozen`（已发布厂冻结单）和 `ledger`（每个授权的额度/已用/剩余）。

[业务规格](docs/SPEC.md) · [模块与回归清单](docs/DEPTH.md)
