# 小度智能家居 · Home Assistant 集成

由**百度小度团队官方开发和维护**。通过百度账号授权，将「小度」App 中已绑定的智能家居设备和场景接入 Home Assistant，用于状态查看、设备控制和自动化。

这是小度提供的 Home Assistant **自定义集成**，不是 Home Assistant 核心内置集成。目前支持中国大陆，最低支持 Home Assistant **2026.3.0**。

[最新版本](https://github.com/xiaodu-open/xiaodu-HA/releases/latest) · [问题反馈](https://github.com/xiaodu-open/xiaodu-HA/issues) · [English](#english)

## 从 v3.x 或更早版本升级

**需要重新添加集成并授权。** 从 v4.0.0 起，Xiaodu 的集成标识（domain）由 `xiaodu` 改为 `xiaodu_mcp`，避免与 `RockJesus/ha-xiaodu` 写入同一目录。显示名称仍为 **Xiaodu**，旧配置不会自动迁移。

1. 先备份 Home Assistant，记下相关实体 ID、自动化和仪表盘引用。
2. 如果之前通过 HACS 自定义仓库或手动安装了 `xiaodu-open/xiaodu-HA`，先在「设备与服务」中停用旧版配置条目，避免重复轮询。请勿删除其他项目使用的 `custom_components/xiaodu` 目录。
3. 按下方说明安装新版，重启 Home Assistant，重新添加 **Xiaodu** 并完成百度授权。检查实体 ID 和自动化引用，确认新设备可用后再移除本项目的旧配置条目。

## 安装与授权

开始前，请先在「小度」App 中绑定设备，并确保 Home Assistant 可以访问百度授权和小度云服务。

### 通过 HACS / Marketplace 安装

1. **Home Assistant 2026.11 及以上**：打开「设置 → Marketplace → 从链接添加（Add from link）」，输入 `https://github.com/xiaodu-open/xiaodu-HA`。如有提示，先连接 GitHub；如需选择类型，选「Integration（集成）」。
2. **Home Assistant 2026.3–2026.10**：配置 HACS 后，打开「HACS → ⋮ → 自定义仓库」，添加同一地址，类型选择「Integration（集成）」。
3. 找到 **Xiaodu**，核对仓库来源为 `xiaodu-open/xiaodu-HA`，下载最新正式版。安装后如有重启提示，请先重启 Home Assistant。

[默认目录收录申请](https://github.com/hacs/default/pull/16437)尚未完成，请先通过自定义仓库安装。

### 手动安装

从[正式版本页面](https://github.com/xiaodu-open/xiaodu-HA/releases/latest)下载源码包，将其中的 `custom_components/xiaodu_mcp` 文件夹复制到 Home Assistant 配置目录的 `custom_components/` 下。确认路径为 `<HA 配置目录>/custom_components/xiaodu_mcp/manifest.json`，然后重启 Home Assistant。

### 添加集成

1. 打开「设置 → 设备与服务 → 添加集成」，搜索 **Xiaodu**。
2. 按页面提示前往百度授权页，使用「小度」App 对应的百度账号登录并同意授权。
3. 返回 Home Assistant，等待设备和场景同步。如果有多个 HA 实例，请确认授权回到刚才发起配置的实例。

默认安装使用小度提供的百度 OAuth 授权服务，无需自行申请 OAuth 应用、填写应用密钥或修改源码。请仅在百度官方授权页面登录，不要在 Issue 或日志中公开授权码、回调链接或令牌。

## 支持的设备与能力

实际功能取决于设备型号、设备上报能力与小度云服务支持范围。

| 小度设备或功能 | HA 平台 | 常见能力 |
| --- | --- | --- |
| 灯具、调光面板 | `light` | 开关、亮度、色温（支持时为 2700–6500 K） |
| 窗帘、卷帘、百叶、开窗器 | `cover` | 开合、位置百分比、百叶角度 |
| 空调；支持调温的地暖、热水器等 | `climate` | 开关、目标温度、可用模式和风速 |
| 风扇、塔扇 | `fan` | 开关、风速 |
| 开关、插座、音箱及部分家电 | `switch` | 开关；音箱不提供播放、音量或静音控制 |
| 温湿度、空气质量、电量等 | `sensor` | 只读状态 |
| 「小度」App 场景 | `scene` | 可在 Home Assistant 中手动或通过自动化触发 |

目前不提供 RGB 颜色、门锁上锁与解锁、扫地机吸力与水量、电视频道与红外按键、湿度设定或窗帘暂停。纯输入类按键、场景面板和旋钮不生成可控实体；多路开关在云端提供父子关系时，会将各路实体归到同一个设备下。

本集成通过云端控制，不支持局域网直连。设备状态默认每 10 秒拉取一次，场景列表每 5 分钟同步一次。部分控制会先在 HA 显示目标状态，再与云端同步；界面更新不代表设备已确认执行。

## 常见问题

- **找不到 Xiaodu**：核对仓库来源、安装路径和 `manifest.json`，重启 Home Assistant 后刷新浏览器。
- **设备没有同步或部分操作不可用**：先确认设备已绑定到当前授权账号，并在「小度」App 内可用。未支持的设备类型或功能不会显示为可控实体。
- **授权失效**：请按 Home Assistant 通知重新授权。重新授权更新现有配置条目，无需先删除集成。若是网络或云端服务暂时异常，请先检查连接后重试。
- **设备名称与位置重复**：如果多个设备的名称、房间、楼层完全相同，集成会拒绝该次控制。请在「小度」App 中调整名称或位置。
- **日志出现 `DEVICELIST status=21114`**：这是设备列表接口的用户级频率限制，不是 OAuth 失效。请稍后重试；如果同一账号在多个 HA 实例上同时使用，建议减少并行轮询。

## 反馈与许可

如需反馈，请在 [GitHub Issues](https://github.com/xiaodu-open/xiaodu-HA/issues) 附上 Home Assistant 版本、集成版本、设备类型和复现步骤。可附集成页面下载的诊断信息（设备和能力统计），请勿附授权信息或未脱敏的日志。

软件采用 [MIT 许可证](LICENSE)。该许可证不授予对小度名称、商标或品牌素材的使用权。

## English

**Xiaodu Smart Home for Home Assistant is developed and maintained by the official Baidu Xiaodu team.** It connects devices and scenes already linked in the Xiaodu app via Baidu OAuth. It is a custom integration, not part of Home Assistant Core. It supports mainland China and requires Home Assistant **2026.3.0** or later.

### Upgrading from v3.x or earlier

**Add the integration again and authorize it with Baidu.** Starting with v4.0.0, the domain changes from `xiaodu` to `xiaodu_mcp` to avoid overwriting `RockJesus/ha-xiaodu`. The display name remains **Xiaodu**. Existing configuration entries do not migrate automatically.

1. Back up Home Assistant and note entity IDs and references in automations and dashboards.
2. If you installed `xiaodu-open/xiaodu-HA` as a HACS custom repository or manually, disable its old entry in **Devices & services** to avoid duplicate polling. Do not delete `custom_components/xiaodu` if it belongs to another project.
3. Install the new version, restart Home Assistant, then add **Xiaodu** again and complete Baidu authorization. Check entity IDs and update any references before removing this project's old entry.

### Installation and setup

1. On Home Assistant 2026.11 or later, open **Settings → Marketplace → Add from link** and connect GitHub if prompted. On older supported versions, set up HACS and open **HACS → ⋮ → Custom repositories**.
2. Add `https://github.com/xiaodu-open/xiaodu-HA`, choose **Integration** if prompted, and install **Xiaodu**. Restart Home Assistant if prompted. The [default catalog application](https://github.com/hacs/default/pull/16437) is still pending.
3. Go to **Settings → Devices & services → Add integration → Xiaodu**. Follow the Baidu authorization flow with the account linked to your Xiaodu app.

To install manually, copy `custom_components/xiaodu_mcp` from the [latest release](https://github.com/xiaodu-open/xiaodu-HA/releases/latest) into the Home Assistant configuration directory's `custom_components/` folder, then restart.

The default setup uses Xiaodu's Baidu OAuth service. No OAuth application registration, application secret, or source-code changes are required. If Home Assistant asks you to reauthorize, follow its prompt rather than deleting the integration.

### Capabilities and support

The integration provides light, cover, climate, fan, switch, sensor, and scene entities based on device capabilities. RGB color and speaker media controls are not supported. It requires internet access to Xiaodu cloud services and does not provide local-only control. Device states are polled every 10 seconds by default; the scene list refreshes every 5 minutes. `DEVICELIST status=21114` indicates a per-user rate limit, not expired authorization.

Report issues on [GitHub](https://github.com/xiaodu-open/xiaodu-HA/issues) with your Home Assistant and integration versions and reproduction steps. Do not include authorization codes, tokens, or callback URLs. The software is licensed under [MIT](LICENSE); the license does not grant trademark rights.
