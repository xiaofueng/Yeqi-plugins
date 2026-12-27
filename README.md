# FufuLauncher 插件商城静态源

由 `tools/build_store_repo.py` 生成，供 FufuLauncher 1.7.3.7 的插件商城使用。

- `plugins/list.json`：插件列表（4 个插件）
- `plugins/categories.json`：分类
- `plugins/lua/<id>.lua`：一键安装脚本（`install.download_plugin("<id>")`）
- `plugins/files/<id>.zip`：插件包

启动器中对应的地址：
- list: `https://raw.githubusercontent.com/xiaofueng/fufu-plugins/main/plugins/list.json`
- categories: `https://raw.githubusercontent.com/xiaofueng/fufu-plugins/main/plugins/categories.json`

更新插件包后请重新运行生成脚本（会刷新 `file_hash` / `lua_hash` / `size_bytes`）。
