# -*- coding: utf-8 -*-
"""
一键把日常照片登记到站点相册：复制进 photos/ 并追加写入 photos.json。

用法（在站点根目录下执行）：
  python add_photo.py "D:/照片/1.jpg" --caption "西山黄昏"
  python add_photo.py a.jpg b.png --date 2026-12-06 --caption "周末散步" --push

参数：
  images        照片文件路径，可一次多张
  --date        拍摄日期，默认今天，格式 YYYY-MM-DD
  --caption     照片说明，可留空
  --push        登记完成后自动提交并推送到 main（走 Actions 自动上线）
"""
import os
import sys
import json
import shutil
import argparse
import datetime
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
PHOTOS_DIR = os.path.join(ROOT, 'photos')
JSON_PATH = os.path.join(ROOT, 'photos.json')
ALLOWED = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}


def load_photos():
    """读取现有清单；缺失/损坏时返回空列表。"""
    if not os.path.exists(JSON_PATH):
        return []
    try:
        with open(JSON_PATH, 'r', encoding='utf-8-sig') as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (ValueError, json.JSONDecodeError):
        return []


def unique_name(date, ext, existing):
    """生成不与现有记录/文件重名的文件名。"""
    seq = 1
    while True:
        name = f"{date}-{seq:03d}{ext}"
        rel = f"photos/{name}"
        if rel not in existing and not os.path.exists(os.path.join(PHOTOS_DIR, name)):
            return name, rel
        seq += 1


def main():
    ap = argparse.ArgumentParser(description='添加相册照片')
    ap.add_argument('images', nargs='+', help='照片文件路径，可多张')
    ap.add_argument('--date', default=datetime.date.today().isoformat(),
                    help='拍摄日期 YYYY-MM-DD，默认今天')
    ap.add_argument('--caption', default='', help='照片说明')
    ap.add_argument('--push', action='store_true',
                    help='登记后提交并推送到 main')
    args = ap.parse_args()

    os.makedirs(PHOTOS_DIR, exist_ok=True)
    photos = load_photos()
    existing = {p.get('file') for p in photos if isinstance(p, dict)}

    added = []
    for img in args.images:
        if not os.path.exists(img):
            print(f'[跳过] 找不到文件：{img}')
            continue
        ext = os.path.splitext(img)[1].lower()
        if ext not in ALLOWED:
            print(f'[跳过] 不支持的格式 {ext}：{img}')
            continue
        name, rel = unique_name(args.date, ext, existing)
        shutil.copy2(img, os.path.join(PHOTOS_DIR, name))
        existing.add(rel)
        added.append({'file': rel, 'date': args.date, 'caption': args.caption})
        print(f'[已添加] {rel}')

    if not added:
        print('没有可添加的照片。')
        sys.exit(0)

    photos.extend(added)
    with open(JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(photos, f, ensure_ascii=False, indent=2)
    print(f'清单已更新，共 {len(photos)} 条。')

    if args.push:
        subprocess.run(['git', '-C', ROOT, 'add', '-f', 'photos.json', 'photos'], check=True)
        msg = f'新增相册照片：{args.caption}' if args.caption else '新增相册照片'
        subprocess.run(['git', '-C', ROOT, 'commit', '-m', msg], check=True)
        subprocess.run(['git', '-C', ROOT, 'push', 'origin', 'main'], check=True)
        print('已推送，等待 Actions 构建上线。')


if __name__ == '__main__':
    main()
