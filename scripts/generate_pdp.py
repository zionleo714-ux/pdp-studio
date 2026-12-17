#!/usr/bin/env python3
"""按 JSON 数组顺序提交产品图编辑请求。Python 3.10+，仅用标准库。"""

import argparse
import base64
import http.client
import json
import os
from pathlib import Path
import re
import secrets
import sys
from urllib.parse import urlsplit

ENV = ("PDP_API_KEY", "PDP_IMAGE_ENDPOINT", "PDP_IMAGE_MODEL")
FORMATS = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp"}


def arguments():
    parser = argparse.ArgumentParser(
        description=__doc__, epilog="实际提交需要环境变量 " + "、".join(ENV)
    )
    parser.add_argument("--reference", type=Path, action="append", required=True,
                        help="产品 PNG / JPEG / WebP，可重复传入")
    parser.add_argument("--screens", type=Path, required=True,
                        help="UTF-8 JSON 数组，必填 prompt，可选 negative_prompt、size")
    parser.add_argument("--size", default="1024x1536", help="默认尺寸 WIDTHxHEIGHT")
    parser.add_argument("--negative-prompt", default="", help="附加到每屏的限制")
    parser.add_argument("--output-dir", type=Path, required=True, help="结果目录")
    parser.add_argument("--only", type=int, help="只生成指定屏，从 1 开始")
    parser.add_argument("--dry-run", action="store_true", help="离线校验，不联网、不写图")
    return parser.parse_args()


def image_format(data):
    """检查容器标记，拦截常见截断文件。实际图像内容仍需逐屏查看。"""
    if (data.startswith(b"\x89PNG\r\n\x1a\n") and data[12:16] == b"IHDR"
            and b"IDAT" in data and data.endswith(b"\0\0\0\0IEND\xaeB\x60\x82")):
        return "png"
    if data.startswith(b"\xff\xd8\xff") and b"\xff\xda" in data and b"\xff\xd9" in data:
        return "jpg"
    if (data[:4] == b"RIFF" and data[8:12] == b"WEBP" and len(data) >= 20
            and int.from_bytes(data[4:8], "little") + 8 == len(data)):
        return "webp"
    raise ValueError("图像不完整或无法识别，请检查 PNG、JPEG 或 WebP 文件内容")


def has_output(stem):
    return any(stem.with_suffix("." + ext).exists() for ext in FORMATS)


