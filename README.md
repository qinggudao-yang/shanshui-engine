# 山水引擎

一个可以漫游的离线地图框架。纸墨、字体、查找、回游、并读和点开阅读都在本地完成。仓库只带一份很短的示例选本，不包含任何专题正文。

用浏览器打开构建出的 `dist/index.html`，即可看到示例地图「纸上」。

## 构建

需要 Node.js 24、npm 和 Python 3.11 或更新版本。

```bash
npm ci
npm run check
npm test
python build.py
```

新主题写成 `editions/<名字>/edition.json`，然后：

```bash
python build.py --edition <名字>
```

页面写到 `dist/<名字>.html`。坐标由构建自动生成。

## 给人和给 AI

- [导入说明](docs/import.md)：选本格式、排版边界和版权注意。
- [给 AI 的工作顺序](AGENTS.md)：先读仓库，再整理文字，再导入，再打开页面。
- [架构](docs/engine.md)：空间、渲染和分层。

`src/poetry/` 是页面绘制与三级节点的实现目录，名字来自最初的诗词产品。新选本通过 `src/edition/` 接入，不必改渲染内核。

## 许可

代码采用 [MIT](LICENSE)。内嵌字体采用 SIL Open Font License 1.1，许可文本在 [licenses](licenses)。示例选本的文字与代码一同以 MIT 提供。导入自己的文字前，请确认你有权保存和展示那些文字。

| 字体 | 许可 |
| --- | --- |
| 朱雀仿宋、龙藏、马善政、志莽行、霞鹜文楷、站酷小薇、思源宋体、刘建毛草、齐伋体、霞鹜臻楷 | 各自的 OFL 文本 |
| 活字仿宋、康熙刻本、正楷 | [huotype](licenses/huotype-OFL.txt)、[kxi](licenses/kxi-OFL.txt)、[chankai](licenses/chankai-OFL.txt) |
