# PyGai：Gai v1.3.0 集成与服务端 API

[English](README.md) | [Chinese](README_zh.md)

<p>
  <strong>Windows</strong><br>
  <a href="https://apps.microsoft.com/detail/9p8db38bt66d"><img src="https://img.shields.io/badge/Microsoft-Store-0078D4?style=for-the-badge&logo=microsoft&logoColor=white" alt="Microsoft Store"></a>
</p>
<p>
  <strong>macOS</strong><br>
  <a href="https://gai.macupdate.com"><img src="https://img.shields.io/badge/macOS-MacUpdate-000000?style=for-the-badge&logo=apple&logoColor=white" alt="MacUpdate"></a>
</p>
<p>
  <strong>Linux</strong><br>
  <a href="https://flathub.org/apps/com.iche2.gai"><img src="https://img.shields.io/badge/Linux-Flathub-4A86CF?style=for-the-badge&logo=flathub&logoColor=white" alt="Flathub"></a>
  <a href="https://snapcraft.io/gai-tools"><img src="https://img.shields.io/badge/Linux-Snap%20Store-82BEA0?style=for-the-badge&logo=snapcraft&logoColor=white" alt="Snap Store"></a>
</p>
<p>
  <strong>Android</strong><br>
  <a href="https://rookieenough.github.io/Orion-Data/app/?id=gai"><img src="https://img.shields.io/badge/Orion-Store-4B9CD3?style=for-the-badge&logo=android&logoColor=white" alt="Orion Store"></a>
  <a href="https://gai.en.uptodown.com/android"><img src="https://img.shields.io/badge/Android-Uptodown-EE4D2D?style=for-the-badge&logo=android&logoColor=white" alt="Uptodown"></a>
</p>
<p>
  <strong>More download options</strong><br>
  <a href="https://github.com/huanguan1978/pygai/releases"><img src="https://img.shields.io/badge/GitHub-Releases-24292e?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Releases"></a>
  <a href="https://huanguan1978.itch.io/gai"><img src="https://img.shields.io/badge/itch.io-Download-FA5C5C?style=for-the-badge&logo=itchdotio&logoColor=white" alt="itch.io"></a>
  <a href="https://github-store.org/app?repo=huanguan1978/pygai"><img src="https://img.shields.io/badge/Komi-Store-ff4757?style=for-the-badge&logo=github&logoColor=white" alt="Komi Store"></a>
</p>

PyGai 是与 Gai 配套的 Python 服务端项目。Gai v1.3.0 对交互和工具扩展做了大幅调整，PyGai 也随之更新。

## Gai v1.3.0：让 AI 交互过程看得见

Gai v1.3.0 最重要的变化，是让 AI 交互从“发出问题、等待答案”变成可以观察和调试的过程。界面像 Postman 一样：发送前能检查请求参数和原始请求报文，收到响应后能查看原始响应及 Token 用量。用户可以边用边看，逐渐理解 AI 请求如何组成、模型如何响应。

有了这套工作台，开发者可以把自建的远程 MCP Server 接入 Gai，通过真实请求检查工具是否按预期调用、结果是否正确。调试满意后，再把提示词、模型参数和 MCP 工具组合保存为预设，绑定到 Gai 的 Scheduled Tasks，按设定周期运行，形成自己的自动化流程。

