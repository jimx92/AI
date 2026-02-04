# WeChat Auto Sender

Windows-only automation script that clicks a指定联系人并发送已输入的消息。它会在每天指定时间执行：

1. 在微信左侧最近联系人列表中滚动查找联系人（限定 2 秒）。
2. 若未找到，则使用微信搜索栏输入联系人名称并点击结果。
3. 打开聊天后，直接点击发送（假设消息已预先输入在输入框内）。

> 该脚本依赖桌面 UI 自动化，运行时请确保微信窗口已打开且处于可见状态。

## 安装

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## 配置

编辑 `config.json`：

```json
{
  "contact_name": "张三",
  "run_time": "09:00",
  "wechat_title": "微信",
  "search_box_hint": "搜索",
  "send_hotkey": "enter"
}
```

说明：
- `contact_name`: 目标联系人名称。
- `run_time`: 每天执行的时间（24 小时制）。
- `wechat_title`: 微信主窗口标题（可保留默认“微信”）。
- `search_box_hint`: 搜索框标题提示词，默认“搜索”。
- `send_hotkey`: 发送快捷键，默认 `enter`。

## 运行

```bash
python wechat_auto_sender.py
```

## 注意事项

- 请确保微信窗口在前台或可见，否则自动化可能失败。
- 如果微信 UI 或语言不同，请调整 `wechat_title` 与 `search_box_hint`。
- 若联系人名称重复，可在搜索结果中手动确保唯一性。

