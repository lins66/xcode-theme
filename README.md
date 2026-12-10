# Xcode Theme for OpenIDEA

把 Apple Xcode Dark 的编辑器配色带到 [OpenIDEA](https://openidea.sh)，并扩展到整个 IDE：侧栏、标签页、搜索、Diff、版本控制、终端 ANSI 全部统一。

本插件是一个 **纯数据主题插件**（`plugin.toml` + `.theme.json` + `.scheme.json`），不含 WebAssembly、不申请任何权限、安装即用。

## 预览

| 区域 | 颜色 |
| --- | --- |
| 编辑器背景 | `#292A30` |
| 界面框架 | `#323333` |
| 选中 / 强调色 | `#1560B8` / `#1768C9` |
| 正文 | `#DFDFE0` |
| 关键字 | `#F97BB0` |
| 字符串 | `#FF806C` |
| 数字 | `#D7C781` |
| 函数 | `#75C2B3` |
| 类型 | `#82E6FF` |
| 属性 / 字段 | `#49B0CE` |
| 常量 | `#FFA245` |
| 注释 | `#8B98A5` |

## 安装

1. 打开 **设置 › 插件**，点齿轮菜单；
2. 选择 **从磁盘安装插件…**，指向本仓库根目录（含 `plugin.toml` 的文件夹）；
3. 选中 **Xcode Theme**，点击主题旁的 **应用**；
4. 也可以在 **设置 › 外观与行为 › 外观 › 主题** 中切换。

从 `.oiplugin` 包安装时，选择 **从插件包文件安装…**。

## 相比原版的优化

原始主题是 [Antelle/intellij-xcode-dark-theme](https://github.com/antelle/intellij-xcode-dark-theme)（MIT），面向 IntelliJ，只覆盖了部分 UI 颜色，且注释在 `#292A30` 上对比度仅 **4.16:1**（低于 WCAG AA 的 4.5:1）。本次移植做了以下调整：

- **全量 token 覆盖**：UI 125 个 + 编辑器/ANSI 131 个 token 全部显式赋值，不依赖内置 Islands 主题，IDE 升级不会突然变脸。
- **对比度修正**：注释 `#7F8C99 → #8B98A5`（4.16:1 → 4.86:1）；选中行蓝底改为 `#1560B8`，正文达到 AA；主按钮、链接、冲突色、行号、次要文字、Diff 色阶同步校准。
- **补齐原版缺失区域**：终端 ANSI 16 色、Diff 增删改色、VCS 状态色、括号彩虹、Inlay Hint、搜索高亮、断点行、文档注释标记。
- **跨平台**：去掉“仅 macOS 深色主题测试”的假设，窗口控件、滚动条、边框在 Windows/Linux 同样有明确取值。
- **语义修正**：原 `.icls` 用 `FONT_TYPE` 表达的粗体/斜体，在 OpenIDEA 中映射为可用的 `--syn-comment-style` 等 token；不再遗留 IntelliJ 专有键。
- **颜色规范**：统一小写十六进制，去除重复和互相矛盾的旧值。

## 目录结构

```text
xcode-theme/
├─ plugin.toml
├─ themes/
│  ├─ xcode-theme.theme.json    # 界面颜色
│  └─ xcode-theme.scheme.json   # 语法 / 编辑器 / ANSI
├─ LICENSE
└─ README.md
```

## 下载与发布

- 已签名安装包：[v1.0.0 Release](https://github.com/linhaogit/xcode-theme/releases/tag/v1.0.0)
- SHA-256：`b9a7f4ba59ae56a691ab73de774262b507777acd5c13c00869ba947839300c18`
- 社区市场索引条目见 `publish/`，提交说明见 [publish/README.md](publish/README.md)。

## 许可与署名

本移植版基于 Antelle 的 MIT 许可作品，原版权归 **Antelle** 所有；移植、补全与调色由 **linhaogit** 完成，同样以 MIT 发布。完整许可见 [LICENSE](LICENSE)。

Xcode 是 Apple Inc. 的商标。本项目与 Apple、JetBrains、OpenIDEA 均无隶属关系。
