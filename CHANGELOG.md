# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.1.2] - 2026-06-22 · Public Release

### Changed (公开版改造)

- **README.md**: 新建面向新用户的功能介绍文档（8.3KB）
- **SKILL.md**: 从内部 42KB 精简到公开版 11KB（73% 瘦身）
  - 删: 内部实战记录表、个人测算案例、即时通讯群组 ID、内部平台集成
  - 留: 完整 9 步 SOP、5 步判定流程、v2.1 三条新铁律、18 占分类、特殊情況处理
- **references/**: 净化为方法论公开版
  - 删: `v21-实战复盘-2026-06-22.md`（整篇为内部实战记录）
  - 改: `football-divination.md` 删实战命中统计表，保留方法论
  - 改: `stock-divination.md` 删持仓实战记录，保留 v2.1 强约束
  - 改: `casebook-workflow.md` 删即时通讯平台集成段，保留工作流
- **cast_now.py**: 注释通用化（hermes → plum-blossom CLI）
- **template**: 占主称呼通用化（占主习惯，替代个人名引用）

### Kept (核心计算与功能未变)

- `plum_core.py` 核心计算逻辑
- `lunar.py` 公历农历转换
- `cast_now.py` / `cast_lunar.py` / `cast_numbers.py` CLI 起卦脚本
- `scripts/cast_by_lunar_validate.py` 起卦元数据自检（v2.1 强约束）
- `references/basic-knowledge.md` 通用知识速查
- `templates/casebook-horizontal-comparison.md` 案例库对比表模板

---

## [2.1.1] - 2026-06-21

### Fixed
- 起卦时小时数 24 小时制强制校验（避免错位事故）

## [2.1.0] - 2026-06-20

### Added
- v2.1 三条新铁律
  - 用旺 + 用生体 = 用进体退
  - 6 爻动看变卦
  - 卦名 + 体用联合判
- 强约束: 比分给区间 / 应期给 3 段

## [2.0.0] - 2026-06-20

### Added
- Step 4.5 自大陷阱铁律
- 应期/比分降权

## [1.0.0] - 2026-06-19

### Added
- 初版上线
- Step 4.5 卦名优先铁律
- 起卦脚本集（系统时间/农历/数字）
- 案例库工作流

---

## 版本号说明

- **主版本号 (Major)**: 不兼容的 API 变更
- **次版本号 (Minor)**: 向后兼容的功能新增
- **修订号 (Patch)**: 向后兼容的问题修正

[2.1.2]: https://github.com/vinsonlizt-droid/plum-blossom-divination-v2/releases/tag/v2.1.2
[2.1.1]: https://github.com/vinsonlizt-droid/plum-blossom-divination-v2/releases/tag/v2.1.1
[2.1.0]: https://github.com/vinsonlizt-droid/plum-blossom-divination-v2/releases/tag/v2.1.0
[2.0.0]: https://github.com/vinsonlizt-droid/plum-blossom-divination-v2/releases/tag/v2.0.0
[1.0.0]: https://github.com/vinsonlizt-droid/plum-blossom-divination-v2/releases/tag/v1.0.0
