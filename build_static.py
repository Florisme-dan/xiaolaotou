# -*- coding: utf-8 -*-
"""Build the Flask home page into a static index.html for GitHub Pages."""

import importlib.util
import json
import os
import shutil
import sys


here = os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
static_dir = here

config_path = os.path.join(here, "config.json")
default_config_path = os.path.join(here, "default", "default_config.json")


def load_config():
    """Load config.json, restore it from the default config, or use safe defaults."""
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return data
            print("警告：config.json 顶层不是对象，准备恢复默认配置")
        except (OSError, json.JSONDecodeError) as exc:
            print(f"警告：无法读取 config.json：{exc}")

    if os.path.exists(default_config_path):
        try:
            print(f"从 {default_config_path} 恢复 config.json")
            shutil.copy2(default_config_path, config_path)
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return data
        except (OSError, json.JSONDecodeError) as exc:
            print(f"警告：无法恢复默认配置：{exc}")

    print("警告：使用内置最小配置")
    return {
        "name": "Example User",
        "bio": "Python Developer",
        "github_url": "https://github.com/example",
        "introduction_file": "Introduction.md",
        "theme": {},
        "background": {"image": "background.jpg"},
        "contact": {},
    }


config = load_config()
background_image = config.get("background", {}).get("image", "background.jpg")

# Ensure the configured background exists. The app itself uses root/static fallbacks.
if background_image and not os.path.exists(os.path.join(here, background_image)):
    default_background = os.path.join(here, "default", background_image)
    if os.path.exists(default_background):
        shutil.copy2(default_background, os.path.join(here, background_image))
        print(f"已从 default 目录恢复背景图：{background_image}")

print("正在准备生成静态文件...")

try:
    spec = importlib.util.spec_from_file_location("app", os.path.join(here, "app.py"))
    if spec is None or spec.loader is None:
        raise RuntimeError("无法加载 app.py")

    app_module = importlib.util.module_from_spec(spec)
    sys.modules["app"] = app_module
    spec.loader.exec_module(app_module)

    if not hasattr(app_module, "app"):
        raise RuntimeError("app.py 中未找到 app 实例")

    # Flask 2's deprecated before_first_request hook must be triggered by a request.
    print("使用 Flask 测试客户端获取首页内容...")
    client = app_module.app.test_client()
    response = client.get("/")

    if response.status_code != 200:
        raise RuntimeError(f"无法获取首页内容，状态码：{response.status_code}")

    html_path = os.path.join(static_dir, "index.html")
    if os.path.exists(html_path):
        backup_path = os.path.join(static_dir, "index.html.bak")
        if os.path.normpath(html_path) != os.path.normpath(backup_path):
            shutil.copy2(html_path, backup_path)
            print(f"已备份现有 index.html 到：{backup_path}")

    with open(html_path, "wb") as f:
        f.write(response.data)
    print(f"静态 HTML 已保存到：{html_path}")

except Exception as exc:
    print(f"错误：生成静态文件时出现异常：{exc}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Copy only resources that are part of the final static site.
print("正在复制必要的静态资源...")
for resource in (background_image,):
    if not resource:
        continue

    candidates = (
        os.path.join(here, "static_build", resource),
        os.path.join(here, resource),
        os.path.join(here, "default", resource),
    )
    src = next((path for path in candidates if os.path.isfile(path)), None)
    if src is None:
        print(f"警告：未找到背景资源：{resource}")
        continue

    dst = os.path.join(static_dir, resource)
    try:
        if os.path.abspath(src) == os.path.abspath(dst):
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst):
            backup_path = f"{dst}.bak"
            shutil.copy2(dst, backup_path)
            print(f"已备份现有资源：{backup_path}")
        shutil.copy2(src, dst)
        print(f"已复制资源：{resource}")
    except shutil.SameFileError:
        pass

print("\n静态文件构建完成！")
print(f"静态 HTML 文件：{os.path.join(static_dir, 'index.html')}")
