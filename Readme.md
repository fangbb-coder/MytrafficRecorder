# Network Connection Recorder

## 简介
Network Connection Recorder是一个Windows平台的应用程序，用于持续监控网络连接并将数据自动保存到CSV文件中。它提供了一个直观的图形界面，让用户可以轻松设置监控参数并查看记录进度。

## 功能特点

- 基于项目核心模块获取详细的网络连接信息
- 用户可以指定存储目录和文件名
- 自动持续将所有程序连接情况存储到CSV文件中
- 支持多种预设监控时长：5分钟、10分钟、1小时、10小时、1天，以及自定义时长
- 使用Win11风格的现代化界面设计
- 实时显示记录进度、剩余时间和详细日志
- 支持随时停止记录

## 系统要求

- Windows 10/11 操作系统
- Python 3.7+
- 管理员权限（用于获取完整的网络连接信息）

## 安装与运行

### 1. 安装依赖
在运行程序之前，请确保已安装所有必要的依赖项：
```bash
pip install -r requirements.txt
```

这将安装项目所需的所有依赖包，包括psutil、pywinstyles、customtkinter等。

### 2. 运行程序

#### 方法一：使用启动脚本（推荐）
双击 `run_recorder.bat` 文件即可启动程序。

#### 方法二：命令行运行
在项目目录下执行以下命令：
```bash
python network_connection_recorder.py
```

### 3. 使用说明

1. 在弹出的界面中：
   - 点击"浏览"按钮选择保存目录
   - 输入文件名（无需添加.csv扩展名）
   - 选择监控时长（预设选项或自定义）
   - 设置记录间隔（默认1秒）

2. 点击"开始记录"按钮开始监控

3. 程序将自动记录网络连接信息到指定的CSV文件中，直到达到设定的时长或手动停止

4. 可以随时点击"停止记录"按钮提前结束记录

## 输出格式

生成的CSV文件包含以下字段：

| 字段名 | 描述 |
|--------|------|
| timestamp | 记录时间戳 |
| protocol | 协议类型（TCP/UDP） |
| local_address | 本地地址和端口 |
| remote_address | 远程地址和端口 |
| status | 连接状态 |
| pid | 进程ID |
| process_name | 进程名称 |
| bytes_sent | 发送字节数 |
| bytes_received | 接收字节数 |
| location | 地理位置信息 |

## 项目结构

```
MytrafficRecorder/
├── network_connection_recorder.py  # 主程序文件
├── run_recorder.bat               # 启动脚本
├── requirements.txt               # 项目依赖
├── config.json                    # 配置文件
├── Readme.md                      # 本文档
├── .gitignore                     # Git忽略规则
├── network_connection_recorder.spec # PyInstaller配置文件
├── GeoLite2-City.mmdb             # IP地理位置数据库（可选）
└── core/                          # 核心模块目录
    ├── windows_traffic_monitor.py # Windows流量监控主类
    ├── ip_geolocation.py          # IP地理位置查询
    ├── geolite2.py                # GeoLite2数据库接口
    ├── process.py                 # 进程管理
    ├── protocol.py                # 协议分析
    ├── session.py                 # 会话管理
    └── ip_geolocation.db          # IP地理位置缓存数据库（自动生成）
```

## GeoLite2数据库（可选）

本应用支持使用MaxMind的GeoLite2数据库进行IP地理位置查询。由于许可限制，您需要自行下载此数据库文件：

1. 访问 MaxMind官网注册账户：https://www.maxmind.com/
2. 下载GeoLite2 City数据库
3. 将数据库文件放置在项目根目录下，确保文件名为`GeoLite2-City.mmdb`

注意：IP地理位置查询为可选功能，即使没有数据库文件，应用的核心监控功能仍可正常使用。

## 故障排除

### 问题：无法启动监控
1. 确保以管理员身份运行
2. 检查Python环境是否正确安装
3. 确保所有依赖项已正确安装

### 问题：无法获取网络连接信息
1. 确保以管理员身份运行程序
2. 检查Windows防火墙设置
3. 确保系统中有网络活动

## 注意事项

- 程序需要管理员权限才能获取完整的网络连接信息
- 如果没有安装pywinstyles，界面将使用标准tkinter样式
- 如果没有GeoLite2数据库文件，地理位置信息将显示为"未知"
- IP地理位置查询结果会自动缓存到`core/ip_geolocation.db`文件中

## 程序打包

如果您需要将程序打包成独立的可执行文件（.exe），以便在没有Python环境的Windows系统上运行，可以使用PyInstaller工具和项目中的`network_connection_recorder.spec`配置文件：

1. 安装PyInstaller（如果尚未安装）：
```bash
pip install pyinstaller
```

2. 使用配置文件打包程序：
```bash
pyinstaller network_connection_recorder.spec
```

3. 打包完成后，可以在`dist`目录中找到生成的可执行文件"Network Connection Recorder.exe"，以及所需的依赖项。

注意：打包过程中可能会包含一些不必要的文件，您可以根据需要清理`dist`目录。

## 许可证

本项目仅供学习和研究用途。