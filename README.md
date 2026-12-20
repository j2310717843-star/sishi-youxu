# 四时有序 · 节气里的中国

> 《Web 前端》课程期末考核作业 —— 以「二十四节气」为主题的传统文化展示网站
> 纯手写 HTML5 + CSS3 + 原生 JavaScript，**未使用任何前端框架 / UI 库**。

- **在线预览（GitHub Pages）**：`https://j2310717843-star.github.io/sishi-youxu/`
- **源码仓库**：`https://github.com/j2310717843-star/sishi-youxu`
- **制作人**：蒋国豪（17 班，学号 243817311710）

> 站点已部署并在线可访问，四个页面均返回 200，详见下文「九、线上验收记录」。

---

## 一、项目简介

「四时有序」取意于《荀子·天论》"四时代御，阴阳大化，风雨博施"，以二十四节气为线索，
把**农耕智慧、物候天时、节气诗词、民俗传承**串成一条完整的浏览路径。
视觉上采用宣纸为底、水墨为山、朱红为印、描金为饰的中式配色，全站统一版式与组件。

- 主题方向：弘扬中国传统文化 —— 二十四节气（人类非物质文化遗产）
- 子标题：节气里的中国
- 站点规模：1 个首页 + 3 个子页面
- 全站无第三方依赖，双击 `index.html` 即可离线浏览

## 二、页面与功能

| 页面 | 文件 | 主要内容 | 涉及技术点 |
| --- | --- | --- | --- |
| 首页 | `index.html` | 水墨首屏、数据统计、四季导览卡、文化板块、节气长廊跑马灯、**演示视频** | 全屏背景、Grid 卡片、数字滚动动画、跑马灯关键帧动画、`<video>` |
| 首页·口播讲解 | `index.html#lecture` | 作者出镜讲解区块：选题理由、页面结构、技术取舍，配屏幕操作演示 | 第二段 `<video>`、16:9 占位封面 |
| 二十四节气 | `jieqi.html` | 四季分组 24 张节气卡（含三候）、季节筛选、**24 行节气时间表**、农事/习俗**双无序列表** | 卡片布局、按钮筛选、`<table>` 斑马纹、`<ul>` 列表、锚点跳转 |
| 节气诗词 | `shici.html` | 主推诗词图文混排、六首节气诗词卡、**原创古琴配乐播放器**、引言块 | **浮动实现图文混排**、引用 `blockquote`、`<audio>` |
| 节气互动 | `hudong.html` | 节气知识测验（5 题判分 + 解析）、留言板（`<form>` 全套控件 + localStorage） | 表单控件（单选/下拉/滑块/文本域/复选框/按钮）、表单校验、本地存储 |

全站公共部分：固定顶部导航（移动端汉堡菜单）、页脚（版权声明 + 制作人员 + 联系方式）、回到顶部按钮、滚动进度条。

## 三、目录结构

```
web-final-project/
├── index.html              主页（必须命名为 index.html）
├── jieqi.html              二十四节气
├── shici.html              节气诗词
├── hudong.html             节气互动
├── ai.txt                  本次作业使用的全部 AI 提示词记录
├── README.md               本说明
├── robots.txt              搜索引擎抓取规则
├── sitemap.xml             站点地图（4 个页面）
├── css/
│   ├── base.css            变量、重置、排版基础、通用组件、动画、响应式
│   └── main.css            各页面与业务组件样式
├── js/
│   └── main.js             导航、滚动显现、计数、筛选、测验、留言、回到顶部
├── images/                 全部插画与纹理（程序化原创生成）
│   ├── hero.jpg            首页主视觉（1920×1080）
│   ├── header-bg.jpg       内页页头横幅
│   ├── season-spring.jpg / season-summer.jpg / season-autumn.jpg / season-winter.jpg
│   ├── poem-spring.jpg / poem-autumn.jpg / poem-snow.jpg
│   ├── paper.jpg           宣纸纹理（可无缝平铺）
│   ├── seal.png            朱红印章
│   └── video-poster.jpg    演示视频封面
│   └── lecture-poster.jpg  口播讲解封面（占位，录制后自动替换）
├── audio/
│   └── guqin.mp3           原创古琴风背景音乐（约 42 秒）
└── video/
    ├── demo.mp4            演示视频（1280×720，约 84 秒，约 5 MB）
    └── lecture.mp4         口播讲解视频（720p，约 8.9 MB，176 秒）
```

