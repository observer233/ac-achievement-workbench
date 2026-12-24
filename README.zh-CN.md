<p align="center"><img src="docs/brand.svg" alt="AC Achievement Workbench" width="850"></p>

# 刺客信条 · 成就工作台

**面向 Steam / Ubisoft Connect 的本地成就缓存检查与编辑工具。**

[**下载**](https://github.com/observer233/ac-achievement-workbench/releases) · [适配矩阵](docs/compatibility.md) · [图文教程](#图文教程) · [反馈问题](https://github.com/observer233/ac-achievement-workbench/issues/new/choose)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](docs/languages/README.zh-TW.md) · [日本語](docs/languages/README.ja.md) · [한국어](docs/languages/README.ko.md) · [Français](docs/languages/README.fr.md)

[Deutsch](docs/languages/README.de.md) · [Español](docs/languages/README.es.md) · [Português (Brasil)](docs/languages/README.pt-BR.md) · [Русский](docs/languages/README.ru.md) · [Italiano](docs/languages/README.it.md) · [Türkçe](docs/languages/README.tr.md)

以上为项目介绍与入门说明的多语言版本；目前软件界面支持简体中文、英文两种语言。

它不依赖游戏进程注入，也不需要登录账号。项目的目标是把过去需要手动分析二进制缓存的操作，整理为可检查、可预览、可备份的桌面工作流。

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

1. 打开程序，从左侧选择游戏。默认启动仅扫描，不修改任何内容。
2. 核对该游戏对应的缓存与成就候选编号；Steam 内部编号并不必然等同于 Ubisoft 编号。
3. 选择要编辑的本地记录，填写 `YYYY-MM-DD HH:MM:SS` 格式的时间。批量操作可设置以秒为单位的间隔。
4. 加入计划并检查预览，建议先导出独立副本。所有本地修改前均生成备份。

## 必须了解的限制

工具编辑的是本地同步缓存，**不是直接编辑 Steam 或 Ubisoft 服务器**。平台可能拒绝、忽略或覆盖这些数据，无法保证账号成就或服务器时间同步成功。Steam 官方接口提供解锁时间读取，但不存在受支持的通用历史时间写入参数。修改缓存可能违反平台规则，请自行确认授权、使用条件与后果。本地备份不能撤销已经同步到服务器的变化。

逐代支持情况见 [适配矩阵](docs/compatibility.md)。当前 929 项是公共成就定义数量，不是已在真实账号上测试成功的成就数量。

## 构建和测试

```powershell
py -3.12 -m unittest -v test_workbench.py
py -3.12 ac_workbench.py --lang zh
py -3.12 -m pip install -r requirements-build.txt
py -3.12 build_release.py
```

默认测试使用合成文件，不接触真实玩家账号。真实本机诊断需显式设置 `AC_WORKBENCH_TEST_LOCAL=1`。公开仓库不附带私人存档、账号缓存、令牌、用户目录或游戏图像资源；内置目录仅使用公共内部成就标识。

## 开源与反馈

原创代码采用 [MIT 许可证](LICENSE)。项目与 Ubisoft、Valve 无关，相关商标归各自权利人。原始技术参考及 Steam、Ubisoft 文档详见 [英文说明](README.md#sources-and-acknowledgments)。

欢迎帮助完善兼容性，但提交问题时不要上传真实存档、账号 ID、登录信息或私人路径。

## 图文教程

对应 **v0.2.0-beta**。以下为使用真实控件名称绘制的中英双语操作示意图，其中游戏缓存、记录及时间均为示例，不是真实账号的截图。查看[版本更新说明](docs/releases/v0.2.0-beta.md)。

### 1. 下载并选择发行格式

![四种发行格式及校验提示](docs/tutorials/v0.2.0-beta/01-download.png)

### 2. 搜索游戏与选择缓存

![重新扫描、选择游戏、选择候选缓存与查看存档](docs/tutorials/v0.2.0-beta/02-discover.png)

### 3. 核对编号并规划本地时间

![核对候选 Ubisoft 成就编号，设置本地时间和间隔](docs/tutorials/v0.2.0-beta/03-plan.png)

### 4. 预览、导出和备份

![导出独立副本、原始备份以及校验清单](docs/tutorials/v0.2.0-beta/04-export.png)
