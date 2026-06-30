#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One-click launcher for qq-chat-exporter.

The script starts the local QCE/NapCat batch file, waits until the web service
is reachable, reads the locally persisted access token, and opens the browser
with the login URL.
"""

import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.parse
import webbrowser

CONFIG_FILE_NAME = "qce_auto_login_config.json"

DEFAULT_CONFIG = {
    "bat_path": "",
    "security_json": r"%USERPROFILE%\.qq-chat-exporter\security.json",
    "host": "127.0.0.1",
    "port": 40653,
    "port_wait_timeout": 600,
}

ENV_KEYS = {
    "bat_path": "QCE_BAT_PATH",
    "security_json": "QCE_SECURITY_JSON",
    "host": "QCE_HOST",
    "port": "QCE_PORT",
    "port_wait_timeout": "QCE_PORT_WAIT_TIMEOUT",
}


def default_config_path():
    return Path(__file__).resolve().with_name(CONFIG_FILE_NAME)


def expand_path(value):
    return os.path.abspath(os.path.expandvars(os.path.expanduser(value)))


def load_json_config(config_path):
    if not config_path.is_file():
        return {}

    try:
        with config_path.open("r", encoding="utf-8") as f:
            config = json.load(f)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"配置文件不是有效 JSON：{config_path}\n{exc}") from exc

    if not isinstance(config, dict):
        raise SystemExit(f"配置文件顶层必须是 JSON 对象：{config_path}")

    return config


def to_int(name, value):
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise SystemExit(f"配置项 {name} 必须是整数，当前值：{value!r}") from exc


def build_config(args):
    config_path = Path(args.config).expanduser().resolve()
    config = dict(DEFAULT_CONFIG)
    config.update(load_json_config(config_path))

    for key, env_name in ENV_KEYS.items():
        env_value = os.environ.get(env_name)
        if env_value:
            config[key] = env_value

    cli_values = {
        "bat_path": args.bat_path,
        "security_json": args.security_json,
        "host": args.host,
        "port": args.port,
        "port_wait_timeout": args.port_wait_timeout,
    }
    for key, value in cli_values.items():
        if value is not None:
            config[key] = value

    config["port"] = to_int("port", config.get("port"))
    config["port_wait_timeout"] = to_int(
        "port_wait_timeout", config.get("port_wait_timeout")
    )

    bat_path = str(config.get("bat_path", "")).strip()
    if not bat_path:
        example_path = default_config_path().with_name("qce_auto_login_config.example.json")
        raise SystemExit(
            "请先指定 napiLoader.bat 的完整路径。\n"
            f"推荐做法：复制 {example_path.name} 为 {config_path.name}，"
            "然后修改 bat_path。\n"
            "也可以设置环境变量 QCE_BAT_PATH，或运行时传入 --bat-path。"
        )

    config["bat_path"] = expand_path(bat_path)
    config["security_json"] = expand_path(str(config.get("security_json", "")))
    config["config_path"] = str(config_path)
    return config


def is_port_open(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1.0)
        return s.connect_ex((host, port)) == 0


def launch_bat(bat_path):
    if not os.path.isfile(bat_path):
        raise SystemExit(f"找不到启动脚本：{bat_path}")

    workdir = os.path.dirname(bat_path)
    if os.name == "nt":
        subprocess.Popen(
            ["cmd.exe", "/c", "call", bat_path],
            cwd=workdir,
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )
    else:
        subprocess.Popen([bat_path], cwd=workdir)


def wait_for_port(host, port, timeout):
    print(f"等待 QCE 服务就绪：{host}:{port}")
    print("如果弹出了 QQ 登录窗口，请先在该窗口完成登录。")
    deadline = time.time() + timeout

    while time.time() < deadline:
        if is_port_open(host, port):
            return True
        time.sleep(1)

    return False


def read_token(security_json):
    try:
        with open(security_json, "r", encoding="utf-8") as f:
            token = json.load(f).get("accessToken")
    except FileNotFoundError:
        print(f"找不到 security.json：{security_json}")
        return None
    except json.JSONDecodeError as exc:
        print(f"security.json 不是有效 JSON：{exc}")
        return None
    except OSError as exc:
        print(f"读取 security.json 失败：{exc}")
        return None

    return token


def open_qce_url(host, port, token):
    encoded_token = urllib.parse.quote(token)
    url = f"http://{host}:{port}/qce-v4-tool/auth?token={encoded_token}"
    webbrowser.open(url)


def parse_args():
    parser = argparse.ArgumentParser(description="启动 QCE 并自动打开网页登录地址")
    parser.add_argument(
        "--config",
        default=str(default_config_path()),
        help="配置文件路径，默认是脚本同目录下的 qce_auto_login_config.json",
    )
    parser.add_argument("--bat-path", help="napiLoader.bat 的完整路径")
    parser.add_argument("--security-json", help="security.json 的完整路径")
    parser.add_argument("--host", help="QCE 服务监听地址")
    parser.add_argument("--port", type=int, help="QCE 服务端口")
    parser.add_argument("--timeout", type=int, dest="port_wait_timeout", help="等待端口的秒数")
    return parser.parse_args()


def main():
    config = build_config(parse_args())
    host = config["host"]
    port = config["port"]

    print("==== QCE 一键启动器 ====")

    if is_port_open(host, port):
        print("QCE 服务已在运行，直接读取登录信息。")
    else:
        launch_bat(config["bat_path"])
        if not wait_for_port(host, port, config["port_wait_timeout"]):
            raise SystemExit("等待超时，QCE 服务未启动。")

    print("正在读取本机 QCE token...")
    token = read_token(config["security_json"])
    if not token:
        raise SystemExit("未获取到 token，请确认 QQ 已登录且 security.json 路径正确。")

    print("正在打开浏览器登录 QCE...")
    open_qce_url(host, port, token)
    print("完成。")


if __name__ == "__main__":
    main()