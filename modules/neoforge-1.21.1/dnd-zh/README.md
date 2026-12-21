# Motiquies · 机械动力：梦想与欲望 简体中文 1.0.0

适用 Minecraft 1.21.1 NeoForge，客户端已装 DnDesires 2.3a-BETA，JEI 19.44.0.403。原模组及其资源不随本项目分发。补丁不替换原 JAR，不添加配方或物品。原项目见 [Modrinth](https://modrinth.com/version/bqMxf6Ua)。

## 安装二选一

- 推荐使用 motiquies-dnd-zh-1.0.0.jar。关闭游戏，打开当前实例的 mods 文件夹，将文件放入，保留原版 DnDesires。再次启动并选择简体中文。在 JEI 输入 `@梦想`、`@dnd` 或 `@dream`，可结合中文物品名，如 `@梦想 液压机`。不需要给服务端安装。
- 只装资源时，将 DnDesires-zh_CN-1.0.0.zip 保持压缩状态放进当前实例 resourcepacks，在游戏中启用并排在其他汉化包之上。用 `@dnd` 筛选模组。资源包本身不修改 JEI 的模组名检索。
- 移除时只取出本补丁文件，重新启动。原模组仍需保留。全局文字为简中时请搜索“鼓风机”，英文名称 press 不是中文索引中的物品名。

## 范围与构建

英文文件 130 键，其中 128 键由补丁翻译，纸壳包裹与稀有包裹沿用 Create 的两个共享键。另外包含创造栏名称、检索名称、四种风扇配方说明键。原 JAR 未提供独立的思索语言文件。开发者硬编码的配置注释不在此范围。

使用 Python 3.11+、JDK 21 和含 NeoForge 21.1.248 客户端及 Sponge Mixin 0.8.7 的开发 classpath 目录。命令的四项参数依次指向 javac、编译依赖目录、原版模组 JAR、输出目录。

```
python build.py /path/to/javac /path/to/sdk /path/to/DnDesires-1.21.1-2.3a-BETA.jar /path/to/out
```

输入 JAR 校验 SHA-256 为 d3f7f2384e8327c81671f2d48df15a0bba98ef04b727a430079cfc9145a7a379。生成 JAR 和纯资源 ZIP，二者共用一份语言表。JEI 适配仅在客户端读取该模组的名称时追加简中检索词。没有修改模组 ID、存档、网络协议或任何其他模组的元数据。
