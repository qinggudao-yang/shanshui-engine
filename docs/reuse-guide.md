# 复用边界

`src/shared/`、`src/engine/`、`src/render/`、`src/theme/` 是底座。`src/app/`、`src/press/`、`src/winter/` 通过 `src/edition/` 读取当前选本。

新主题优先只新增 `editions/<名字>/edition.json`。只有节点层级或阅读方式本身要变时，才改绘制模块。

`src/poetry/` 仍是三级地图和阅读页的实现目录。目录名不表示选本必须是诗词。
