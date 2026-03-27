# 指纹登录系统

[English](./README.md) | [中文](./README.zh-CN.md)

这是一个基于 Python 的认证系统，结合密码校验与指纹二次认证，底层使用 ZKTeco ZKFinger SDK。

本仓库包含：

- 一个用于注册、登录和管理操作的 CLI 应用
- 一个基于 PyQt5 的桌面 GUI，支持登录、注册、指纹录入、日志查看和个人资料管理
- 基于 SQLite 的用户与审计日志存储

## 功能特性

- 密码 + 指纹双因素认证
- 支持带密码校验的用户注册
- 多次登录失败后的账户锁定机制
- 指纹录入与验证
- 用户管理相关的管理员操作
- 认证活动审计日志
- 同时提供 CLI 和桌面 GUI

## 技术栈

- Python 3.12
- SQLite
- PyQt5
- bcrypt
- ZKTeco ZKFinger SDK

## 环境要求

- Linux 系统
- Python 3.12，或兼容的 Python 3.x 环境
- 支持的 ZKFinger 兼容指纹设备
- 本地已安装厂商提供的 ZKFinger SDK 动态库
- 拥有访问指纹设备所需的权限

## 关于 SDK 的重要说明

ZKFinger SDK 属于第三方厂商依赖，不包含在这个公开仓库中。

在运行本项目之前，你需要自行从硬件厂商处获取 SDK，并将对应的 Linux 动态库放到本机可访问的位置。应用默认要求这些动态库能够通过 `LD_LIBRARY_PATH` 找到，或者通过你自己的本地配置方式加载。

仓库中提供的启动脚本假设 SDK 位于某个本地路径下，因此在其他机器上使用前通常需要先修改。

## 安装步骤

1. 克隆仓库：

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

2. 创建虚拟环境：

```bash
python3 -m venv venv
source venv/bin/activate
```

3. 安装 Python 依赖：

```bash
pip install -r requirements.txt
```

4. 配置 ZKFinger SDK 动态库路径。

示例：

```bash
export LD_LIBRARY_PATH=/path/to/ZKFingerSDK/libs:$LD_LIBRARY_PATH
```

5. 连接指纹设备，并确保系统中已经配置好所需的 udev 规则或设备访问权限。

## 运行方式

### CLI

直接运行 CLI：

```bash
python run.py
```

或者：

```bash
python -m fingerprint_login.main
```

### GUI

直接运行 GUI：

```bash
python -m fingerprint_login.gui.run_gui
```

### 启动脚本

仓库中还包含：

- `launch.sh`
- `launch_gui.sh`

这些脚本主要是为了本地开发环境准备的便捷封装。在其他机器上使用前，请先检查并修改其中的 SDK 路径。

## 首次使用

1. 启动 CLI 或 GUI
2. 注册一个用户账号
3. 按提示录入指纹
4. 使用用户名、密码和指纹完成登录

## 项目结构

```text
fingerprint_login/
├── __init__.py
├── auth.py
├── config.py
├── database.py
├── exceptions.py
├── fingerprint.py
├── main.py
├── models.py
└── gui/
    ├── admin_panel.py
    ├── fingerprint_dialog.py
    ├── login_dialog.py
    ├── logs_widget.py
    ├── main_window.py
    ├── profile_widget.py
    ├── register_dialog.py
    ├── run_gui.py
    ├── styles.py
    └── worker_thread.py

tests/
├── test_auth.py
├── test_database.py
├── test_exceptions.py
├── test_fingerprint.py
├── test_integration.py
└── test_models.py
```

## 测试

运行完整测试集：

```bash
python -m pytest tests/ -v
```

运行最近 UI 修复新增的 GUI 回归测试：

```bash
python -m unittest fingerprint_login.tests.test_register_dialog
```

## 配置

主要配置位于 `fingerprint_login/config.py`。

常见可调项包括：

- 最大登录失败次数
- 锁定时长
- 最小密码长度
- 数据库路径
- bcrypt 计算强度
- 指纹采集超时时间

环境变量：

- `AUTH_DB_PATH`：覆盖 SQLite 数据库路径
- `ZKFP_SDK_PATH`：如果运行时代码支持，可覆盖 SDK 库路径

## 安全说明

- 密码使用 bcrypt 进行哈希
- 指纹数据以模板形式存储，而不是原始图像
- 使用通用认证错误信息以减少信息泄露
- 账户锁定机制可降低暴力破解风险
- 所有认证活动都会记录日志，便于审计

## 限制

- 依赖硬件，需要兼容的指纹扫描设备
- 主要面向 Linux 环境
- 第三方 SDK 需要手动安装
- 设备权限和 SDK 路径会因机器不同而不同

## License

本项目主要用于学习、开发和实验用途。若你需要重新分发或打包厂商 SDK，请单独确认 ZKFinger SDK 的许可证条款。
