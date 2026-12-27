# marp-to-renderer

项目⑤：**Marp 草稿 → slide-renderer 自动转换器**，补上项目④结论“Marp 当草稿机、定稿交渲染器”中间最后一段人肉步骤。一条命令跑通 **md → JSON 契约 → XML → 飞书在线稿** 全链路。

配套项目：[slide-renderer](https://github.com/shanqiu-123/slide-renderer)、[marp-compare](https://github.com/shanqiu-123/marp-compare)、[ppt-doctor-mcp](https://github.com/shanqiu-123/ppt-doctor-mcp)。

## 用法

```bash
# 1. 转换：Marp content.md → 渲染器 JSON（按 _class 注解解析）
python marp_to_json.py content.md out/

# 2. 渲染 + 发布（复用 slide-renderer 与 lark-cli 两步创建）
python slide_render.py out/page-01.json out/page-01.xml
lark-cli slides +create --title "草稿名"
lark-cli slides +add-slide --presentation <PID> --slide "@./out/page-01.xml"
```

## 解析规则（Marp md → JSON 契约）

| Marp 页面 | JSON 字段 |
|---|---|
| `<!-- _class: cover -->` + `##### x` + `# X` | kicker + title |
| `<!-- _class: content -->` + `##### x` + `## X` + `- 列表` | kicker + title + points(≤3) |
| `<!-- _class: kpi -->` + `## X` + `# 大数字` + 段落 | kicker + title + kpi{value,label} |
| `<!-- _class: closing -->` + `## X` | kicker + title |
| 其余普通段落 | note |
| 自动编号 | section / total_sections |

规范 front matter（`marp: true`）必须存在，否则首个 `---` 被当 YAML 吞掉封面页（Marp 原生坑，见 marp-compare）。

## 验收记录（2026-12-27）

1. **语义一致**：项目④敦煌 4 页手写 JSON vs 自动转换产物，逐字段完全相等 ✅
2. **lint**：4 页 XML 全部 release_ready=true ✅（首跑抓出渲染器 KPI 宽度 bug，见下）
3. **真机**：转换→渲染→发布一条龙，4 页截图符合 spec ✅
   验收稿：https://my.feishu.cn/slides/MNars05NmlChONdYHGaccoJ2nAe

## 顺手修了渲染器一个真 bug

首跑 lint 时 page-03 报 `text_may_overflow_shape`：slide-renderer 的 KPI 文本框宽度写死 200px，
“4.5万㎡”@68bold 估宽 261px、长标签估宽 255px，`wrap="false"` 直接溢出。项目④真机截图没露馅
只是因为溢出方向还在画布内——**lint 才是唯一裁判**。

修复（slide-renderer v0.5）：新增 `_est_text_width`，系数镜像 xml_lint 的 per-glyph 口径
（digit 0.58 / CJK 1.0 / space 0.33 / bold×1.05，手算与 lint 输出逐位吻合）；KPI 块宽度自适应、
右缘钉在 880 向左扩展，短文本保持原 200px 框不变（回归安全）；kicker 宽度同步自适应。

## 目录

- `marp_to_json.py` — 转换器主脚本
- `out/` — 转换 JSON、渲染 XML、真机截图

## License

MIT
