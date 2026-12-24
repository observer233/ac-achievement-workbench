<p align="center"><img src="docs/brand.svg" alt="AC Achievement Workbench" width="850"></p>

# 刺客信条 · 成就工作台

**面向 Steam / Ubisoft Connect 的本地成就缓存检查与编辑工具。**

[**下载**](https://github.com/observer233/ac-achievement-workbench/releases) · [适配矩阵](docs/compatibility.md) · [图文教程](#图文教程) · [反馈问题](https://github.com/observer233/ac-achievement-workbench/issues/new/choose)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](docs/languages/README.zh-TW.md) · [日本語](docs/languages/README.ja.md) · [한국어](docs/languages/README.ko.md) · [Français](docs/languages/README.fr.md)

[Deutsch](docs/languages/README.de.md) · [Español](docs/languages/README.es.md) · [Português (Brasil)](docs/languages/README.pt-BR.md) · [Русский](docs/languages/README.ru.md) · [Italiano](docs/languages/README.it.md) · [Türkçe](docs/languages/README.tr.md)

以上为项目介绍与入门说明的多语言版本；目前软件界面支持简体中文、英文两种语言。

它不依赖游戏进程注入，也不需要登录账号。项目的目标是把过去需要手动分析二进制缓存的操作，整理为可检查、可预览、可备份的桌面工作流。

## v0.3.0-beta 新增：免安装 Steam 模式

[完整免安装模式图文教程](docs/tutorials/v0.3.0-beta/guide.zh-CN.md) · [最新发布页](https://github.com/observer233/ac-achievement-workbench/releases/tag/v0.3.0-beta)

选中未安装的游戏，点击「免安装 Steam 模式」。窗口识别本机历史登录 SteamID64、显示安装状态及成就权限；主动确认短时会话后核对真实登录账号、AppID、在线状态与许可证，尝试读取 Steam 实际成就。只有已确认未解锁且权限为 0 的成就才允许提交。受保护及未知权限禁止提交，不分发 Valve DLL。

**英灵殿：** 已检查的本机 schema 包含 94 项受保护成就，新增 93、94 权限均为 2，无法通过本模式直接提交。没有经验证的 Ubisoft 免安装同步机制。下文 v0.2.0 八步教程仍适用于原缓存模式。真实线上会话、解锁与同步未验证。

![免安装模式入口](docs/tutorials/v0.3.0-beta/02-mode.png)

![英灵殿权限说明](docs/tutorials/v0.3.0-beta/04-permissions.png)

## 下载版本

| 格式 | 适用情况 |
| --- | --- |
| `windows-x64.msi` | 标准 Windows 安装、开始菜单及卸载 |
| `windows-x64.exe` | 单文件，双击使用 |
| `windows-x64-portable.zip` | 便携版，附带使用说明 |
| `source.zip` | Python 3.12 源码、构建与测试 |

请从仓库的 [Releases](../../releases) 下载并核对 SHA-256 校验值。当前仅发布 Windows x64 版。首个公开版本属于 Beta，程序和 MSI 未进行商业代码签名，也没有逐代做真实账号的服务端同步测试。不要为运行程序关闭安全软件或忽略异常安全警告。

## 功能

- 自动识别 Steam 游戏库、Ubisoft Connect `.spool` 成就缓存和普通存档目录（普通存档始终只读）。
- 收录 21 个 Steam 游戏版本，其中 18 部作品包含 929 项公共 Steam 成就内部编号。
- 优先从本机 Steam schema 获取对应语言的真实成就名称和说明，也可主动获取公共 Steam 成就编号。
- 支持筛选、多选、自定义本地时间与批量时间间隔、编辑计划预览。
- 使用变长二进制记录解析器，不假设所有记录都是固定 12 字节。
- 导出独立副本、原始备份与 SHA-256 校验清单；直接写入需额外确认并检查文件是否已被客户端改变。
- 中文、英文界面可切换。

## 使用方法

1. 在 [Releases](https://github.com/observer233/ac-achievement-workbench/releases/tag/v0.3.0-beta) 下载 Windows x64 EXE，双击运行。
2. 正常启动一次目标游戏并退出客户端，扫描、选择正确账号的成就缓存。
3. 仅选择一项，确认 Steam 名称与 Ubisoft ID 的实际对应关系。
4. 输入本地时间，添加计划；单项间隔设为 0。
5. 核对计划、预览并导出副本，保留原始备份。
6. 选择「备份并写入选中缓存」，确认回读状态。写入本地不是 Steam 解锁。
7. 正常启动同一游戏，独立检查 Steam 成就页是否实际解锁。

[查看逐步图文教程及故障排查](docs/tutorials/v0.2.0-beta/guide.zh-CN.md)。

## 必须了解的限制

工具编辑的是本地同步缓存，**不是直接编辑 Steam 或 Ubisoft 服务器**。平台可能拒绝、忽略或覆盖这些数据，无法保证账号成就或服务器时间同步成功。Steam 官方接口提供解锁时间读取，但不存在受支持的通用历史时间写入参数。修改缓存可能违反平台规则，请自行确认授权、使用条件与后果。本地备份不能撤销已经同步到服务器的变化。

逐代支持情况见 [适配矩阵](docs/compatibility.md)。当前 929 项是公共成就定义数量，不是已在真实账号上测试成功的成就数量。

## 构建和测试

```powershell
py -3.12 -m unittest -v test_workbench.py test_steam_bridge.py
py -3.12 ac_workbench.py --lang zh
py -3.12 -m pip install -r requirements-build.txt
py -3.12 build_release.py
```

默认测试使用合成文件，不接触真实玩家账号。真实本机诊断需显式设置 `AC_WORKBENCH_TEST_LOCAL=1`。公开仓库不附带私人存档、账号缓存、令牌、用户目录或游戏图像资源；内置目录仅使用公共内部成就标识。

## 开源与反馈

原创代码采用 [MIT 许可证](LICENSE)。项目与 Ubisoft、Valve 无关，相关商标归各自权利人。原始技术参考及 Steam、Ubisoft 文档详见 [英文说明](README.md#sources-and-acknowledgments)。

欢迎帮助完善兼容性，但提交问题时不要上传真实存档、账号 ID、登录信息或私人路径。

## 图文教程

**[从下载到验证一项成就：完整中文图文教程](docs/tutorials/v0.2.0-beta/guide.zh-CN.md)**（八个步骤、每步配图、常见问题及恢复方法）。

对应 v0.2.0-beta。下图使用真实按钮名称、合成数据；不是成功激活 Steam 账号成就的实拍。关键区别：添加计划、导出副本都不改原缓存，只有备份并写入才执行本地变更。最终线上状态必须独立验证。

### 第 1 步：下载并运行

![Download the EXE / 下载程序](docs/tutorials/v0.2.0-beta/01-download.png)

### 第 2 步：确保游戏、账号和缓存确实存在

![Prepare the game and linked account / 准备游戏及绑定账号](docs/tutorials/v0.2.0-beta/02-prepare.png)

### 第 3 步：选择游戏和真正的成就缓存

![Find the actual cache / 找到正确的成就缓存](docs/tutorials/v0.2.0-beta/03-discover.png)

### 第 4 步：确定一条成就，并核对其映射

![Select and verify one achievement / 筛选并核对一项成就](docs/tutorials/v0.2.0-beta/04-select.png)

### 第 5 步：设置时间并加入计划

![Set time and add a plan / 设置时间并加入计划](docs/tutorials/v0.2.0-beta/05-plan.png)

### 第 6 步：先导出一次，确认记录和备份

![Preview and back up / 预览与备份](docs/tutorials/v0.2.0-beta/06-export.png)

### 第 7 步：将计划写入正确的本地缓存

![Apply and verify the local write / 写入本地缓存并回读](docs/tutorials/v0.2.0-beta/07-write.png)

### 第 8 步：检查是否真正激活到 Steam 账号

![Check Steam account status / 检查 Steam 账号成就状态](docs/tutorials/v0.2.0-beta/08-verify.png)


## 实验性同步（开发分支）

Steam 版英灵殿可在同步诊断中尝试通过本机已签名的 Ubisoft Connect SDK 启动并退出会话；不需要游戏本体即可尝试 SDK 调用，但真实服务器同步尚未验证。请参阅 [实验教程与限制](docs/ubisoft-sync.md)。
