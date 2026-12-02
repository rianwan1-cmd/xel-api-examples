"""Generate one panorama via XEL, using Python 3 and its standard library."""
import base64
import json
import os
from pathlib import Path
import sys
from time import monotonic
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

ENDPOINT = "https://xel.ailx66.com/v1/images/generations"
PARAMETERS = {
    "model": "wan2.7-image-pro",
    "prompt": (
        "A continuous panoramic landscape photograph of an alpine lake at sunrise, "
        "forest on the left, mountains in the center and a wooden pier on the right. "
        "Wide horizontal composition, no text."
    ),
    "n": 1,
    "size": "3072x384",
}


class SecureRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if req.get_method() != "GET" or urlsplit(newurl).scheme != "https":
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def generate(key):
    opener = build_opener(SecureRedirects())
    request = Request(ENDPOINT, data=json.dumps(PARAMETERS).encode(),
                      headers={"Authorization": "Bearer " + key,
                               "Content-Type": "application/json"})
    start = monotonic()
    with opener.open(request, timeout=360) as response:
        entries = json.load(response)["data"]
        request_id = response.headers.get("X-Oneapi-Request-Id")
    api_seconds = round(monotonic() - start, 2)
    if len(entries) != 1:
        raise ValueError("返回的图片数量与请求不符")
    item = entries[0]
    if item.get("b64_json"):
        image = base64.b64decode(item["b64_json"], validate=True)
    else:
        url = item["url"]
        if urlsplit(url).scheme != "https":
            raise ValueError("图片下载需要 HTTPS")
        with opener.open(url, timeout=120) as response:
            image = response.read()
    return image, request_id, api_seconds


def image_extension(image):
    if image.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if image.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if image[:4] == b"RIFF" and image[8:12] == b"WEBP":
        return "webp"
    raise ValueError("返回内容不是可识别的 PNG、JPEG 或 WebP 图片")


if __name__ == "__main__":
    key = os.environ.get("XEL_API_KEY")
    if not key:
        sys.exit("请设置 XEL_API_KEY")
    try:
        image, _, seconds = generate(key)
        path = Path("panorama." + image_extension(image))
        path.write_bytes(image)
        print(f"图片已保存到 {path}，API 响应耗时 {seconds:.2f} 秒")
    except HTTPError as error:
        sys.exit(f"HTTP {error.code}。请先核对账户调用记录，再决定是否重试。")
    except (ValueError, OSError, KeyError, TypeError) as error:
        sys.exit(f"调用未完成（{type(error).__name__}）。请先核对账户调用记录。")
