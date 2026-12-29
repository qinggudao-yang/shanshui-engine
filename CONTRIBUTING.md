# 贡献

先运行：

```bash
npm ci
npm run check
npm test
python -m unittest discover -s tests
python build.py
```

新选本放在 `editions/<名字>/edition.json`，格式见 [docs/import.md](docs/import.md)。不要提交你没有权利再发布的正文。

改渲染或交互时，保持 `npm test` 里的架构检查通过。
