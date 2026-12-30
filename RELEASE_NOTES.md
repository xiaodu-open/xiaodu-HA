# Xiaodu v4.0.0

**升级后需要重新添加集成并授权。** 本版本将 Home Assistant 集成标识从 `xiaodu` 改为 `xiaodu_mcp`，安装目录变为 `custom_components/xiaodu_mcp`，避免覆盖 `RockJesus/ha-xiaodu`。显示名称仍为 Xiaodu。

如果你通过 HACS 自定义仓库或手动安装了本项目的旧版，请先备份 Home Assistant，记下实体 ID，停用本项目的旧配置条目。安装新版并重启后，在「设置 → 设备与服务 → 添加集成」中重新添加 Xiaodu，按提示完成百度授权。旧配置不会自动迁移；请核对自动化和仪表盘引用，再移除旧条目。不要删除其他项目的文件。

新版已内置百度授权服务地址，无需修改源码或部署中转服务。

## English

**Breaking change: add Xiaodu again and authorize it with Baidu after upgrading.** The domain changes from `xiaodu` to `xiaodu_mcp`. The new `custom_components/xiaodu_mcp` directory avoids overwriting `RockJesus/ha-xiaodu`. The display name remains Xiaodu.

If you installed this project as a HACS custom repository or manually, back up Home Assistant, note your entity IDs, and disable this project's old entry before upgrading. After installing the new version and restarting Home Assistant, go to **Settings → Devices & services → Add integration → Xiaodu** and sign in again. Existing entries do not migrate automatically. Check automations and dashboards before removing the old entry. Do not delete another project's files.

The Baidu authorization endpoint is preconfigured. No source changes or self-hosted relay are required.
