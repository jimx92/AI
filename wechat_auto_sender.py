import json
import time
from dataclasses import dataclass
from pathlib import Path

import pyautogui
import schedule
from pywinauto import Application
from pywinauto.findwindows import ElementNotFoundError


@dataclass
class Config:
    contact_name: str
    run_time: str
    wechat_title: str
    search_box_hint: str
    send_hotkey: str


def load_config(path: Path) -> Config:
    data = json.loads(path.read_text(encoding="utf-8"))
    return Config(
        contact_name=data["contact_name"],
        run_time=data["run_time"],
        wechat_title=data.get("wechat_title", "微信"),
        search_box_hint=data.get("search_box_hint", "搜索"),
        send_hotkey=data.get("send_hotkey", "enter"),
    )


def _connect_wechat(title_re: str):
    app = Application(backend="uia")
    try:
        app.connect(title_re=title_re)
    except ElementNotFoundError as exc:
        raise RuntimeError("未找到微信主窗口，请确认微信已打开并可见。") from exc
    return app


def _find_left_list(window):
    lists = window.descendants(control_type="List")
    if not lists:
        raise RuntimeError("未找到左侧联系人列表，请确认微信窗口未被遮挡。")
    # Prefer the list with the most items (recent chats list)
    return max(lists, key=lambda lst: len(lst.children()))


def _list_has_contact(list_ctrl, contact_name: str):
    for item in list_ctrl.children(control_type="ListItem"):
        name = item.window_text() or item.element_info.name
        if contact_name in name:
            item.click_input()
            return True
    return False


def _scroll_search_contact(list_ctrl, contact_name: str, timeout_s: float = 2.0) -> bool:
    rect = list_ctrl.rectangle()
    center_x = rect.left + rect.width() // 2
    center_y = rect.top + rect.height() // 2

    end_time = time.time() + timeout_s
    while time.time() < end_time:
        if _list_has_contact(list_ctrl, contact_name):
            return True
        pyautogui.scroll(-400, x=center_x, y=center_y)
        time.sleep(0.2)
    return False


def _search_contact(window, contact_name: str, search_box_hint: str) -> None:
    edits = window.descendants(control_type="Edit")
    search_edit = None
    for edit in edits:
        name = edit.window_text() or edit.element_info.name
        if search_box_hint in name:
            search_edit = edit
            break

    if search_edit is None and edits:
        search_edit = edits[0]

    if search_edit is None:
        raise RuntimeError("未找到搜索框，请检查微信界面。")

    search_edit.click_input()
    search_edit.type_keys("^a{BACKSPACE}")
    search_edit.type_keys(contact_name, with_spaces=True)
    time.sleep(0.5)

    # Try click first search result list item
    try:
        results = window.descendants(control_type="ListItem")
        for item in results:
            name = item.window_text() or item.element_info.name
            if contact_name in name:
                item.click_input()
                return
    except Exception:
        pass

    pyautogui.press("enter")


def _send_message(send_hotkey: str) -> None:
    if send_hotkey.lower() == "enter":
        pyautogui.press("enter")
    else:
        pyautogui.hotkey(*send_hotkey.split("+"))


def run_once(config: Config) -> None:
    app = _connect_wechat(config.wechat_title)
    window = app.window(title_re=config.wechat_title)
    window.set_focus()

    left_list = _find_left_list(window)
    found = _scroll_search_contact(left_list, config.contact_name, timeout_s=2.0)
    if not found:
        _search_contact(window, config.contact_name, config.search_box_hint)

    time.sleep(0.5)
    _send_message(config.send_hotkey)


def main() -> None:
    config = load_config(Path(__file__).with_name("config.json"))

    schedule.every().day.at(config.run_time).do(run_once, config)

    print(f"已启动：每天 {config.run_time} 自动发送给 {config.contact_name}")
    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    main()
