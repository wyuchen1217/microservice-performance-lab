# Microservice Performance Lab · 01
## 一个请求如何变成一条响应？

只需 Python 3.8+ 标准库。此服务仅用于本机学习。在含有 server.py 的目录打开 PowerShell，运行 `py server.py`。如果没有 py 命令，可用 `python` 替代。窗口保持开启，在另一个 PowerShell 窗口运行下面的命令。

```powershell
curl.exe -i http://127.0.0.1:8000/health
curl.exe -i http://127.0.0.1:8000/orders/1
```

先对比首行的状态码，再看空行下方的响应体。浏览器也可以打开这两个地址。浏览器可能额外请求 /favicon.ico，忽略这条日志即可。

## 跟踪一次 GET

1. 客户端连接本机 8000 端口。服务端收到 GET 请求后调用 do_GET。
2. urlsplit 提取路径。试着访问 /health?probe=1，预测传给 route 的字符串。
3. route 返回一个二元组。Python 用 status, data 分别接收状态码和字典。
4. json.dumps 将字典转成 JSON 文本，encode 转成字节。Content-Length 记录响应体的字节数。
5. 响应头结束后，wfile.write 写出响应体。

## 练习 · 第一张订单

运行 `py check.py` 确认基础检查通过。接着运行 `py check.py --exercise`，观察哪一项失败。检查脚本使用临时端口，能独立运行。

只改 server.py 中 route 函数的 TODO 处。让 GET /orders/1 返回 200 和 `{"order_id": 1, "status": "created"}`。订单号用整数。保留 /health 和其他路径的行为，尤其是 /orders/2 仍要返回 404。暂不连接数据库。

保存后再次运行 `py check.py --exercise`。看到 5/5 passed 后，回到原服务窗口按 Ctrl+C，再运行 `py server.py` 让修改生效。用原来的两条 curl 命令验证。

## 实验记录

| 请求 | 修改前状态码 | 修改后状态码 | 对应代码分支 |
| --- | --- | --- | --- |
| /health | | | |
| /orders/1 | | | |
| /orders/2 | | | |

停止服务后重试同一个请求。连接失败与收到 HTTP 404 有什么区别？用一句英文说明你的观察。

如果 8000 已被占用，将 server.py 末尾两处 8000 和访问地址中的端口一起改为 8001。
