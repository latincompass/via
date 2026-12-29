# VIA（BIOI 定制版）本地完整镜像站

我的键盘2089319575.json是Latin6RGBUSB版本，2089319578.json是Latin17RGB版本；RAMA-6revB是v3目录， 1379991659.json


> 在线访问（GitHub Pages）：**https://latincompass.github.io/via/**

这是对 `https://bioi.io/via/` 的完整本地化镜像 —— **BASIC I/O INSTRUMENTS 定制版 VIA 键盘配置器**（the-via-app 的 `bioi` 分支，Vite + React 单页应用）。

本目录包含原站全部前端构建产物、字体、3D 模型、Draco 解码器，以及完整的 2103 个键盘定义 JSON。除浏览器硬件授权外，**不依赖任何外部网络资源**，可完全离线运行。

---

## 快速开始

环境要求：Python 3.8+（仅使用标准库，无第三方依赖）。

```bash
cd via-site
python server.py 8080
```

然后用 **Chrome / Edge / 其他 Chromium 内核浏览器** 打开：

```
http://127.0.0.1:8080/via/
```

> WebHID 只能在**安全上下文**中使用。`http://127.0.0.1` 和 `http://localhost` 被浏览器视为安全上下文，可直接授权设备；如果用局域网 IP 的 `http://` 访问，浏览器会禁用 `navigator.hid`。

### 服务器参数

```text
python server.py [port] [--host 127.0.0.1] [--no-proxy]
```

| 参数 | 说明 |
|---|---|
| `port` | 监听端口，默认 `8080` |
| `--host` | 监听地址，默认 `127.0.0.1`（仅本机可访问） |
| `--no-proxy` | 关闭在线回退：访问本地不存在的 definition 时直接 404，不发外网请求 |

---

## 部署到 GitHub Pages

VIA 是纯前端 SPA，没有任何后端依赖，可以直接托管在 GitHub Pages 上；Pages 默认提供 HTTPS，属于安全上下文，WebHID 授权键盘可正常使用。

> **关键前提：仓库名必须叫 `via`**（全小写）。因为站点代码里硬编码了 `/via/...` 绝对路径，而项目页地址 `https://<用户名>.github.io/via/` 正好匹配此前缀，**无需改任何代码**。如果仓库名不同，见下文"仓库名不是 via"。

### 方式 A：分支部署（推荐，零配置）

1. 在 GitHub 新建一个名为 `via` 的空仓库（不要勾选 README / .gitignore / License）。
2. 在本目录执行：

```bash
git init
git add -A
git commit -m "Deploy VIA (BIOI edition) mirror"
git branch -M main
git remote add origin https://github.com/<你的用户名>/via.git
git push -u origin main
```

3. 仓库页面 → **Settings → Pages** → **Build and deployment**：
   - Source 选 `Deploy from a branch`
   - Branch 选 `main`，目录选 `/ (root)`，点 **Save**
4. 等 1～2 分钟，访问 `https://<你的用户名>.github.io/via/`。

本目录已内置两个必需文件：

- `.nojekyll`：关闭 Jekyll 处理，保证所有文件原样发布
- `404.html`：内容与 `index.html` 相同，实现 SPA 刷新回退（在 `/via/settings` 等子路由刷新时不会 404）

> 2100+ 个文件请用 `git push` 上传，不要用网页端 "Upload files"（单次上限 100 个文件）。

### 方式 B：GitHub Actions 部署

仓库 → Settings → Pages → Source 选 `GitHub Actions`，然后新建 `.github/workflows/pages.yml`：

```yaml
name: Deploy to GitHub Pages

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/configure-pages@v5
      - uses: actions/upload-pages-artifact@v3
        with:
          path: .
      - id: deployment
        uses: actions/deploy-pages@v4
```

### 仓库名不是 `via` 时

如果仓库叫 `my-via`，Pages 地址会变成 `https://<用户名>.github.io/my-via/`，与代码里的 `/via/` 前缀不匹配，需要把所有 `/via/` 前缀替换成 `/my-via/`（`index.html`、`404.html`、`assets/*.js|css`、`server.py` 中的路径；不要动 `README.md` 和 `definitions/`）：

```bash
python - <<'PY'
import os
old, new = "/via/", "/my-via/"   # 改成你的仓库名
skip_ext = (".png", ".ico", ".ttf", ".woff2", ".wasm", ".glb", ".json")
for root, _, files in os.walk("."):
    if ".git" in root or "definitions" in root:
        continue
    for f in files:
        if f == "README.md" or f.endswith(skip_ext):
            continue
        p = os.path.join(root, f)
        s = open(p, encoding="utf-8", errors="ignore").read()
        if old in s:
            open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
            print("updated", p)
PY
```

