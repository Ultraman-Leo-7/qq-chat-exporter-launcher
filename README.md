# qq-chat-exporter 一键启动脚本

这是给 [qq-chat-exporter](https://github.com/shuakami/qq-chat-exporter/) 准备的 Windows 辅助脚本，用来一键启动本机 QCE/NapCat 服务，并自动打开带登录 token 的网页地址。

本仓库只包含启动辅助脚本，不包含 qq-chat-exporter 本体，也不会保存你的 QQ 账号、密码或 token。

## 它会做什么

1. 检查本机 QCE 服务端口是否已经启动。
2. 如果服务未启动，运行你配置的 `napiLoader.bat`。
3. 等待 QCE 服务端口就绪。
4. 从本机 `%USERPROFILE%\.qq-chat-exporter\security.json` 读取 `accessToken`。
5. 打开浏览器访问 `http://127.0.0.1:40653/qce-v4-tool/auth?token=...`。

## 使用前准备

- Windows 系统。
- 已安装 Python 3，并且 `py` 或 `python` 命令可用。
- 已下载并能手动运行 qq-chat-exporter / NapCat-Framework-QCE。
- 知道你本机 `napiLoader.bat` 的完整路径。

## 第一次使用

1. 把本仓库里的 `qq-chat-exporter` 文件夹放到你想保存脚本的位置。
2. 复制示例配置：

```powershell
Copy-Item .\qq-chat-exporter\qce_auto_login_config.example.json .\qq-chat-exporter\qce_auto_login_config.json
```

3. 编辑 `qq-chat-exporter\qce_auto_login_config.json`，把 `bat_path` 改成你自己的 `napiLoader.bat` 路径，例如：

```json
{
  "bat_path": "D:\\tools\\NapCat-Framework-QCE-v5.5.77\\napiLoader.bat",
  "security_json": "%USERPROFILE%\\.qq-chat-exporter\\security.json",
  "host": "127.0.0.1",
  "port": 40653,
  "port_wait_timeout": 600
}
```

4. 双击 `qq-chat-exporter\启动QCE.bat`。
5. 如果弹出 QQ 登录窗口，先完成 QQ 登录；脚本会在服务就绪后自动打开浏览器。

## 配置项说明

| 配置项 | 必填 | 说明 |
| --- | --- | --- |
| `bat_path` | 是 | 你本机 `napiLoader.bat` 的完整路径。不要使用示例路径。 |
| `security_json` | 否 | QCE 保存 token 的文件路径。默认是 `%USERPROFILE%\.qq-chat-exporter\security.json`。 |
| `host` | 否 | QCE Web 服务地址，默认 `127.0.0.1`。 |
| `port` | 否 | QCE Web 服务端口，默认 `40653`。 |
| `port_wait_timeout` | 否 | 等待服务启动的最长秒数，默认 `600`。 |

## 不想写配置文件时

也可以通过环境变量指定自己的信息：

```powershell
$env:QCE_BAT_PATH = "D:\tools\NapCat-Framework-QCE-v5.5.77\napiLoader.bat"
$env:QCE_SECURITY_JSON = "$env:USERPROFILE\.qq-chat-exporter\security.json"
$env:QCE_HOST = "127.0.0.1"
$env:QCE_PORT = "40653"
$env:QCE_PORT_WAIT_TIMEOUT = "600"
.\qq-chat-exporter\启动QCE.bat
```

也可以直接用命令行参数运行：

```powershell
py -3 .\qq-chat-exporter\qce_auto_login.py --bat-path "D:\tools\NapCat-Framework-QCE-v5.5.77\napiLoader.bat"
```

命令行参数优先级最高，其次是环境变量，再其次是 `qce_auto_login_config.json`。

## 隐私说明

- 仓库里只提交 `qce_auto_login_config.example.json`，不会提交你的真实 `qce_auto_login_config.json`。
- `.gitignore` 已经排除了 `qq-chat-exporter/qce_auto_login_config.json`。
- 不要把 `%USERPROFILE%\.qq-chat-exporter\security.json` 上传到 GitHub。
- 脚本只在本机运行时读取 `security.json` 里的 `accessToken`，不会把 token 写入仓库。

## 常见问题

### 提示找不到 `napiLoader.bat`

检查 `qce_auto_login_config.json` 里的 `bat_path` 是否是完整路径，并确认反斜杠已经按 JSON 格式写成 `\\`。

### 提示未获取到 token

先确认已经完成 QQ 登录，并检查 `security_json` 路径是否正确。默认路径通常不需要改。

### 浏览器没有自动打开

可以再次运行 `启动QCE.bat`。如果 QCE 服务已经启动，脚本会直接读取 token 并尝试打开浏览器。