# 相册照片目录

把日常照片放到本目录，再运行项目根目录的 `add_photo.ps1` 一键登记到 `photos.json`。

- 支持 .jpg / .jpeg / .png / .gif / .webp
- `photos.json` 每条记录字段：
  - `file`：相对站点根目录的路径，例如 `photos/2026-12-06-001.jpg`
  - `date`：拍摄日期，例如 `2026-12-06`
  - `caption`：照片说明（可留空字符串）
- 不要手动删除 `photos.json`；新增照片请走脚本，避免清单和文件对不上。
