# PyGai: Gai v1.3.0 Integrations and Server APIs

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

PyGai is the Python server-side companion project for Gai. With Gai v1.3.0's new interaction and tool workflows, PyGai has been updated as well.

## Gai v1.3.0: See What Happens During an AI Interaction

The biggest change in Gai v1.3.0 is that an AI interaction is no longer a black box. Much like Postman, Gai lets you inspect request parameters and the raw request payload before sending, then review the raw response and token usage afterward. Seeing real requests and responses helps users understand how AI APIs work—not just read the model's final answer.

Gai can also serve as a workbench for developing remote MCP servers. Connect your own MCP server, make real requests, and check whether tools are called as expected and what they return. Once everything works, save the prompt, model settings, and MCP tool selection as a preset, then attach that preset to Gai's Scheduled Tasks to run a custom workflow on a schedule.

Gai v1.3.0 also includes file resource management and other features. See the [Gai v1.3.0 feature and user guide](https://webpath.iche2.com/gaidoc/en/index130/) .

## What's New in PyGai

- **SQLite data access:** The main database operations have moved from direct SQL construction to `py-dbtable-helper`, a library developed by the PyGai author. See the [py-dbtable-helper GitHub repository](https://github.com/huanguan1978/py-dbtable-helper).
- **Bottle plugins:** The project's SQLite, JWT, and dependency-injection plugins are now grouped in `bottle_plugin/`, and the JWT dependency has been updated.
- **New integration examples:** PyGai now includes a Gemini Interaction API relay and a standalone remote MCP server example in `mcpsrv/`. Details follow below.

## Custom Relay: Route Gai Requests Through PyGai

Gai's **API Connection → Custom Relay** sends requests to PyGai at `/aiinteraction/`. PyGai uses the Google GenAI SDK to create Interactions and can upload files to the Gemini Files API. Both `/create/` and `/upload/` require JWT authentication.

### Install and Configure the Relay

From the PyGai project root, install the main service dependencies:

```bash
pip install -r requirements.txt
```

In [`config/setting.ini`](./config/setting.ini), check these settings:

- `[WSGI]`: Server host and port. The sample defaults to `127.0.0.1:5050`.
- `[GOOGLEAI]`: Set the Gemini `apikey` used by the server. PyGai does **not** forward the API key entered in Gai to the upstream service. You can configure `seckey` if you provide custom key handling.
- `[JWT]`: Replace the default `secret` with a strong, unique value.
- `[USER]`: Replace the sample username and password used to obtain a JWT.

If `seckey.py` is missing from the project root, startup creates it from [`seckey_example.py`](./seckey_example.py). The template's `encrypt` and `decrypt` functions currently return their input unchanged; they do not encrypt secrets.

Start the service:

```bash
python main.py
```

The default Custom Relay base URL is:

```text
http://127.0.0.1:5050/aiinteraction/
```

In Gai's **API Connection**, select **Custom Relay**, set **API URL** to your PyGai relay address, and enter a PyGai-issued JWT in **API Authorization** with the `Bearer` prefix. You can obtain a JWT through the PyGai sign-in endpoint or the admin interface.

Client setup guide: [API Connection → Custom Relay](https://webpath.iche2.com/gaidoc/en/pygai130/#part-1-self-hosting-a-custom-relay-gateway-with-pygai) .

**Relay security:** Replace the sample account and JWT secret before deployment. In production, disable debug mode and auto-reload, use HTTPS, and restrict access to the PyGai admin interface and relay API.

## MCP Tools: Run and Debug the Example Server

[`mcpsrv/`](./mcpsrv/) is a standalone `streamable-http` MCP server with add, increment, decrement, and greeting examples. Use it as a starting point for building and testing your own MCP tools.

From the PyGai project root, run:

```bash
cd mcpsrv
pip install -r requirements.txt
python server.py
```

The server listens on `0.0.0.0:5030`. Its MCP endpoint is:

```text
http://127.0.0.1:5030/mcp
```

In Gai's MCP Server settings, enter:

- **Server Name:** `demo`
- **Remote Endpoint URL:** An address reachable from Gai's MCP calling environment, ending in `/mcp`
- **Authentication Token:** Leave blank; this example does not implement authentication.

Client setup guide: [MCP Server and MCP Tools](https://webpath.iche2.com/gaidoc/en/pygai130/#part-2-connecting-debugging-mcp-tools-with-pygais-mcpsrv) .

**Example security:** `mcpsrv` listens on all network interfaces and has no authentication. Use it only in a controlled development environment. Before exposing it externally, add authentication and restrict access.

**MCP connectivity:** Gai's remote MCP calls are made by Google's model-serving infrastructure, so the configured MCP endpoint must be reachable from there. `127.0.0.1` works only for local testing, not as a remote MCP address. This requirement applies to the MCP server, not to the PyGai Custom Relay URL above.

## Legacy APIs: Independent of Gai's Older Scheduled-Task Workflow

In the older workflow, Gai's scheduled tasks retrieved prompts from PyGai, generated content, and sent the results back. Gai v1.3.0 now uses client-side presets and remote MCP Tools instead. The old integration is no longer part of the new workflow, but the PyGai APIs remain available:

| Endpoint | Purpose |
| --- | --- |
| `GET /aiprompt/output/` | Retrieve an eligible prompt |
| `POST /aicontent/input/` | Receive and store generated content; add `?writetofile=true` to trigger post-processing or static-file publishing |

Both endpoints require JWT authentication and can be called independently by another client or a custom scheduler. PyGai provides prompts, receives results, and handles any configured post-processing; the caller is still responsible for running AI generation and sending the result back.

## Resources

- [Gai Quick Start](https://webpath.iche2.com/gaidoc/en/started/)
- [Gai downloads](https://webpath.iche2.com/app/gai/download_en.html)
- [PyGai API documentation](https://webpath.iche2.com/gaidoc/en/pygaiapi/)
- [PyGai admin interface guide](https://webpath.iche2.com/gaidoc/en/pygaiui/)
