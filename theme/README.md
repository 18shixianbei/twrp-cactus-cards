# Redmi 6A（cactus）TWRP 深色主题

名称改回 TWRP，深色（纯黑底），排版沿用 321X 的 119 个页面结构。

- 成品：`TWRP-black-cactus.zip`
- 源码：`src/`
- 自检：`check_theme.py`

## 安装

1. 改名 `ui.zip`
2. 放进内置存储 `TWRP/theme/ui.zip`
3. 重启 Recovery

失败自动回退内置主题。还原：删掉 `ui.zip` 重启。

## 这一版修了什么

### 1. 标题错位（你指出的主要问题）

上一版我把标题挪到了 x=48，而返回按钮占 x=12..156，**两者直接重叠**。
现在标题改用独立的 `ab_title_x=192`（在按钮右侧），y=92 与按钮垂直居中对齐。

顺带修掉了一个隐患：`col1_x_indent` 这个变量同时被「菜单文字」和「标题」使用，
改它会连累菜单。所以给标题单独开了 `ab_title_x`，两处互不影响。

### 2. 名称

`<title>` 从 `YARP` 改回 `TWRP`，`actionbar_logo` 图里的字标也重画成 `TWRP`，
右上角版本号显示 `3.7.0`。

### 3. 其他页面的观感

上一版确实只换了配色，这版补了这些：

- 顶栏由彩色条改纯黑，三个顶栏模板（`ab` / `ab_ex` / `ab_tab`）全部生效
- 去掉状态栏那层半透明叠色（YARP 是整块纯黑）
- 标题字号 60 → 88
- 列表行距 `slidervalue_lineh` 6 → 12、行内留白 → 96，行与行更松
- 列表文字间距 `fileselector_spacing` 0 → 8
- 分隔线 2px → 1px（发丝线）
- 硬编码的 `#FF0000` / `#FFFF00FF` 统一为主题色

## 必须说清的一个限制

**其他界面做不到 YARP 那种圆角卡片列表。**

YARP 是 TWRP 12.1 的衍生版，它的列表能画圆角卡片是因为 12.1 的渲染层支持。
你这台机器的 TWRP 是 3.7.0_9，`styles.xml` 里列表样式只支持四个属性：

```xml
<style name="listbox">
    <background color="..."/>     <!-- 只能是纯色 -->
    <fastscroll rectcolor="..."/>
    <icon selected=".." unselected=".."/>
    <font resource=".." color=".." highlightcolor=".."/>
</style>
```

没有 `cornerradius` 之类的属性。所以 3.7 上列表只能做到「纯色背景 + 发丝分隔线 + 大行距」，
做不到独立圆角卡片。主页那些圆角卡片之所以能实现，是因为它们是我画的 PNG。

真要圆角卡片列表，只有两条路：换 YARP 那种 12.1 的 recovery，或改 TWRP 源码重新编译。

## 布局变量的耦合警告

321X 的几何是精算好的、彼此咬合的。这版我试过把顶栏加高 60px，结果：

- 第 8、9 个菜单行被底栏压住
- 内容区与顶栏重叠

已经全部还原。**改任何 `ab_*` / `row*_y` / `mb_row*_y` 都要同时核对其它的行位置**，
不能单独加高。`check_theme.py` 只查引用完整性，查不出几何重叠。


## 圆角卡片列表：已改为走源码补丁

上一版我说「3.7 做不到圆角卡片」，那是只改主题的情况下的确如此。
现在改走源码：补丁在 `../patch/`。

`styles.xml` 里已经写好三个新标签（`<card>` / `<rowgap>` / `<cornerradius>`）：

```xml
<style name="listbox">
    <background color="%background%"/>
    <card color="%row_card%"/>
    <rowgap height="%row_gap%"/>
    <cornerradius value="%row_radius%"/>
```

对应 `ui.xml` 里新增的变量：

| 变量 | 值 |
| --- | --- |
| `row_card` | `#1C1C1E` |
| `row_gap` | 10 |
| `row_radius` | 26 |

**没打补丁的 recovery** 会忽略这三个标签，列表照常渲染成纯色底 + 分隔线，
不会报错、不会回退（这几个标签在 `<style>` 内，不参与页面元素类型分派）。

**打了补丁的 recovery** 才会真正画出逐行圆角卡片。

编译步骤见 `../patch/README.md`（用 GitHub Actions，本机编不了）。

## 验证状态

已验证：198 张图尺寸与原主题逐张一致；`check_theme.py` 复查引用完整；XML 可解析；
打包后解压复检通过。

未验证：**仍未上真机**。`preview.png` 是按变量复刻的示意，不是截图。
二级页面的标题位置我按坐标核算过（标题 192 起、按钮 12..156，x 不重叠），
但真机字体宽度差异可能让标题万一过长时靠近右侧按钮。

## themeversion

`3.7.0_9`（android-9.0 分支）要求 5，当前就是 5。换 12.1 系的 recovery 需改成 6。
