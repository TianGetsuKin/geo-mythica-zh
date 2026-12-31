# Geo Mythica 汉化维护

Steam 构建 20819808，汉化 r62。玩家请直接使用仓库 Releases 里的补丁。

`zh-CN.jsonl` 里的 8,641 条译文按游戏位置编排。另有 141 条界面或补充文字在 `additional.jsonl`。只修改 `zh`。同一句话出现在不同场合时，可以分别处理。保留行内控制符、占位符、换行和空格。原文或资源的 SHA-256 用于核对来源，不能代替游戏文件。

用 Python 3.10 或更高版本在本目录执行 `python compile_text.py text.json` 可生成按 ID 索引的中文表，供检索和后续构建使用。输出文件须尚不存在。程序会检查定位、指纹和常用控制符，不检查语气、字形和画面宽度。

## 生成场景文字

准备 r62 的原始汉化 ZIP，在独立 Python 环境执行

```sh
python -m pip install -r requirements.txt
python build.py r62.zip resources.assets
```

两份表里带 `at` 的 6,808 个位置写入 368 个场景资源。三个定位值依次是 Unity 对象号、带序号的 XML 路径和属性名。程序按属性位置写回中文，复核其他资源是否保持原样。请保留开场字幕的前导空格。

输出文件对应 `Geo Mythica_Data/resources.assets`。没有 `at` 的条目可编入索引，用于核对程序集文案、界面和字图。这里不重编 DLL、贴图或游戏程序。

原稿回建与 r62 同名文件逐字节一致，另在副本中验证了德雷克家离开提示的改词与回读。未运行游戏。
