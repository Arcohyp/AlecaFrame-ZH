# AlecaFrame 简体中文补丁（活跃维护分支）

AlecaFrame 的中文汉化补丁。本分支延续已停更的社区项目，修复了新版本 Overwolf 的兼容问题并大幅扩充词库。

**当前验证环境**：AlecaFrame 3.0.7 + Overwolf 0.317.0.19（Windows 10/11）

## 本分支相比上流的改进

| 项目 | 状态 |
|---|---|
| Overwolf 0.317 适配 | ✅ 重写了启动器的渲染进程重载机制（旧版在 0.317 已失效） |
| AlecaFrame 3.0.7 词库 | ✅ 新增 574 条词条（`[ZH-CN-3.0.7-maint]` 维护块），界面覆盖率 30% → **98%** |
| 新增翻译页面 | 执刑官源力石、行情、Mod 规划器、交易分析、世界计时、仲裁等此前整页英文的页面 |
| 维护工具链 | 内置词库提取/对比/合入/校验脚本（`字典维护工具.py`、`合入词库.py`），见[词库维护手册](词库维护手册.md) |

## 安装

新用户请优先阅读 [安装教程](安装教程.md)。先运行 `Install.cmd`；如需中文遗物推荐和奖励选择识别叠加层，再运行 `安装OCR前置组件.cmd`。桌面会出现“**AlecaFrame-ZH**”快捷方式。

安装补丁前，需要先在 Overwolf 中正常安装并打开一次官方 AlecaFrame。

以后通过该快捷方式启动中文版。首次打开大约需要 20 秒，因为启动器会：

1. 从官方 OPK缓存或本地官方备份恢复原版界面；若 OPK 缓存不存在，首次运行会自动备份当前未修改的官方文件；
2. 启动并让 Overwolf 完成原版完整性校验；
3. 在当前会话注入中文界面并重载 AlecaFrame。

也可以直接双击 `Start-Chinese.cmd`。

`安装OCR前置组件.cmd` 是可选增强组件：它会把 Python、Node.js、PaddlePaddle、PaddleOCR 与中文模型安装到项目的 `.tools` 目录，不修改系统全局 Python 或 Node.js。未安装时主程序仍可运行，只是不提供中文遗物 OCR 叠加层。下载使用华为云、npmmirror、阿里云 PyPI 和 PaddlePaddle 国内镜像；已安装后可通过 `关闭中文遗物OCR.cmd` 停用，以消除其运行时截图和识别开销。

## 兼容性诊断

当遇到启动失败、界面仍为英文或叠加层不显示时：

- **先读日志**：`%LOCALAPPDATA%\AlecaFrame-ZH-Patch\launcher.log`——本分支的启动器会写明具体失败原因，不再只是超时报错
- 需要完整排错资料时双击 `导出诊断包.cmd`，在桌面生成 ZIP（含日志、最近诊断截图、运行状态），提 issue 时附上
- 反馈遗物识别问题请提供：问题发生时的完整游戏截图，以及游戏分辨率、HUD 缩放、显示模式、HDR 和是否超宽屏

报告默认生成在：`%LOCALAPPDATA%\AlecaFrame-ZH-Patch\CompatibilityReports`

`bridge-audit.log` 会自动轮换：超过 5 MB 时仅保留最近约 2 MB 的记录。

## 恢复英文 / 卸载

双击 `Uninstall.cmd`。它会关闭 Overwolf、恢复官方界面文件并移除 `AlecaFrame-ZH` 桌面快捷方式。补丁可随时重装。

## 重要说明

- 官方 `app.opk`、官方签名、DLL、账号数据和 Warframe.Market 登录令牌均不会被修改。
- 启动器会从 Windows 安装信息自动查找 Overwolf，不依赖固定盘符或安装目录。
- AlecaFrame 更新后，启动器会自动选择最新安装版本。若新版新增界面文字，可用仓库工具提取缺口并跟进翻译（见[词库维护手册](词库维护手册.md)）。
- 本补丁不承诺长期维护，随版本情况不定期更新。遇到 Overwolf 大版本导致失效属正常现象，可在 issue 中附带诊断日志反馈。

## 维护谱系

```
191086215333/AlecaFrame-ZH-   原作（想吃西瓜，QQ 191086215），2026-08 停更
  └─ MIOEU/AlecaFrame-ZH      二代维护，2026-09 停更
      └─ ZeroClad/AlecaFrame-ZH   三代维护（Overwolf 0.311 适配），2026-10 停更
          └─ 本仓库            四代维护（Overwolf 0.317 适配 + 3.0.7 词库扩充）
```

各代维护者均以 MIT 协议接力，感谢每一位前人的工作。

## 开源协议

本项目采用 [MIT License](LICENSE) 开源，谱系中各上游同适用。
