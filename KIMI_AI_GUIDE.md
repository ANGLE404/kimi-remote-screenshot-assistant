# 🤖 Kimi AI 集成指南

欢迎使用**共享剪切板 + Kimi AI**的完整集成版本！

## 📋 功能概述

这个版本在原有共享剪切板功能的基础上，集成了**Kimi AI**的智能图片分析能力：

- ✅ **左侧面板**：保留原有功能
  - 📝 文本发送到剪贴板
  - 📸 一键截图
  - 🖼️ 最近截图预览

- ✅ **右侧面板**：全新AI助手
  - 🤖 与Kimi AI进行多轮对话
  - 📸 一键分析最新截图
  - 💡 5个预设分析模板
  - 🧠 支持自定义提示词

---

## 🚀 快速开始

### 第一步：安装依赖

```bash
pip install --upgrade -r requirements.txt
```

这会自动安装`openai >= 1.0.0`库（Kimi兼容OpenAI SDK）。

### 第二步：获取Kimi API密钥

1. 访问 [Kimi开放平台](https://platform.moonshot.cn)
2. 注册/登录账户
3. 创建API密钥（在API管理中）
4. 复制你的API密钥

### 第三步：配置API密钥

有两种方式配置API密钥：

#### 方式A：环境变量（推荐，更安全）

**Windows PowerShell：**
```powershell
$env:KIMI_API_KEY = "你的API密钥"
python app.py
```

**Windows CMD：**
```cmd
set KIMI_API_KEY=你的API密钥
python app.py
```

**Linux/Mac：**
```bash
export KIMI_API_KEY="你的API密钥"
python app.py
```

#### 方式B：网页界面配置

1. 启动应用：`python app.py`
2. 访问 http://localhost:8088/kimi
3. 点击右上角 ⚙️ 设置按钮
4. 输入API密钥，点击"保存"
5. 系统会自动验证密钥有效性

### 第四步：访问新页面

启动应用后，访问：

```
http://localhost:8088/kimi
```

即可看到左右分屏的完整界面！

---

## 💡 使用教程

### 基本使用流程

#### 1️⃣ 截图并分析

```
1. 点击左侧【📸 截图】按钮
2. 系统自动保存截图到 ./img 文件夹
3. 截图预览会出现在左侧下方
4. 在右侧选择分析模板（如【题目解析】）
5. 系统会自动发送截图给Kimi AI并返回分析结果
```

#### 2️⃣ 文本对话

```
1. 在右侧输入框输入问题
2. 按Enter或点击【➤ 发送】
3. 等待Kimi AI回复
4. 可继续对话，保持会话上下文
```

#### 3️⃣ 共享文本到剪贴板

```
1. 在左侧【📝 待发送文本】输入框输入内容
2. 点击【✂️ 发送文本】
3. 内容已复制到系统剪贴板
4. 在其他应用中粘贴（Ctrl+V）
```

---

## 🎯 预设分析模板

系统提供了5个开箱即用的预设模板：

### 1. 🎓 题目解析
```
用途：分析教学题目、考试题、作业题
提示词：请仔细分析这张图片中的题目，提供详细的解题步骤和答案。
```

### 2. 💻 代码审查
```
用途：分析代码片段、检查错误、提供优化建议
提示词：请分析这张图片中的代码，指出可能的问题、改进建议，并提供优化方案。
```

### 3. 📖 文本识别
```
用途：提取图片中的文本、进行OCR
提示词：请识别并提取这张图片中的所有文本内容，并进行格式化整理。
```

### 4. 📊 内容总结
```
用途：总结图片内容要点、提炼关键信息
提示词：请总结这张图片中的主要内容要点，用简洁的语言表述。
```

### 5. 📈 数据分析
```
用途：分析数据、图表、统计信息
提示词：请分析这张图片中的数据、图表或统计信息，并给出关键发现。
```

### 🎨 自由提问
```
选择此项可输入自定义提示词，进行个性化分析
```

---

## 🔌 API 接口说明

### 后端API列表

所有API都支持CORS跨域请求。

#### 1. AI设置接口

**GET /ai/settings** - 检查API配置状态

```bash
curl http://localhost:8088/ai/settings
```

**POST /ai/settings** - 验证并保存API密钥

```bash
curl -X POST http://localhost:8088/ai/settings \
  -H "Content-Type: application/json" \
  -d '{"api_key": "sk_your_key"}'
```

#### 2. 预设提示词接口

**GET /ai/presets** - 获取所有预设模板

```bash
curl http://localhost:8088/ai/presets
```

响应示例：
```json
{
  "status": "✅ success",
  "presets": {
    "题目解析": "请仔细分析这张图片中的题目...",
    "代码审查": "请分析这张图片中的代码...",
    ...
  }
}
```

#### 3. 文本对话接口

**POST /ai/chat** - 与Kimi AI进行对话

```bash
curl -X POST http://localhost:8088/ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "1+1等于多少?",
    "session_id": "default"
  }'
```

响应示例：
```json
{
  "status": "✅ success",
  "message": "1+1等于2",
  "session_id": "default",
  "token_usage": {
    "prompt_tokens": 10,
    "completion_tokens": 5,
    "total_tokens": 15
  }
}
```

#### 4. 图片分析接口

**POST /ai/analyze-image** - 使用Vision模型分析图片

```bash
curl -X POST http://localhost:8088/ai/analyze-image \
  -H "Content-Type: application/json" \
  -d '{
    "image_path": "./img/1696921316.jpg",
    "preset": "题目解析",
    "session_id": "default"
  }'
```

参数说明：
- `image_path`：图片路径（必须是相对于项目根目录的路径）
- `preset`：使用的预设模板名称
- `prompt`：（可选）自定义提示词，会覆盖preset
- `session_id`：对话会话ID

响应示例：
```json
{
  "status": "✅ success",
  "analysis": "根据题目分析...",
  "preset_used": "题目解析",
  "image_file": "1696921316.jpg",
  "session_id": "default",
  "token_usage": {
    "prompt_tokens": 500,
    "completion_tokens": 200,
    "total_tokens": 700
  }
}
```

#### 5. 清除对话历史接口

**POST /ai/clear-history** - 清除指定会话的对话记录

```bash
curl -X POST http://localhost:8088/ai/clear-history \
  -H "Content-Type: application/json" \
  -d '{"session_id": "default"}'
```

---

## ⚙️ 配置选项

### 修改预设提示词

编辑 `app.py` 中的 `PRESET_PROMPTS` 字典：

```python
PRESET_PROMPTS = {
    "题目解析": "自定义的提示词...",
    "代码审查": "自定义的提示词...",
    # 添加更多模板
}
```

### 更改AI模型

修改API调用中的模型参数：

```python
# 文本模型（app.py 第500行）
response = kimi_client.chat.completions.create(
    model="kimi-k2-0905-preview",  # 改为其他模型
    ...
)

# Vision模型（app.py 第614行）
response = kimi_client.chat.completions.create(
    model="moonshot-v1-8k-vision-preview",  # 改为其他Vision模型
    ...
)
```

可用模型列表：
- 文本模型：`kimi-k2-0905-preview`、`kimi-k2-turbo-preview`、`moonshot-v1-auto` 等
- 视觉模型：`moonshot-v1-8k-vision-preview`、`moonshot-v1-32k-vision-preview` 等

---

## 🐛 常见问题

### Q1: 提示"Kimi API未配置"

**A:** 按照【快速开始】第二、三步进行配置：
1. 确保已申请到API密钥
2. 通过环境变量或网页界面配置密钥
3. 重启应用

### Q2: "API密钥验证失败"

**A:** 检查以下几点：
1. 密钥是否正确复制（没有多余空格）
2. 密钥是否过期或被禁用（在Kimi平台查看）
3. 网络连接是否正常
4. Kimi服务是否正常运行

### Q3: 图片分析返回错误

**A:** 
1. 确保图片格式支持（JPG、PNG、GIF、WebP）
2. 确保图片路径正确
3. 检查图片是否过大（建议< 5MB）
4. 查看后端日志获取详细错误信息

### Q4: Token额度用完怎么办？

**A:** 
1. 检查Kimi账户余额和Token额度
2. 如需更多额度，访问Kimi平台充值或升级套餐
3. 在[错误说明](#错误说明)中查看相关错误代码

### Q5: 可以自定义提示词吗？

**A:** 可以！有三种方式：
1. 编辑代码中的 `PRESET_PROMPTS` 字典
2. 通过网页界面选择"自由提问"并输入自定义提示词
3. 调用API时通过 `prompt` 参数传递

---

## 📊 错误代码说明

| HTTP Status | 错误类型 | 含义 |
|---|---|---|
| 400 | content_filter | 内容被审查拒绝 |
| 400 | invalid_request_error | 请求格式错误 |
| 401 | invalid_authentication_error | API密钥无效 |
| 429 | exceeded_current_quota_error | Token额度不足 |
| 429 | rate_limit_reached_error | 请求频率过高 |
| 500 | server_error | Kimi服务器错误 |

---

## 🔐 安全建议

1. **不要在代码中硬编码API密钥**
   - 始终使用环境变量
   - 避免将密钥提交到Git

2. **定期更新密钥**
   - 如果密钥被泄露，立即更新
   - 建议每月更新一次

3. **监控Token使用**
   - 定期检查API使用情况
   - 设置预算提醒

4. **限制API访问**
   - 如果部署为网络应用，添加身份验证
   - 限制请求频率和大小

---

## 📞 获取帮助

- **Kimi文档**：https://platform.moonshot.cn/docs
- **OpenAI SDK文档**：https://github.com/openai/openai-python
- **项目GitHub**：[项目地址]

---

## 📝 更新日志

### v0.2.1-Kimi (最新)

- ✅ 集成Kimi Vision API
- ✅ 完整的左右分屏UI
- ✅ 5个预设分析模板
- ✅ 多轮对话支持
- ✅ 环境变量和网页配置支持
- ✅ Token使用统计

---

## 🎉 开始使用

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置API密钥（选择一种方式）
# 方式A - 环境变量
set KIMI_API_KEY=sk_your_key
# 方式B - 网页配置

# 3. 启动应用
python app.py

# 4. 访问页面
# 在浏览器打开 http://localhost:8088/kimi
```

**祝你使用愉快！🚀**

---

*最后更新于 2024年*