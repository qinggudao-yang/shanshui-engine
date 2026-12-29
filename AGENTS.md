# 给 AI 的工作顺序

这个仓库是地图框架。示例选本在 `editions/sample/edition.json`。不要把网上找到的整篇文章、歌词或教材直接写进仓库，除非使用者确认自己有权保存和展示。

1. 先读 [docs/import.md](docs/import.md) 和 `editions/sample/edition.json`。
2. 按使用者的主题搜集材料，整理成新的 `editions/<名字>/edition.json`。
3. 分组名和作品标题必须各自唯一。地图标题不超过 12 个字。
4. 地图上的 `lines` 只放短句。长文放进 `prose`，并把 `reading` 设为 `prose`。
5. 每个选本使用新的 `storagePrefix`，例如 `yun.topic.1.`。
6. 运行 `python build.py --edition <名字>`。若提示竖排无法避开碰撞，拆分组或缩短标题后再构建。
7. 打开生成的 HTML，确认能搜索、能点开阅读。
8. 不要改 `src/engine/`、`src/render/`、`src/theme/` 来迁就某一篇文字。