def plan(args):
    rows = json.loads(args.screens.read_text(encoding="utf-8-sig"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("分屏文件应为非空 JSON 数组")
    if args.only is not None and not 1 <= args.only <= len(rows):
        raise ValueError("--only 超出屏号范围")
    if args.output_dir.exists() and not args.output_dir.is_dir():
        raise ValueError("保存路径必须是目录")
    tasks = []
    for index, row in enumerate(rows, 1):
        if args.only is not None and index != args.only:
            continue
        if not isinstance(row, dict) or set(row) - {"prompt", "negative_prompt", "size"}:
            raise ValueError(f"第 {index} 屏只支持 prompt、negative_prompt、size 字段")
        prompt = row.get("prompt")
        negative = row.get("negative_prompt", "")
        size = row.get("size", args.size)
        if not isinstance(prompt, str) or not prompt.strip() or not isinstance(negative, str):
            raise ValueError(f"第 {index} 屏需要非空 prompt 和文本类型的负向词")
        if not isinstance(size, str) or not re.fullmatch(r"[1-9][0-9]*x[1-9][0-9]*", size):
            raise ValueError(f"第 {index} 屏尺寸格式应为 WIDTHxHEIGHT，如 1024x1536")
        avoid = "；".join(s.strip() for s in (args.negative_prompt, negative) if s.strip())
        combined = prompt.strip() + ("\n\nNegative prompt / 避免：" + avoid if avoid else "")
        stem = args.output_dir / f"screen-{index:02d}"
        if stem.with_suffix(".pending").exists():
            raise ValueError(f"第 {index} 屏正在处理或状态待核对，请先检查 {stem}.pending 和服务端记录")
        if has_output(stem):
            raise ValueError(f"第 {index} 屏已有文件，请换目录或用 --only 选择其他屏")
        tasks.append((index, stem, size, combined))
    return tasks


def multipart(fields, images):
    boundary = "pdp-" + secrets.token_hex(16)
    body = bytearray()
    for name, value in fields.items():
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n'.encode())
        body.extend(value.encode("utf-8") + b"\r\n")
    field = "image" if len(images) == 1 else "image[]"
    for number, (ext, data) in enumerate(images, 1):
        body.extend((
            f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"; '
            f'filename="product-{number}.{ext}"\r\nContent-Type: {FORMATS[ext]}\r\n\r\n'
        ).encode("ascii"))
        body.extend(data)
        body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode("ascii"))
    return body, "multipart/form-data; boundary=" + boundary


def parse_endpoint(endpoint):
    url = urlsplit(endpoint)
    if not url.hostname or url.username is not None or url.fragment:
        raise ValueError("请设置完整的接口 URL，不含用户信息或片段")
    if url.scheme == "https":
        connection = http.client.HTTPSConnection
    elif url.scheme == "http" and url.hostname in {"127.0.0.1", "::1", "localhost"}:
        connection = http.client.HTTPConnection
    else:
        raise ValueError("远程端点必须使用 HTTPS，仅本机回环地址允许 HTTP")
    path = (url.path or "/") + ("?" + url.query if url.query else "")
    return connection, url.hostname, url.port, path


def submit(endpoint, key, fields, images):
    connection, host, port, path = endpoint
    body, content_type = multipart(fields, images)
    client = connection(host, port, timeout=180)
    try:
        # HTTPConnection 不跟随重定向，不向其他地址转发凭据或产品图。
        client.request("POST", path, body, {
            "Authorization": "Bearer " + key, "Content-Type": content_type,
        })
        response = client.getresponse()
        if not 200 <= response.status < 300:
            raise RuntimeError(f"接口返回 HTTP {response.status}，请核对配置和请求状态")
        raw = response.read()
    finally:
        client.close()
    try:
        encoded = json.loads(raw)["data"][0]["b64_json"]
        return base64.b64decode(encoded, validate=True)
    except (IndexError, KeyError, TypeError, ValueError) as exc:
        raise RuntimeError("接口未返回有效的 data[0].b64_json 图像") from exc


def main():
    args = arguments()
    try:
        tasks = plan(args)
        images = []
        for path in args.reference:
            data = path.read_bytes()
            images.append((image_format(data), data))
    except (ValueError, OSError) as exc:
        print(f"输入检查失败，{exc}", file=sys.stderr)
        return 2

    for number, stem, size, _ in tasks:
        print(f"第 {number} 屏  {size}  参考图 {len(images)} 张  {stem}", flush=True)
    if args.dry_run:
        print("离线检查通过，未发送请求。")
        return 0

    missing = [name for name in ENV if not os.getenv(name, "").strip()]
    if missing:
        print("未配置 " + "、".join(missing) + "，未请求出图。请使用分屏提示词离线交付。")
        return 0

    key, address, model = (os.environ[name].strip() for name in ENV)
    try:
        endpoint = parse_endpoint(address)
    except ValueError:
        print("请检查 PDP_IMAGE_ENDPOINT，使用完整 HTTPS 地址或本机回环地址。", file=sys.stderr)
        return 2
    try:
        args.output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"无法创建保存目录，{exc}", file=sys.stderr)
        return 2
    for number, stem, size, prompt in tasks:
        pending = stem.with_suffix(".pending")
        try:
            # 先独占屏号，防止并发请求。中断时保留标记，避免直接重发。
            with pending.open("xb") as out:
                if has_output(stem):
                    raise RuntimeError("另一进程已保存本屏，未发送请求")
                fields = {"model": model, "size": size, "prompt": prompt}
                content = submit(endpoint, key, fields, images)
                try:
                    destination = stem.with_suffix("." + image_format(content))
                except ValueError as exc:
                    raise RuntimeError("返回的图像不完整或格式不支持") from exc
                out.write(content)
            if os.name == "nt":
                pending.rename(destination)  # Windows 的 rename 拒绝覆盖已有文件。
            else:
                os.link(pending, destination)
                pending.unlink()
            print(f"第 {number} 屏已保存，待目检  {destination}", flush=True)
        except (OSError, ValueError, RuntimeError, http.client.HTTPException) as exc:
            reason = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
            print(f"第 {number} 屏停止，{reason}。请核对端点、图像格式及保存路径。"
                  f"已完成的文件保留，未自动重试。若有 {pending}，请先核对请求状态。", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
