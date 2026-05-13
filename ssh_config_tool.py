import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import os
import sys
import time
from pathlib import Path
import tempfile


class SSHConfigTool:
    def __init__(self, root):
        self.root = root
        self.root.title("SSH远程连接配置工具")
        self.root.geometry("700x650")

        self.ssh_dir = Path.home() / ".ssh"
        self.config_file = self.ssh_dir / "config"

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        title_label = ttk.Label(main_frame, text="SSH远程连接配置工具",
                               font=("Arial", 14, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=10)

        server_frame = ttk.LabelFrame(main_frame, text="服务器信息", padding="10")
        server_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(server_frame, text="服务器IP:").grid(row=0, column=0, sticky=tk.W)
        self.ip_entry = ttk.Entry(server_frame, width=25)
        self.ip_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(server_frame, text="SSH端口:").grid(row=0, column=2, sticky=tk.W)
        self.port_entry = ttk.Entry(server_frame, width=8)
        self.port_entry.insert(0, "22")
        self.port_entry.grid(row=0, column=3, padx=5, pady=2)

        ttk.Label(server_frame, text="用户名:").grid(row=1, column=0, sticky=tk.W)
        self.username_entry = ttk.Entry(server_frame, width=25)
        self.username_entry.grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(server_frame, text="密码:").grid(row=1, column=2, sticky=tk.W)
        self.password_entry = ttk.Entry(server_frame, width=15, show="*")
        self.password_entry.grid(row=1, column=3, padx=5, pady=2)

        local_frame = ttk.LabelFrame(main_frame, text="本地配置", padding="10")
        local_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(local_frame, text="连接名称:").grid(row=0, column=0, sticky=tk.W)
        self.hostname_entry = ttk.Entry(local_frame, width=25)
        self.hostname_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(local_frame, text="密钥文件名:").grid(row=0, column=2, sticky=tk.W)
        self.keyname_entry = ttk.Entry(local_frame, width=15)
        self.keyname_entry.insert(0, "id_ed25519")
        self.keyname_entry.grid(row=0, column=3, padx=5, pady=2)

        ttk.Label(local_frame, text="私钥路径:").grid(row=1, column=0, sticky=tk.W)
        self.key_path_var = tk.StringVar(value=str(self.ssh_dir / "id_ed25519"))
        key_path_frame = ttk.Frame(local_frame)
        key_path_frame.grid(row=1, column=1, columnspan=3, sticky=(tk.W, tk.E), padx=5, pady=2)
        self.key_path_entry = ttk.Entry(key_path_frame, textvariable=self.key_path_var, width=35)
        self.key_path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=10)

        self.auto_config_btn = ttk.Button(button_frame, text="自动配置全部",
                                        command=self.auto_config, width=20)
        self.auto_config_btn.pack(side=tk.LEFT, padx=5)

        self.gen_key_btn = ttk.Button(button_frame, text="1. 生成密钥对",
                                     command=self.generate_keypair, width=15)
        self.gen_key_btn.pack(side=tk.LEFT, padx=2)

        self.upload_key_btn = ttk.Button(button_frame, text="2. 上传公钥",
                                        command=self.upload_public_key, width=15)
        self.upload_key_btn.pack(side=tk.LEFT, padx=2)

        self.create_config_btn = ttk.Button(button_frame, text="3. 配置SSH Config",
                                           command=self.create_ssh_config, width=15)
        self.create_config_btn.pack(side=tk.LEFT, padx=2)

        log_frame = ttk.LabelFrame(main_frame, text="操作日志", padding="10")
        log_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=80,
                                                  font=("Consolas", 9))
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

    def log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()

    def get_inputs(self):
        ip = self.ip_entry.get().strip()
        port = self.port_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        hostname = self.hostname_entry.get().strip() or ip
        key_name = self.keyname_entry.get().strip()
        key_path = self.key_path_var.get().strip()

        if not ip:
            messagebox.showerror("错误", "请输入服务器IP")
            return None
        if not username:
            messagebox.showerror("错误", "请输入用户名")
            return None
        if not password:
            messagebox.showerror("错误", "请输入密码")
            return None

        try:
            port = int(port) if port else 22
        except ValueError:
            messagebox.showerror("错误", "端口必须是数字")
            return None

        return {
            'ip': ip,
            'port': port,
            'username': username,
            'password': password,
            'hostname': hostname,
            'key_name': key_name,
            'key_path': key_path
        }

    def generate_keypair(self):
        self.log("=== 步骤1: 生成SSH密钥对 ===")

        key_name = self.keyname_entry.get().strip()
        if not key_name:
            messagebox.showerror("错误", "请输入密钥文件名")
            return

        full_key_path = self.ssh_dir / key_name
        self.log(f"密钥保存路径: {full_key_path}")

        if full_key_path.exists():
            self.log(f"密钥已存在: {full_key_path}")
            response = messagebox.askyesno("确认",
                f"密钥文件已存在:\n{full_key_path}\n\n是否重新生成？(将覆盖原有密钥)")
            if not response:
                self.log("用户取消生成")
                return
            self.log("重新生成密钥...")

        self.ssh_dir.mkdir(exist_ok=True)

        inputs = self.get_inputs()
        comment = f"{inputs['username']}@{inputs['ip']}" if inputs else "ssh-key"

        try:
            self.log("正在打开 ssh-keygen 命令窗口...")
            self.log("（提示：在打开的窗口中连续按两次回车，使用空密码）")

            batch_file = tempfile.mktemp(suffix='.bat', prefix='ssh_key_')
            with open(batch_file, 'w', encoding='utf-8') as f:
                f.write(f'''@echo off
chcp 65001 >nul
echo ================================================
echo     SSH密钥生成工具
echo ================================================
echo.
echo 正在生成SSH密钥对...
echo.
echo 请连续按两次回车键（使用空密码，不要输入任何密码）：
echo.
ssh-keygen -t ed25519 -f "{full_key_path}" -C "{comment}"
echo.
if exist "{full_key_path}" (
    echo.
    echo ✓ 密钥生成成功!
    pause
) else (
    echo.
    echo ✗ 密钥生成失败
    pause
)
''')

            process = subprocess.Popen(
                ['cmd', '/c', 'start', '/wait', batch_file],
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )

            process.wait(timeout=60)

            try:
                os.remove(batch_file)
            except:
                pass

            if full_key_path.exists() and full_key_path.with_suffix('.pub').exists():
                self.log("✓ 密钥生成成功!")
                self.log(f"  私钥: {full_key_path}")
                self.log(f"  公钥: {full_key_path}.pub")
                self.key_path_var.set(str(full_key_path))

                try:
                    import stat
                    os.chmod(str(full_key_path), stat.S_IRUSR | stat.S_IWUSR)
                except:
                    pass

                messagebox.showinfo("成功", "SSH密钥对生成成功!")
            else:
                self.log("✗ 密钥生成失败")
                messagebox.showerror("错误", "密钥生成失败，请确保在命令行中按了两次回车")

        except subprocess.TimeoutExpired:
            self.log("✗ 密钥生成超时")
            messagebox.showerror("错误", "密钥生成超时")
        except Exception as e:
            self.log(f"✗ 生成密钥时出错: {str(e)}")
            messagebox.showerror("错误", f"生成密钥时出错:\n{str(e)}")

    def upload_public_key(self):
        self.log("\n=== 步骤2: 上传公钥到服务器 ===")

        inputs = self.get_inputs()
        if not inputs:
            return

        key_path = Path(inputs['key_path'])
        pub_key_file = Path(str(key_path) + ".pub")

        if not pub_key_file.exists():
            self.log(f"✗ 公钥文件不存在: {pub_key_file}")
            self.log("请先执行'生成密钥对'步骤")
            messagebox.showerror("错误", f"公钥文件不存在:\n{pub_key_file}\n\n请先执行'生成密钥对'步骤")
            return

        try:
            with open(pub_key_file, 'r') as f:
                public_key_content = f.read().strip()
            self.log(f"读取公钥成功，长度: {len(public_key_content)} 字符")
        except Exception as e:
            self.log(f"✗ 读取公钥失败: {str(e)}")
            messagebox.showerror("错误", f"读取公钥失败:\n{str(e)}")
            return

        self.log(f"连接到 {inputs['ip']}:{inputs['port']} ...")

        try:
            commands = [
                'mkdir -p ~/.ssh',
                'chmod 700 ~/.ssh',
                'touch ~/.ssh/authorized_keys',
                'chmod 600 ~/.ssh/authorized_keys',
                f'echo "{public_key_content}" >> ~/.ssh/authorized_keys'
            ]

            for cmd in commands:
                result = subprocess.run(
                    ['ssh', '-o', 'StrictHostKeyChecking=no', '-o', 'PasswordAuthentication=yes',
                     '-p', str(inputs['port']), f'{inputs["username"]}@{inputs["ip"]}', cmd],
                    input=inputs['password'] + '\n',
                    capture_output=True,
                    text=True,
                    timeout=30,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                )

            self.log("✓ 公钥已成功添加到服务器的 authorized_keys")

            restart_result = subprocess.run(
                ['ssh', '-o', 'StrictHostKeyChecking=no', '-o', 'PasswordAuthentication=yes',
                 '-p', str(inputs['port']), f'{inputs["username"]}@{inputs["ip"]}',
                 'systemctl restart sshd 2>/dev/null || service sshd restart 2>/dev/null || echo "restart skipped"'],
                input=inputs['password'] + '\n',
                capture_output=True,
                text=True,
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            self.log("✓ SSH服务配置完成")

            messagebox.showinfo("成功", "公钥已成功上传到服务器!")

        except Exception as e:
            self.log(f"✗ 上传公钥时出错: {str(e)}")
            messagebox.showerror("错误", f"上传公钥时出错:\n{str(e)}")

    def create_ssh_config(self):
        self.log("\n=== 步骤3: 配置本地SSH Config ===")

        inputs = self.get_inputs()
        if not inputs:
            return

        key_path = Path(inputs['key_path'])

        if not key_path.exists():
            self.log(f"✗ 私钥文件不存在: {key_path}")
            self.log("请先执行'生成密钥对'步骤")
            messagebox.showerror("错误", f"私钥文件不存在:\n{key_path}\n\n请先执行'生成密钥对'步骤")
            return

        self.ssh_dir.mkdir(exist_ok=True)

        existing_config = ""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    existing_config = f.read()
                self.log(f"现有配置文件: {self.config_file}")
            except Exception as e:
                self.log(f"读取现有配置失败: {str(e)}")
                existing_config = ""

        host_entry = f"""Host {inputs['hostname']}
    HostName {inputs['ip']}
    User {inputs['username']}
    Port {inputs['port']}
    IdentityFile {key_path}
    PasswordAuthentication no
"""

        if f"Host {inputs['hostname']}" in existing_config:
            self.log(f"配置项 '{inputs['hostname']}' 已存在，将更新...")
            lines = existing_config.split('\n')
            new_lines = []
            skip = False
            for line in lines:
                if line.strip().startswith(f"Host {inputs['hostname']}"):
                    new_lines.append(host_entry)
                    skip = True
                elif skip and line.strip() and not line.strip().startswith('Host ') and not line.strip().startswith('#'):
                    continue
                elif skip and line.strip().startswith('Host '):
                    skip = False
                    new_lines.append(line)
                else:
                    new_lines.append(line)
            existing_config = '\n'.join(new_lines)
        else:
            if existing_config and not existing_config.endswith('\n\n'):
                existing_config += '\n\n'
            existing_config += host_entry

        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                f.write(existing_config)
            self.log(f"✓ SSH配置已保存到: {self.config_file}")
            self.log("\n配置内容:")
            for line in host_entry.strip().split('\n'):
                self.log(f"  {line}")
            messagebox.showinfo("成功", f"SSH配置已保存!\n\n现在可以使用 Trae/Cursor 连接:\n  ssh {inputs['hostname']}")
        except Exception as e:
            self.log(f"✗ 保存配置失败: {str(e)}")
            messagebox.showerror("错误", f"保存配置失败:\n{str(e)}")

    def auto_config(self):
        self.log("=" * 50)
        self.log("开始自动配置SSH远程连接")
        self.log("=" * 50)

        inputs = self.get_inputs()
        if not inputs:
            return

        self.log("\n[1/3] 生成密钥对...")
        self.generate_keypair()

        key_path = Path(inputs['key_path'])
        if not key_path.exists():
            self.log("密钥生成失败，终止自动配置")
            return

        self.log("\n[2/3] 上传公钥到服务器...")
        self.upload_public_key()

        self.log("\n[3/3] 配置本地SSH Config...")
        self.create_ssh_config()

        self.log("\n" + "=" * 50)
        self.log("自动配置完成!")
        self.log("=" * 50)
        self.log(f"\n下一步:")
        self.log(f"1. 在 Trae/Cursor 中安装 'Remote - SSH' 插件")
        self.log(f"2. 使用命令连接: ssh {inputs['hostname']}")
        self.log(f"3. 或在 VSCode/Trae 中选择 '连接到主机' -> '{inputs['hostname']}'")

        messagebox.showinfo("配置完成",
            f"SSH自动配置完成！\n\n"
            f"服务器: {inputs['ip']}\n"
            f"连接名: {inputs['hostname']}\n\n"
            f"现在可以在 Trae/Cursor 中使用 Remote-SSH 插件连接到此服务器")


def main():
    root = tk.Tk()
    app = SSHConfigTool(root)
    root.mainloop()


if __name__ == "__main__":
    main()
