# TWRP 圆角卡片列表 — Redmi 6A (cactus)

给 TWRP 3.7 的列表渲染加逐行圆角卡片，让主题能画出 YARP 那种「一行一张卡」的效果。

| 内容 | 说明 |
| --- | --- |
| `twrp-scrolllist-cards.patch` | 源码补丁，7 hunks，改 `gui/scrolllist.cpp` 和 `gui/objects.hpp` |
| `theme/` | 配套主题，已写好 `<card>` / `<rowgap>` / `<cornerradius>` 标签 |
| `.github/workflows/build-recovery.yml` | 一键编译出 recovery 镜像 |

## 为什么需要改源码

TWRP 3.7 的 `GUIScrollList::RenderStdItem` 逐行只能做三件事：`gr_fill` 画直角矩形高亮、`gr_blit` 贴图标、`gr_textEx_scaleW` 写文字。minui 只提供轴对齐填充和整图贴图，**没有圆角矩形 API**。所以不改代码，列表永远是「纯色底 + 分隔线」。

## 补丁给主题加了什么

```xml
<style name="listbox">
    <background color="%background%"/>
    <card color="%row_card%"/>           <!-- 每行卡片填充色 -->
    <rowgap height="%row_gap%"/>         <!-- 行间距 -->
    <cornerradius value="%row_radius%"/> <!-- 圆角半径 -->
```

圆角用逐行 `gr_fill` 逼近：第 i 行内缩 `r - sqrt(r² - (r-i)²)`。在 recovery 的行高下与真实圆弧无差别，每行几十次填充，开销可忽略。

`hasRowCard` 默认 false，主题不写 `<card>` 时行为与原版完全一致。

## 兼容性

**没打补丁的 recovery 装这个主题不会坏。** 这三个标签在 `<style>` 内，而 `Page::Parse` 只遍历 `<page>` 的直接子元素做类型分派，所以它们不会被当成未知元素，只是被忽略——列表退回「纯色底 + 分隔线」。

## 编译

本机（ARM64 手机）编不了：无编译器、可用磁盘 17 GB、AOSP 需 200 GB+。

用 Actions：

1. Actions → **Build TWRP with rounded row cards** → Run workflow
2. 默认参数已对准 `3.7.0_9`：
   - manifest `TeamWin/platform_manifest_twrp_aosp` @ `android-9.0`
   - device tree `TeamWin/android_device_xiaomi_cactus` @ `android-9.0`
3. 产物在 Artifacts · `recovery-cactus-cards`

工作流有一道防呆：补丁打完会 `grep` 确认 `DrawRowCard` 和 `hasRowCard` 真的进了源码，打不上直接失败，不会静默产出没打补丁的镜像。

## 状态

- 补丁 7 个 hunk 已对着 `android-9.0` 真实源码核对上下文，全部可匹配
- **尚未编译验证**（本机无编译器），首次 CI 若报错请带日志反馈
- 烧写 recovery 有风险，刷前备份现有 recovery 分区，或留好官方 `twrp-3.7.0_9-0-cactus.img`
