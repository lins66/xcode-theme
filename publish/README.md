# 提交到 OpenIDEA 社区插件市场

OpenIDEA 的市场索引由 [`l0ng-ai/openidea-plugins`](https://github.com/l0ng-ai/openidea-plugins) 维护。发布一个主题插件需要三样东西：

1. 一个公开源码仓库（本仓库，MIT）；
2. 一个用发布者密钥签名的 `.oiplugin` 包，挂在 GitHub Release 上；
3. 一个向 `l0ng-ai/openidea-plugins` 提交的 PR，包含发布者条目与插件条目。

本目录已经准备好 PR 需要的两份文件：

```text
publish/
├─ publishers/linhaogit.toml
└─ plugins/linhaogit.xcode-theme.toml
```

## 一次性的发布者登记

`publishers/linhaogit.toml` 里的 `keys` 是本机的 Ed25519 公钥：

```text
jJWvVPenijSQDaauzkeWI6djyROl97o2XrIRUcOZE6M=
```

私钥 `linhaogit.key` **不在仓库里**，请离线备份。丢失后无法为已安装用户提供无缝升级，只能走吊销/换钥流程。

## 发新版本

```bash
# 1. 改 plugin.toml 的 version 与 change-notes
python tools/oiplugin.py pack . --key ../linhaogit.key --publisher linhaogit \
  --out dist/linhaogit.xcode-theme-<version>.oiplugin

# 2. 在 GitHub 建 Release 并上传 dist/*.oiplugin
sha256sum dist/linhaogit.xcode-theme-<version>.oiplugin

# 3. 在 publish/plugins/linhaogit.xcode-theme.toml 追加一个 [[versions]]，保留旧版本
```

然后在 `l0ng-ai/openidea-plugins` 提 PR。CI 会下载包、核对 SHA-256、运行 `openidea-plugin check`、验证签名，通过后索引会在约一小时内合并进 IDE 市场。

## 提 PR 用的标题与正文

**标题**

```text
Add plugin: linhaogit.xcode-theme (1.0.0)
```

**正文**

```markdown
Adds Xcode Theme, a data-only theme plugin for OpenIDEA.

- Source: https://github.com/linhaogit/xcode-theme (MIT)
- Ported from Antelle's IntelliJ Xcode Dark theme (MIT), with full UI/editor/ANSI
  token coverage and WCAG AA contrast tuning.
- No wasm, no capabilities requested; theme data only.
- Signed with the publisher key registered in `publishers/linhaogit.toml`.

Package SHA-256: b9a7f4ba59ae56a691ab73de774262b507777acd5c13c00869ba947839300c18
```
