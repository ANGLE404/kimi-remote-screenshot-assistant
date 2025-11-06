# 剪贴板键盘模拟输入程序 - Conda环境支持

## 🆕 更新内容

### 1. Windows API 兼容性修复
- 修复了 `RegisterHotKeyW` 函数不存在的问题
- 改用标准的 `RegisterHotKey` API函数
- 提高了在不同Windows版本上的兼容性
- 添加了API兼容性测试脚本

### 2. Conda环境支持
- 新增自动Conda环境切换功能
- 支持指定conda环境名称（默认：pdf2zh）
- 智能环境检测和回退机制
- 支持环境不存在时自动创建

## 📁 新增文件

### 启动脚本
- `run_advanced_typer_with_conda.bat` - 固定使用pdf2zh环境
- `run_advanced_typer_conda_config.bat` - 可配置环境名称
- `test_windows_api.py` - API兼容性测试脚本

### 更新文件
- `启动剪贴板输入程序.bat` - 添加了Conda环境选项
- `advanced_clipboard_typer.py` - 修复Windows API调用

## 🚀 使用方法

### 方法1：使用统一启动器
```bash
# 运行启动选择器
启动剪贴板输入程序.bat

# 选择选项3：高级版本 + Conda环境 (pdf2zh)
```

### 方法2：直接使用Conda脚本
```bash
# 使用固定的pdf2zh环境
run_advanced_typer_with_conda.bat

# 使用可配置的环境（会提示选择）
run_advanced_typer_conda_config.bat
```

### 方法3：手动激活环境
```bash
# 激活conda环境
conda activate pdf2zh

# 运行程序
python advanced_clipboard_typer.py
```

## 🔧 环境配置

### 创建新的Conda环境
```bash
# 创建环境
conda create -n pdf2zh python=3.9

# 激活环境
conda activate pdf2zh

# 安装依赖
pip install pyautogui pyperclip
```

### 使用现有环境
如果您已经有其他conda环境，可以：
1. 使用 `run_advanced_typer_conda_config.bat`
2. 输入您的环境名称
3. 程序会自动切换并安装必要依赖

## 🛠️ 故障排除

### 问题1：RegisterHotKeyW 函数不存在
**解决方案**：已修复，现在使用标准的 `RegisterHotKey` 函数

### 问题2：Conda环境不存在
**解决方案**：
1. 使用 `conda info --envs` 查看可用环境
2. 使用 `run_advanced_typer_conda_config.bat` 创建新环境
3. 或手动创建：`conda create -n 环境名 python=3.9`

### 问题3：依赖库安装失败
**解决方案**：
```bash
# 在conda环境中安装
conda activate 环境名
pip install pyautogui pyperclip

# 或使用conda安装
conda install -c conda-forge pyautogui
pip install pyperclip
```

## 🧪 测试功能

运行API兼容性测试：
```bash
python test_windows_api.py
```

测试内容：
- Windows API函数可用性
- 管理员权限检查
- 热键注册函数兼容性

## 📋 功能特性

### 核心功能
- ✅ 全局热键响应（Win键组合）
- ✅ 智能剪贴板内容处理
- ✅ 多种输入模式支持
- ✅ 自动管理员权限获取
- ✅ 完善的安全保护机制

### 新增功能
- 🆕 Conda环境自动切换
- 🆕 环境配置向导
- 🆕 API兼容性测试
- 🆕 智能环境检测
- 🆕 自动依赖安装

### 快捷键
- `Win + Shift + V` → 延迟输入模式（2秒倒计时）
- `Win + Shift + Q` → 即时输入模式（无倒计时）
- `Win + Shift + T` → 交互式输入模式（显示预览和确认）

## 🔒 安全机制

- 内容长度限制（默认50000字符）
- 紧急停止功能（鼠标移至屏幕角落）
- 输入进度显示和状态监控
- 完善的错误处理和日志记录
- 自动权限管理

## 💡 使用建议

1. **新手用户**：使用统一启动器，选择简化版本
2. **高级用户**：使用高级版本，根据需要选择输入模式
3. **Conda用户**：使用Conda环境支持，确保环境隔离
4. **开发者**：可基于现有框架进行二次开发

## 📞 技术支持

如果遇到问题：
1. 首先运行 `test_windows_api.py` 检查系统兼容性
2. 查看控制台输出的错误信息
3. 确保具有管理员权限
4. 检查Python和依赖库版本

---

**版本**: 2.0.1  
**更新日期**: 2024年10月  
**兼容性**: Windows 10/11, Python 3.7+, Conda支持