## 四、考核要求对照

| 考核要求 | 实现位置 |
| --- | --- |
| 首页 + 至少 2 个子页面 | 1 首页 + 3 子页面 |
| 导航栏 | `.site-header`，全站统一，含当前页高亮与移动端菜单 |
| 图文区 | 首页文化板块、诗词页图文混排（浮动） |
| 卡片布局 | 四季导览卡、节气卡、诗词卡、板块卡（CSS Grid） |
| 图片排版 | 首屏全幅背景、等比裁切卡片图、图文左右分栏 |
| 中式配色 | 宣纸白 `#f6f1e4` / 墨色 `#22281f` / 朱红 `#a8322d` / 描金 `#b08d57` |
| CSS 选择器 | 标签、类、ID、后代、子代、属性、伪类（`:hover`/`:nth-child`）、伪元素（`::before`/`::after`） |
| 盒子模型 | 统一 `box-sizing: border-box`，内外边距与圆角阴影体系 |
| 浮动 / 弹性布局 | 诗词页 `float` 图文混排；导航与页脚 `flex`；卡片 `grid` |
| 背景 / 边框 / hover | 多重背景（纹理 + 渐变）、1px 描边体系、卡片悬浮位移与阴影过渡 |
| 禁用第三方框架 | 全站零依赖，纯手写 |
| 页脚 | 版权声明 + 制作人员 + 邮箱 / 电话 |
| 表单控件 | 留言板：`input`、`select`、`range`、`textarea`、`checkbox`、`button` |
| 表格 | 节气时间表（表头、斑马纹、悬停高亮） |
| 有序 / 无序列表 | 农事与习俗双无序列表；节气顺序使用 `ol` |
| 音频 | 诗词页 `<audio controls>` 播放原创配乐 |
| 视频 | 首页 `<video controls poster>` 嵌入演示视频 |
| 动画 | 关键帧（印章旋转、跑马灯、滚动提示）、过渡动画、滚动显现 |
| JavaScript 交互 | 导航、筛选、测验判分、留言校验与持久化、回到顶部 |
| 代码规范 | 统一缩进、区块注释、UTF-8 无乱码、无表格错位 |
| 演示视频 ≤3 分钟 / ≤10MB | `video/demo.mp4`（84 秒 / 5.1 MB），已嵌入首页 |

## 五、本地运行

无需构建、无需安装依赖：

1. 直接双击 `index.html`；或
2. 用任意静态服务器（推荐，避免个别浏览器对本地文件的限制）：

```bash
# Python 3
python -m http.server 8000
# 然后访问 http://localhost:8000
```

## 六、部署到 GitHub Pages

```bash
git init
git add .
git commit -m "feat: 四时有序 · 节气里的中国 期末作业"
git branch -M main
git remote add origin https://github.com/j2310717843-star/sishi-youxu.git
git push -u origin main
```

然后在仓库页面：**Settings → Pages → Build and deployment → Source 选择 `Deploy from a branch` → Branch 选择 `main` / 根目录 → Save**。
约 1 分钟后访问 `https://j2310717843-star.github.io/sishi-youxu/`。

> 记得把本文件开头与 `video/demo.mp4` 片尾卡片中的 `j2310717843-star` 一并替换成真实用户名。
> 若要替换视频片尾卡片，重新运行 `build/make_video.py` 即可（需本机安装 FFmpeg 与 Python）。

## 七、素材与原创性

- 全部插画（山水、四季、诗词配图、宣纸纹理、印章、视频封面）由 `build/gen_images.py`
  使用 Python（Pillow + NumPy）**程序化绘制生成**，不使用任何第三方图片素材。
- 背景音乐由 `build/gen_audio.py` 按 D 宫五声音阶**程序化合成**，无版权风险。
- 演示视频由 `build/make_tour.py` + `build/make_video.py` 自动合成（无头浏览器截屏 + FFmpeg 运镜）。
- 制作过程中使用的全部 AI 提示词见根目录 `ai.txt`。
- 页面结构、样式与交互脚本均手写完成。

## 八、浏览器兼容