> 也可以绑定自定义域名并在仓库里把站点放到 `via/` 子目录，使 `https://your-domain/via/` 与代码前缀保持一致，效果等同。

### 自定义域名（可选）

方式 A / B 部署成功后，在 Settings → Pages → Custom domain 填入域名并在 DNS 添加 CNAME 记录即可；只要站点仍挂载在 `/via/` 路径下就无需改代码。

> 注意：国内网络直连 GitHub Pages（Fastly）实测被严重限速（约 4~5 KB/s，1.8MB 的 JS 需要数分钟，表现为白屏仅剩背景色）。如果面向国内访问，建议改用下文的 Cloudflare Pages 或国内对象存储 + CDN。

---

## 部署到 Cloudflare Pages

Cloudflare Pages 免费、自动 HTTPS、国内访问速度明显好于 GitHub Pages（本机实测 Cloudflare 直连约 3.6 MB/s）。本仓库已包含 `_redirects` 文件，**无需改动任何代码、也无需构建命令**。

### 步骤

1. 登录 [Cloudflare Dashboard](https://dash.cloudflare.com/) → 左侧 **Workers & Pages** → **Create** → **Pages** → **Connect to Git**
2. 授权 GitHub 并选择仓库 `latincompass/via` → **Begin setup**
3. 按下表填写：

| 配置项 | 值 |
|---|---|
| Project name | `via`（若被占用会自动加后缀，得到 `via-xxx.pages.dev`） |
| Production branch | `main` |
| Framework preset | `None` |
| Build command | 留空 |
| Build output directory | `/` |

4. 点击 **Save and Deploy**，等待 1~2 分钟。

### 访问地址

部署完成后访问 **`https://<项目名>.pages.dev/via/`**（注意带 `/via/`，根路径会 302 自动跳到 `/via/`）。

### `_redirects` 说明

Cloudflare Pages 以站点根路径托管仓库文件，而 VIA 代码使用 `/via/...` 绝对路径，因此仓库根目录的 `_redirects` 做了重写：

```text
/           /via/      302    # 根路径跳转到 /via/
/via        /via/      302    # 补全结尾斜杠
/via/*      /:splat    200    # /via/assets/x.js -> /assets/x.js（内部重写，地址栏不变）
```

`/via/settings` 之类的子路由未命中静态文件时，会回退到 `404.html`（内容同 `index.html`），SPA 路由正常渲染。

### 自定义域名（可选）

Pages 项目 → **Custom domains** → **Add domain**，输入子域名并按提示添加 CNAME 记录；绑定后访问 `https://你的域名/via/` 即可。若 `*.pages.dev` 在某些运营商下访问不佳，绑定自有域名通常更稳定。

---

## 目录结构

```text
via-site/
├── index.html                          # SPA 入口（已改为本地字体 CSS）
├── 404.html                            # 内容同 index.html，用于 GitHub Pages 的 SPA 刷新回退
├── .nojekyll                           # 关闭 GitHub Pages 的 Jekyll 处理
├── _redirects                          # Cloudflare Pages 重写规则（/via/* -> /*）
├── server.py                           # 本地静态服务器（零依赖）
├── favicon.* / apple-touch-icon.png    # 站点图标
├── android-chrome-*.png
├── site.webmanifest
├── assets/
│   ├── index-30fb8a5e.js               # 应用主包（路由、Redux、HID 协议、各功能面板）
│   ├── vendor-d676ce37.js              # 第三方依赖（React、three.js、i18next、Meshopt 等）
│   ├── index-daf13102.css              # 主样式
│   ├── de/en/es/ja/ko/zh-*.js          # 6 个语言包（按需动态加载）
│   ├── gfonts-local.css                # 本地化的 Google Fonts（Fira Sans 系列）
│   ├── gfonts-arrows.css               # 本地化的箭头字符子集（← →）
│   ├── keyboard_components-1a09821a.glb# 3D 键帽/轴体组件模型（Draco 压缩）
│   ├── bioi-logo-9a7c5c63.svg          # 品牌 Logo
│   └── agency-fb-bold-*.ttf            # 品牌字体
├── fonts/
│   ├── GothamRoundedBold_21016.ttf
│   ├── GothamRoundedBook_21018.ttf
│   ├── Symbola.ttf                     # 特殊键符字体（媒体键、功能键图标）
│   └── gfonts/                         # 36 个 Fira Sans woff2 字体文件
├── draco/
│   ├── draco_decoder.js
│   ├── draco_decoder.wasm              # 3D 模型 Draco 解码器
│   └── draco_wasm_wrapper.js
└── definitions/
    ├── supported_kbs.json              # 定义索引：v2/v3 支持的 VID/PID 白名单 + 主题
    ├── v2/                             # 1484 个 VIA v2 键盘定义 JSON
    └── v3/                             # 619 个 VIA v3 键盘定义 JSON
```

---

## 功能概览

连接一台运行 VIA 兼容固件的键盘后，可使用：

- **Keymap**：多层键位映射编辑、实时下发
- **Layout**：布局选项（Layout Options）
- **Macros / Tap Dance / Combos / Encoders**：宏、点按、组合键、编码器配置
- **Lighting**：RGB 灯效配置
- **Design**：2D / 3D 键盘外观渲染与配色（BIOI 主题、NORD、OLIVIA_DARK、OLIVE 等）
- **Test**：按键测试与按键音
- **Console**：QMK Console 输出
- **Firmware Update**：Caterina 串口 / UF2 磁盘方式刷写固件
- **Settings**：语言（de / en / es / ja / ko / zh）、主题模式等

---

## 代码导读（技术与逆向要点）

### 资源加载链

1. `index.html` 加载 `index-30fb8a5e.js`（`type="module"`），并预加载 `vendor-d676ce37.js`。
2. 应用启动后读取 `<script id="definition_hash" data-hash="...">` 中的哈希，与 `localStorage["via-app-store"]` 中缓存的 `definitionIndex.hash` 比较。
3. 哈希不一致时请求 `/via/definitions/supported_kbs.json`，把 `vendorProductIds.v2 / v3` 数组展开成 `supportedVendorProductIdMap`（v2 列表中的 ID 同时允许 v2 与 v3 协议，v3 列表仅允许 v3）。
4. 连接设备后，按 `vendorId * 65536 + productId` 计算 ID，请求 `/via/definitions/{v2|v3}/{id}.json`，解析后写回 `localStorage` 的 `definitions` 字段。
5. 语言包为动态 `import()` 的独立 chunk（`de-*.js` 等），`fallbackLng: "en"`。

> 手动修改 `supported_kbs.json` 或替换定义后，如果希望已访问过的浏览器刷新缓存，需要同步更新 `index.html` 中 `definition_hash` 的 `data-hash`，否则旧缓存会被认为仍有效。

### 设备通信（WebHID）

- 通过 `navigator.hid.requestDevice` 过滤 `usagePage: 65376 (0xFF60)`、`usage: 97 (0x61)`（QMK Raw HID），以及 QMK Console 过滤器。
- 协议层封装了命令队列（`_hidCommand`）、33 字节报文写入、回读校验、错误上报；协议版本 `protocol < 11` 走 VIA v2 流程，`>= 11` 走 v3 流程。
- 设备 VID/PID 若不在 `supported_kbs.json` 白名单中，连接时会提示无效协议设备。

### 数据存储

- 全部设置与缓存的键盘定义保存在 `localStorage` 的 `via-app-store` 键下（`definitionIndex`、`definitions`、`settings`）。
- `settings` 默认值包含：`themeName: "BIOI"`、`renderMode: "2D"`、`hostKeyboardLayout: "keymap_us"` 等。

### 3D 渲染

- `keyboard_components-1a09821a.glb` 为 Draco 压缩的 glTF 模型，由 three.js 的 `DRACOLoader` 解码；`vendor-d676ce37.js` 中的解码器路径已由 gstatic 改写为本地 `/via/draco/`。
- Meshopt 解码器内联在 `vendor-*.js` 中，无需外部文件。

---

## 与原始部署的差异

为了离线自包含，仅做了以下资源本地化，**未改动任何业务逻辑**：

| 项目 | 原始 | 本地 |
|---|---|---|
| Google Fonts | `fonts.googleapis.com` / `fonts.gstatic.com` | `assets/gfonts-local.css` + `fonts/gfonts/*.woff2` |
| CSS 内 `@import` | 两个 Google Fonts URL | 本地 `gfonts-local.css` / `gfonts-arrows.css` |
| Draco 解码器 | `www.gstatic.com/draco/.../1.5.5/` | `/via/draco/`（改写于 `vendor-d676ce37.js`） |
| 运行数据 | 在线 `/via/definitions/**` | 全量 2103 个 JSON 已落地到 `definitions/` |

保留的外链仅为语义性链接（如 `https://bioi.io/` 品牌页、`docs.qmk.fm` 键码文档、caniuse WebHID 说明），不影响运行。

---

## 服务器行为说明

`server.py` 的路由规则：

- `GET /` → `302` 跳转到 `/via/`（与 React Router 的 `base: "/via/"` 对齐）
- `GET /via/` → `index.html`
- `GET /via/<path>` → 映射到站点目录中的 `<path>`（禁止路径穿越）
- 无扩展名的未知路径（如刷新 `/via/settings`）→ 回退 `index.html`，支持 SPA 前端路由
- 缺失的 `/via/definitions/**/*.json` → 默认向 `bioi.io` 回退抓取，成功后写入本地目录并返回（`--no-proxy` 可禁）
- 响应头附带 `Access-Control-Allow-Origin: *` 与 `Cache-Control: no-cache`，并补充了 `.js`、`.wasm`、`.glb`、`.ttf`、`.woff2`、`.webmanifest` 的 MIME 类型

---

## 二次开发提示

- **改端口**：`python server.py 9000`，或直接改 `server.py` 中 `default=8080`。
- **挂到 Nginx / 其他静态托管**：把本目录内容部署到站点的 `/via/` 路径下即可；`/via/...` 绝对路径与 `Router base` 无需改动。也可以去掉 `/via/` 前缀统一改写到根路径，但需要同步调整 `index.html`、JS 内的 `/via/...` 路径以及 `server.py` 的重写逻辑。
- **新增键盘定义**：把 JSON 放入 `definitions/v2/` 或 `definitions/v3/`，文件名 `<vendorId*65536+productId>.json`，并确认对应 ID 已加入 `supported_kbs.json` 对应协议的数组；改完 `supported_kbs.json` 后修改 `index.html` / `404.html` 中 `definition_hash` 的 `data-hash`（任意不同字符串即可），触发浏览器重新同步索引。

### 键盘定义 V3 最小格式（以 RAMA WORKS M6-B 为例）

VIA V3 设备（协议号 ≥ 11）只读取 `definitions/v3/<vendorId*65536+productId>.json`，即使已有同 ID 的 `v2` 定义也不会回退。V3 定义必须包含以下 7 个字段：

```json
{
  "name": "RAMA WORKS M6-B",
  "vendorProductId": 1379991659,
  "firmwareVersion": 0,
  "menus": [],
  "keycodes": [],
  "matrix": {"rows": 1, "cols": 6},
  "layouts": {"width": 3, "height": 2, "optionKeys": {}, "keys": ["..."]}
}
```

本例对应 `VID 0x5241 / PID 0x006B`：`0x5241 * 65536 + 0x006B = 1379991659`，文件为 `definitions/v3/1379991659.json`（已内置）。`menus` / `keycodes` 可先留空数组保证识别与键位编辑；若固件实现了 QMK RGBLIGHT 菜单，可改为 `["qmk_rgblight"]` 与 `["qmk_rgblight_keycodes"]` 启用灯效。`layouts` 和 `matrix` 可直接从同 ID 的 `v2` 定义复制。

临时调试也可以不部署：在 VIA 的「设计」标签页中直接上传该 JSON 文件加载定义。
- **自定义主题**：默认主题名与取色在 `index-30fb8a5e.js` 的 `THEMES` 常量中（`BIOI`、`NORD`、`OLIVIA_DARK`、`OLIVE` 等），主题色也可通过 `supported_kbs.json` 的 `theme` 字段下发到设备端灯效。
- **调试 HID 报文**：控制台执行 `window.__getLogs()` 可查看 VIA 命令收发日志。

---

## 验证记录

- 关键入口与资源（HTML、两个主 JS、CSS、GLB、wasm、字体、语言包、定义索引及样本定义、SPA 路由刷新）全部返回 `200` 且 MIME 正确。
- 无头 Chrome 渲染确认 BIOI 主题、中文界面、`授权设备` 流程正常加载。
- 键盘定义下载：`v2` 1484 个 + `v3` 619 个 = 2103 个，0 失败。

---

## 来源与声明

- 应用代码与静态资源来自 `https://bioi.io/via/`（上游为 [the-via/app](https://github.com/the-via/app) 的 `bioi` 分支），版权归 the-via-app 作者及 BASIC I/O INSTRUMENTS 所有。
- 本目录仅作本地学习、研究与离线使用，请勿用于商业再分发；如上游发布新版本，可重新抓取对应构建产物替换。