此外，Gai v1.3.0 还提供文件资源管理等功能。完整功能与客户端操作说明见：[Gai v1.3.0 功能及使用指南](https://webpath.iche2.com/gaidoc/zh/index130/)。

## PyGai 这次更新

- **SQLite 数据访问**：主要数据库操作已从直接拼接 SQL 迁移至 `py-dbtable-helper`。该库由 PyGai 作者开发，详见 [GitHub 仓库](https://github.com/huanguan1978/py-dbtable-helper)。
- **Bottle 插件**：将项目使用的 SQLite、JWT 和依赖注入插件整理到 `bottle_plugin/`，并更新 JWT 依赖。
- **新增集成示例**：增加 Gemini Interaction API 中转接口和独立的 `mcpsrv/` 远程 MCP Server，具体用法见下文。

## Custom Relay：用 PyGai 转发 Gai 请求

Gai 的 **API Connection → Custom Relay** 将请求发送至 PyGai 的 `/aiinteraction/`。PyGai 使用 Google GenAI SDK 创建 Interaction，并可将上传文件提交至 Gemini Files API。`/create/` 和 `/upload/` 两个路由均要求 JWT 鉴权。

### 安装与配置

在 PyGai 项目根目录安装主服务依赖：

```bash
pip install -r requirements.txt
```

编辑 [`config/setting.ini`](./config/setting.ini)，至少检查以下配置：

- `[WSGI]`：服务监听地址和端口；示例默认值为 `127.0.0.1:5050`。
- `[GOOGLEAI]`：填写服务端使用的 Gemini `apikey`。Gai 页面中填写的 API Key 不会由当前 PyGai 实现转发给上游。如需自定义密钥处理，可配置 `seckey`。
- `[JWT]`：将默认 `secret` 替换为仅本服务使用的随机密钥。
- `[USER]`：替换用于获取 JWT 的示例用户名和密码。

如果项目根目录不存在 `seckey.py`，启动时会从 [`seckey_example.py`](./seckey_example.py) 创建。模板中的 `encrypt` 和 `decrypt` 函数目前都原样返回输入值，不提供实际加密。

完成配置后启动服务：

```bash
python main.py
```

默认的 Custom Relay 基础地址为：

```text
http://127.0.0.1:5050/aiinteraction/
```

在 Gai 的 **API Connection** 中选择 **Custom Relay**，将 **API URL** 设为 PyGai 中转地址，并在 **API Authorization** 中填入 PyGai 签发的 JWT（使用 `Bearer` 前缀）。JWT 可通过 PyGai 登录接口或管理界面获取。

客户端配置参考：[API Connection → Custom Relay](https://webpath.iche2.com/gaidoc/zh/pygai130/#part-1-self-hosting-a-custom-relay-gateway-with-pygai)。

**Relay 服务安全：**部署前替换示例账号和 JWT 密钥。生产环境应关闭调试及自动重载、使用 HTTPS，并限制 PyGai 管理页面和中转 API 的访问。

## MCP Tools：运行并调试示例服务

[`mcpsrv/`](./mcpsrv/) 是独立的 `streamable-http` MCP Server 示例，提供加法、递增、递减工具和问候资源，可作为开发及调试自定义 MCP Tools 的起点。

在项目根目录执行：

```bash
cd mcpsrv
pip install -r requirements.txt
python server.py
```

服务使用 `streamable-http`，默认监听 `0.0.0.0:5030`，MCP 端点为：

```text
http://127.0.0.1:5030/mcp
```

在 Gai 的 MCP Server 配置中填写：

- **Server Name**：`demo`。
- **Remote Endpoint URL**：Gai 的 MCP 调用环境可访问的地址，以 `/mcp` 结尾。
- **Authentication Token**：示例没有实现鉴权，因此留空。

客户端配置参考：[MCP Server 与 MCP Tools](https://webpath.iche2.com/gaidoc/zh/pygai130/#part-2-connecting-debugging-mcp-tools-with-pygais-mcpsrv)。

**示例安全：**`mcpsrv` 监听所有网络接口且没有鉴权，只适合受控的开发环境。将它暴露到外部网络前，应自行增加鉴权并限制访问范围。

**MCP 网络要求：**Gai 的远程 MCP 调用由 Google 模型服务发起，因此 Gai 配置中的 MCP 端点必须能从该服务访问。`127.0.0.1` 只适用于本机测试，不能作为远程 MCP 地址。这项要求针对 MCP Server，与上文 PyGai Custom Relay 的中转地址不同。

## 旧 API：不再依赖旧版 Gai 定时任务

过去，Gai 的旧版定时任务会从 PyGai 获取提示词、调用 AI 生成，再把结果交回 PyGai。Gai v1.3.0 已改用客户端预设和远程 MCP Tools；这套旧的定时任务对接方式不再是新版工作流，但 PyGai API 仍保留。

PyGai 保留了提示词获取和结果接收接口：

| 接口 | 用途 |
| --- | --- |
| `GET /aiprompt/output/` | 获取当前符合条件的提示词 |
| `POST /aicontent/input/` | 接收并保存生成结果；附加 `?writetofile=true` 可触发后处理或静态文件发布 |

这两个接口都使用 JWT 鉴权，可由其他客户端或自建调度器独立调用。PyGai 负责提供提示词、接收结果及后续处理；调用端仍需执行 AI 生成并将结果回传。

## 相关资源

- [Gai 快速开始](https://webpath.iche2.com/gaidoc/zh/started/)
- [Gai 多平台下载](https://webpath.iche2.com/app/gai/download_zh.html)
- [PyGai API 文档](https://webpath.iche2.com/gaidoc/zh/pygaiapi/)
- [PyGai 管理界面指南](https://webpath.iche2.com/gaidoc/zh/pygaiui/)
