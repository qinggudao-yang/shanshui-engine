# 导入一个新选本

框架负责纸墨、漫游、查找和阅读页。你只提供文字。

## 文件

复制 `editions/sample/edition.json` 到 `editions/<名字>/edition.json`。`id` 必须与目录名相同，只能用小写字母、数字和连字符。

```json
{
  "id": "notes",
  "title": "页边",
  "storagePrefix": "yun.notes.1.",
  "openingTitle": "开卷",
  "openingAuthor": "入门",
  "reading": "prose",
  "groups": [
    {
      "name": "入门",
      "era": "示例",
      "works": [
        {
          "title": "开卷",
          "lines": ["地图上的短句"],
          "prose": ["点开以后阅读的段落。"]
        }
      ]
    }
  ]
}
```

然后运行 `python build.py --edition notes`。

## 规则

- 分组名不能重复，作品标题不能重复。打开页面时按名称查找，重名只会留下先出现的一项。
- `openingTitle` 和 `openingAuthor` 必须能在选本里找到。
- 地图标题不超过 12 个字。完整题目可以放进 `prose` 的第一段。
- `lines` 是地图上的短句。省略时，构建会用 `cue` 或标题的前 8 个字。
- `prose` 是点开后的段落。有段落时，把 `reading` 设为 `prose`，阅读页按横排读正文。
- `storagePrefix` 必须以点结尾，并且不要和其他选本重复。
- 横屏和竖屏坐标由构建生成。条目数量变化后重新构建即可。

## 排不下的时候

构建若报告竖排布局无法避开碰撞，减少单组里的作品数，或把大组拆开。地图标题保持短，长句不要放进 `lines`。

## 文字从哪里来

先确认权利，再写入选本。公开网页上能搜到的全文，不等于可以随仓库再发布。更稳妥的做法是写自己的摘要、条目和阅读线索，并在段落里注明来源。
