# 用 Python 调用 XEL 的 wan2.7-image-pro 生成 8:1 全景图

本案例由 XEL 维护。我们用同一组参数做了两次调用。2026 年 11 月 6 日返回了一张 3072 × 384 的 PNG；12 月 2 日复测时，上游拒绝模型访问，HTTP 403，未生成图片。需要在项目里使用时，请先查看[模型详情页的接入与价格](https://xel.ailx66.com/pricing/wan2.7-image-pro#wan-python-example)。

![11 月 6 日的原始输出：左侧针叶林、中间山峰与湖面倒影、右侧木栈桥](wan2.7-image-pro/result.png)

## 请求和实际扣费

| 项目 | 11 月 6 日成功调用的记录 |
| --- | --- |
| 接口 | `POST https://xel.ailx66.com/v1/images/generations` |
| 模型与密钥分组 | `wan2.7-image-pro`，`default` |
| 请求参数 | `size="3072x384"`，`n=1` |
| 输出 | 1 张 PNG，3072 × 384 像素，2,315,357 字节 |
| API 响应时间 | 29.49 秒，另需下载图片 |
| 实际扣费 | 17,123 额度单位，按 500,000 单位兑 1 美元折算为 **0.034246 美元** |

请求的提示词如下。左、中、右三个方位分别指定了画面元素，方便在这张超宽图中检查构图。

> A continuous panoramic landscape photograph of an alpine lake at sunrise, forest on the left, mountains in the center and a wooden pier on the right. Wide horizontal composition, no text.

XEL 按同一请求核对了调用记录和扣费记录，并从原始 PNG 文件读取了尺寸。这个价格和耗时来自一次成功请求。完整参数、图片 SHA-256 和复测状态见[实测记录](wan2.7-image-pro/receipt.json)。

## 运行示例

需要 Python 3 和有对应模型权限的 XEL API 密钥。以下命令在 macOS 或 Linux 的终端中运行。仅使用 Python 标准库。每次执行发送一次生成请求，成功调用按账户费率计费。

```sh
git clone https://github.com/rianwan1-cmd/xel-api-examples.git
cd xel-api-examples
python3 -c 'import getpass, os, runpy; os.environ["XEL_API_KEY"] = getpass.getpass("XEL API key: "); runpy.run_path("wan2.7-image-pro/generate.py", run_name="__main__")'
```

已经通过环境变量设置 `XEL_API_KEY` 时，直接运行 `python3 wan2.7-image-pro/generate.py`。成功后图片会保存在当前目录，文件名为 `panorama` 加返回格式的扩展名。相同提示词再次生成时，画面可能不同。

如果遇到 403，请核对分组和模型访问权限。若遇到超时，请先查账户调用记录，再决定是否重试。[查看完整 Python 示例](wan2.7-image-pro/generate.py)

## 提交你的复测结果

欢迎实际使用过这个接口的开发者在 [GitHub Issues](https://github.com/rianwan1-cmd/xel-api-examples/issues) 记录成功或失败的结果。请写明日期、模型、分组、请求尺寸、返回尺寸或 HTTP 状态码，以及你的观察。附图或贴出报错前，请移除密钥、签名下载地址和账户信息。
