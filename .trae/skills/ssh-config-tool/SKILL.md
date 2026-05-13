---
name: "ssh-config-tool"
description: "自动化 SSH 密钥生成、公钥上传和 SSH 配置设置。适用于用户需要配置到远程云服务器的 SSH 连接时使用。"
---

# SSH 配置工具

此 Skill 可以自动化配置 SSH 远程连接，包括：
- 生成 SSH 密钥对（Ed25519）
- 上传公钥到远程服务器
- 创建本地 SSH 配置文件

## 使用场景

在以下情况使用此 Skill：
- 用户想要连接到远程云服务器（阿里云、腾讯云等）
- 用户需要配置 SSH 密钥实现免密码登录
- 用户正在设置 VSCode/Trae/Cursor 的 Remote-SSH
- 用户请求自动配置 SSH 连接

## Bin 目录

CLI 工具位于：`bin/ssh-config-tool.exe`

## 使用方法

### 一键配置（推荐）

一条命令完成所有 SSH 配置：

```bash
ssh-config-tool auto --host <IP> --port <端口> --username <用户名> --password <密码> [--hostname <连接名>] [--key-name <密钥名>]
```

示例：
```bash
ssh-config-tool auto --host 192.168.81.129 --port 22 --username root --password chenyj --hostname my_server
```

### 分步配置模式

**步骤 1: 生成 SSH 密钥对**
```bash
ssh-config-tool generate --host <IP> --username <用户名> [--key-name id_ed25519] [--force]
```

**步骤 2: 上传公钥到服务器**
```bash
ssh-config-tool upload --host <IP> --port <端口> --username <用户名> --password <密码> [--key-name id_ed25519]
```

**步骤 3: 创建 SSH 配置文件**
```bash
ssh-config-tool config --host <IP> --port <端口> --username <用户名> [--hostname <连接名>] [--key-name id_ed25519]
```

## 参数说明

| 参数 | 说明 | 必填 |
|------|------|------|
| `--host` | 服务器 IP 地址 | 是（auto/config/upload） |
| `--port` | SSH 端口（默认：22） | 否 |
| `--username` | SSH 用户名 | 是 |
| `--password` | SSH 密码 | 是（auto/upload） |
| `--hostname` | SSH 配置中的连接名称 | 否（默认为 IP） |
| `--key-name` | SSH 密钥文件名 | 否（默认：id_ed25519） |
| `--force` | 强制重新生成密钥 | 否 |

## 输出说明

此工具会：
1. 在 `~/.ssh/<密钥名>` 生成 SSH 密钥对
2. 将公钥上传到服务器的 `~/.ssh/authorized_keys`
3. 在 `~/.ssh/config` 创建/更新 SSH 配置

## 配置后操作

配置成功后，可以通过以下方式连接服务器：
- 命令行：`ssh <连接名>` 或 `ssh <IP>`
- VSCode/Trae/Cursor：安装 "Remote - SSH" 插件，然后使用连接名连接

## 退出码

- `0`：成功
- `1`：失败
- `130`：用户取消（Ctrl+C）
