# 楪祈启动器 插件商城静态源

由 `tools/build_store_repo.py` 生成，供 YeqiLauncher 1.7.3.7 的插件商城使用。

- `plugins/list.json`：插件列表（4 个插件）
- `plugins/categories.json`：分类
- `plugins/lua/<id>.lua`：一键安装脚本（`install.download_plugin("<id>")`）
- `plugins/files/<id>.zip`：插件包
- `unlocker/`：主插件（YeqiPlugin / YeqiLauncher.UnlockerIsland）源码，含剧情加速 / 自动剧情补丁，说明见 `unlocker/README.md`
- [`docs/插件远程内容维护教程.md`](docs/插件远程内容维护教程.md)：插件联网内容（`plugins/dialog.json` / `plugins/unlock.json`）维护教程
- [`docs/插件远程内容速查卡.md`](docs/插件远程内容速查卡.md)：一页版速查卡
- `index.html`：官网首页（GitHub Pages 根页面）
- `status/`：服务状态总览页与可用性监控数据（`status/api/monitors.json`、`status/api/monitors/<id>.json`、`status/api/history.json`，由 `.github/workflows/status.yml` 每小时更新）
- `help/`：启动器「帮助文档」页面读取的目录（`help/docs-config.json`）与正文（`help/zh-CN/*.md`）

启动器中对应的地址：
- list: `https://raw.githubusercontent.com/xiaofueng/Yeqi-plugins/main/plugins/list.json`
- categories: `https://raw.githubusercontent.com/xiaofueng/Yeqi-plugins/main/plugins/categories.json`
- 官网: `https://xiaofueng.github.io/Yeqi-plugins/`
- 服务状态: `https://xiaofueng.github.io/Yeqi-plugins/status/`
- 可用性监控数据: `https://xiaofueng.github.io/Yeqi-plugins/status/api/monitors.json`
- 帮助文档: `https://xiaofueng.github.io/Yeqi-plugins/help/docs-config.json`
- 弹窗 / UID 检查: `https://xiaofueng.github.io/Yeqi-plugins/plugins/dialog.json` / `unlock.json`

更新插件包后请重新运行生成脚本（会刷新 `file_hash` / `lua_hash` / `size_bytes`）。

All actions taken by users while using this software and during the process of obtaining developer permissions, as well as any consequences arising from such actions (including but not limited to legal risks and breach of contract liabilities), are entirely borne by the users themselves. The developers of this software strictly prohibit the use of this software for any actions that violate applicable laws and regulations, undermine the fairness of games, violate third-party service terms (TOS), or infringe upon the legitimate rights of third parties. If users engage in any improper, non-compliant, or illegal activities using this software, such actions are solely at the users' own discretion and independent operation, and have no connection with the software or its developers. The developers strongly condemn such behavior and do not assume any direct or joint legal or financial responsibility for any improper actions of the users.
