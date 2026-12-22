# study-deck-html

[English](README_EN.md) | 中文

一个面向 AI Agent 的开源 **Skill**：把课堂资料、笔记、论文或指定知识点，生成为**「像 PPT 一样可翻页、可交互、零外链依赖（除 KaTeX CDN）的单文件 HTML 学习课件」**。

适合搭配任意 **AI 聊天 / 侧边栏**（ChatGPT、Claude、Gemini、DeepSeek、Copilot 等）边看边追问。

> **推荐用法**：使用 **Chrome 浏览器**打开课件，搭配右侧 **Gemini 侧边栏**（或任意浏览器 AI 侧边栏扩展），可直接划词引用当前页文本/公式，在侧边栏无缝追问，无需来回切窗口。

![Chrome + AI 侧边栏伴学使用示例](assets/preview-chrome-sidebar.jpg)

### 在线 Demo（English Deep Learning Deck）

仓库内置了一份英文深度学习交互课件示例 **`Transformers & Scaled Dot-Product Attention`**（8 页 / 3 个交互实验 / 5 道诊断题）：

- **成品 HTML**：[`demo/index.html`](demo/index.html)（开启 GitHub Pages 后访问：`https://dng0424.github.io/study-deck-html/demo/`）
- **源码片段**：[`demo/slides.html`](demo/slides.html) · [`demo/custom.js`](demo/custom.js)

---

## 核心特性

- **骨架 + 注入 + 静检工程闭环**  
  Agent 无需通读或重写上千行 HTML 骨架：只需生成内容片段 `slides.html` 和交互脚本 `custom.js`，通过 `scripts/build_deck.py` 注入 `assets/skeleton.html`，并自动运行 `scripts/check_deck.py` 静态检查（防引擎篡改、占位符残留、死链 `data-target`、硬编码颜色、JS 语法错误）。
- **真文本 KaTeX 公式 & 划词追问**  
  公式全部以 KaTeX 真文本渲染，拦截原生 `copy` 事件还原干净 LaTeX；划选任意文字/公式即可弹出悬浮条 **`✦ 问 AI / 复制 LaTeX`**。
- **防偷懒伴学复制菜单**  
  内置 4 种苏格拉底式提示词模板（考我一题 / 复述挑刺 / 直觉与底层类比 / 挖空手写考）+ 纯净内容复制，适配所有 AI 工具。
- **双语 UI 切换（中文 / ENG）**  
  顶栏一键切换（或按 `L`），也可在 `Aa` 菜单里选择；支持 URL 参数 `?lang=en` / `?lang=zh`。切换后所有界面文案、快捷键说明、伴学提示词、复盘导出模板同步切换。
- **现代阅读器体验**  
  - 纸白 / 护眼 / 夜间三套主题（首帧防闪白，支持 `?theme=dark`）
  - 字号 `80%–130%` 无损缩放
  - **翻页 ⇄ 连续滚动** 双版式
  - 可搜索、可按「全部 / ★ 卡点 / ↻ 待攻克」筛选的分组目录
  - 每页独立随手笔记（`N` 键开关，可一键带着疑问问 AI）
  - 末页断网自检清单 + 一键复制 / 下载 Markdown 复盘（可直接导入 Obsidian / 笔记库）

---

## 目录结构

```text
study-deck-html/
├── SKILL.md                    # Agent Skill 主指令
├── assets/
│   └── skeleton.html           # 核心引擎与三主题/双语骨架
├── reference/
│   └── widget-cookbook.md      # 内置语义组件速查与 3 个交互微模板
├── scripts/
│   ├── build_deck.py           # 片段注入装配脚本（自动调用静检）
│   └── check_deck.py           # 交付前静态检查脚本
├── README.md
├── README_EN.md
└── LICENSE
```

---

## 依赖说明

- **Python 3**（仅使用标准库，无第三方 pip 依赖）
- **Node.js**（可选）：有 `node` 时 `check_deck.py` 会额外执行 `node --check` 校验 `custom.js` 语法
- **KaTeX**：默认通过多 CDN（jsDelivr / unpkg / cdnjs / staticfile）自动降级加载；断网时仍可阅读并复制原始 LaTeX

---

## 快速使用

### 1. 作为 Agent Skill 安装

将整个目录放到你的 Agent Skills 目录中（具体路径取决于你的客户端，例如 `~/.claude/skills/`、`~/.gemini/skills/` 等），然后直接对 Agent 说：

> 把这份资料做成互动学习 HTML 课件

### 2. 手动装配与静检

```bash
python scripts/build_deck.py \
  --out output/my-deck.html \
  --title "课程主题" \
  --short "短标题" \
  --slides slides.html \
  --custom custom.js
```

单独运行静检：

```bash
python scripts/check_deck.py output/my-deck.html
```

---

## 定制你自己的学科画像

`SKILL.md` 中的表述已去个人化，你可以按自己的学习场景调整：
- 修改 `SKILL.md` 中“学习理念”里的类比方向（例如换成物理直觉、经济学直觉或系统架构类比）；
- 如果你配合个人题库/刷题 Skill，可在自测页与复盘页的流程里加上对应联动规则。

---

## 开源协议

[MIT License](LICENSE)