Chrome / Edge / Firefox / Safari 最新版本；已适配 1440 / 1024 / 768 / 375 宽度断点。
开启了 `prefers-reduced-motion` 的系统会关闭动画，保证可读性。

## 九、线上验收记录

部署完成后（2026-12-08）对线上站点做了一轮完整验收，结果如下。

**页面可达性**

| 地址 | 状态 | 校验内容 |
| --- | --- | --- |
| `/`（index.html） | 200 | 标题、导航、四季导览、节气长廊、视频区、页脚信息 |
| `/jieqi.html` | 200 | 24 张节气卡（含三候）、24 行时间表、农事 `ol` / 习俗 `ul` |
| `/shici.html` | 200 | 图文混排、六首诗词卡、音频面板、引言块 |
| `/hudong.html` | 200 | 5 题测验、留言表单全套控件、评分区 |
| `/css/main.css` | 200 | 15 个模块样式完整下发 |

**静态资源**

- 图片 12 个、音频 1 个、视频 1 个均返回真实媒体类型（`image/png`、`audio/mp3`、`video/mp4`），无 404。
- GitHub Pages 运行在 Linux 上，路径**区分大小写**：已逐条比对四个 HTML 的 `src` / `href` / `poster` 与两份 CSS 的 `url()` 引用，与实际文件名完全一致，线上不会出现裂图或空音频。

**其他检查**

- HTML 中零外链框架引用（扫描 bootstrap / vue / react / jquery / tailwind 均为 0）。
- `git status` 干净，仓库 30 个文件与本地源目录逐字节一致；交付 zip 与源目录逐字节一致（30 条目）。

## 十、性能与体积

全站 6.71 MB，其中视频占 4.9 MB，静态代码仅约 55 KB，属于「代码极轻、素材为主」的结构。

| 项目 | 体积 | 说明 |
| --- | --- | --- |
| `video/demo.mp4` | 4,909 KB | 1280×720 / 84 秒 / H.264 + AAC，`preload="metadata"` 不阻塞首屏 |
| `images/`（12 张） | 1,133 KB | 最大 `hero.jpg` 246 KB；卡片图 78–108 KB |
| `audio/guqin.mp3` | 657 KB | 42 秒，按需点击播放 |
| `css/` + `js/` | 55 KB | 无框架、无构建、无外部字体请求 |

优化措施：

- 首屏主视觉 `hero.jpg` 控制在 246 KB，其余图片均为内容区按需加载素材。
- 全站零第三方请求（无 CDN、无字体外链），首屏只需 1 个 HTML + 2 个 CSS + 1 个 JS + 1 张主图。
- 视频与音频均设置 `preload="metadata"`，首屏不下载媒体正文。
- 动画统一使用 `transform` / `opacity` 触发合成层，避免布局重排；并提供 `prefers-reduced-motion` 降级。

## 十一、作者

- 制作人：蒋国豪（Web 前端设计）
- 班级：17 班　学号：243817311710
- 邮箱：2310717843@qq.com
- 电话：182-2808-8059
- 在线预览：<https://j2310717843-star.github.io/sishi-youxu/>
- 源码仓库：<https://github.com/j2310717843-star/sishi-youxu>

## 十二、口播讲解视频接入说明

首页已预留「口播讲解」区块（`index.html` 中 `id="lecture"`），已接入 `video/lecture.mp4`（1280×720 / 25fps / 176 秒（2 分 56 秒）/ 约 8.9 MB，含 2 秒印章片头与片尾署名，已剪除长停顿、做响度标准化并压到 10 MB 以内）。

此后如需替换讲解视频：

1. 把文件命名为 `lecture.mp4`（H.264 + AAC，建议 720p/1080p，控制在 10–20 MB），放进 `video/` 目录；
2. 打开 `index.html`，找到 `id="lecture"` 区块里 `<div class="video-soon">` 整块（含其注释），
   替换为区块内注释中给出的 `<video id="lectureVideo" ...>` 代码；
3. 若想换封面，把视频第一帧截图另存为 `images/lecture-poster.jpg` 即可。

压缩参考（FFmpeg，1080p 输入压到约 15 MB）：

```bash
ffmpeg -i 原始录像.mp4 -c:v libx264 -crf 26 -preset slow -vf "scale=1280:-2" \
       -c:a aac -b:a 128k -movflags +faststart video/lecture.mp4
```
