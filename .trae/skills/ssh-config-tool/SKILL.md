---
name: "ssh-config-tool"
description: "自动化 SSH 密钥生成、公钥上传和 SSH 配置设置。专用于 AI Coding 工具（如 Trae、Cursor、CloudCode 等）连接到远程云服务器的 SSH Remote 功能。"
---

# SSH 配置工具

此 Skill 可以自动化配置 SSH 远程连接，专为 **AI Coding** 工具的 **SSH Remote** 功能设计，包括：
- 生成 SSH 密钥对（Ed25519）
- 上传公钥到远程服务器
- 创建本地 SSH 配置文件

## 支持的 AI Coding 工具

此工具支持以下 AI Coding 工具的 SSH Remote 连接：
- **Trae** - 字节跳动 AI IDE
- **Cursor** - AI-first 代码编辑器
- **CloudCode** - 云端 AI 编程助手
- 以及其他支持 SSH Remote 的 IDE（如 VSCode Remote-SSH）

## 使用场景

在以下情况使用此 Skill：
- 用户想要使用 Trae/Cursor/CloudCode 等工具通过 SSH Remote 连接到远程服务器
- 用户需要配置 SSH 密钥实现 AI Coding 工具的远程开发
- 用户正在设置阿里云、腾讯云等远程云服务器的开发环境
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

配置成功后，可以在 AI Coding 工具中连接服务器：

**Trae / Cursor / CloudCode**：
1. 安装对应工具的 Remote-SSH 插件（如果没有）
2. 使用连接名或 IP 地址连接到远程服务器
3. 开始远程开发

**命令行**：
```bash
ssh <连接名>
```

## 退出码

- `0`：成功
- `1`：失败
- `130`：用户取消（Ctrl+C）
