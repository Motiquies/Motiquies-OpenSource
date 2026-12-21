# modules/server-mods/

运行源码重建类组件。当前主要目录：

- `tom-storage-performance/`：Tom Storage 的 182 个运行 Java 文件与三个原始纯回归
  测试（290 个类）。本目录提供源码与编译方法，**不产出可运行完整模组**；223 个
  运行资源（含 94 张 PNG，其中 3 张权利未闭合）仍在仓库外，资源重建缺口另见
  [docs/REPRODUCTION-GAPS.md](../../docs/REPRODUCTION-GAPS.md)。
  规范源码也以 `modules/neoforge-1.21.1/tom-storage-performance-runtime-source/`
  保存，两者内容相同；3.4.1 服务端缓存覆盖补丁由
  `tools/releases/side-builds-3.4.1/build-tom-341-server.py` 应用。

常用入口（在组件目录内执行）：

```text
python -B derive_compiler_inputs.py --sdk <SDK> --output <NEW_COMPILER_DIR>
python -B build.py --sdk <SDK> --api <API_DIR> --compiler-input-root <NEW_COMPILER_DIR> --jdk <JDK> --output <NEW_CLASS_BUILD>
```

两个输入锁文件 `dependencies.lock.json`、`compiler-profile/profile.json`、
`toolchain.lock.json` 和 `ACQUISITION.md` 说明依赖获取方式；所有下载和输出均在
仓库外进行。

返回[modules 索引](../README.md)。
