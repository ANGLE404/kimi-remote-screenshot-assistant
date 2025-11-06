from flask import Flask, request, send_file, render_template
import webbrowser
import pyperclip
import socket
import htmlText
from datetime import datetime
from PIL import ImageGrab
from os import makedirs, path, listdir
import json
import sys
import os
from flask_cors import CORS, cross_origin
from urllib.parse import unquote
from werkzeug.exceptions import NotFound
import base64
from openai import OpenAI

# 获取资源文件的基础路径（支持打包和开发环境）
def get_resource_path(relative_path):
    """
    获取资源文件的绝对路径
    支持开发环境和Nuitka打包后的环境
    
    搜索顺序：
    1. exe所在目录（Nuitka --onedir模式）
    2. 当前工作目录
    3. 脚本所在目录（开发环境）
    """
    possible_bases = []
    
    # 尝试从sys.executable获取exe所在目录（Nuitka打包）
    if hasattr(sys, 'executable'):
        possible_bases.append(os.path.dirname(sys.executable))
    
    # 尝试从当前工作目录
    possible_bases.append(os.getcwd())
    
    # 开发环境中的脚本所在目录
    if hasattr(__file__, '__str__'):
        possible_bases.append(os.path.dirname(os.path.abspath(__file__)))
    
    # 遍历所有可能的基础路径，返回第一个存在的文件
    for base_path in possible_bases:
        full_path = os.path.join(base_path, relative_path)
        if os.path.exists(full_path):
            print(f"✅ 找到资源文件: {full_path}")
            return full_path
    
    # 如果都不存在，返回第一个可能的路径（会在打开时报错，便于调试）
    fallback_path = os.path.join(possible_bases[0], relative_path) if possible_bases else relative_path
    print(f"⚠️  警告: 无法找到资源文件 '{relative_path}'，使用备用路径: {fallback_path}")
    return fallback_path

# 获取当前工作目录
base_dir = os.path.dirname(os.path.abspath(__file__))
templates_dir = get_resource_path('templates')
static_dir = get_resource_path('templates/static')

app = Flask(__name__,
            static_folder=static_dir,  # 设置静态文件夹目录
            template_folder=templates_dir,
            static_url_path="/static")

# 配置Flask以支持远程访问
# 禁用严格的Host头校验，允许从任何地址访问
app.config['PREFERRED_URL_SCHEME'] = 'http'
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = None
app.config['TRAP_HTTP_EXCEPTIONS'] = True  # 捕获HTTP异常以便调试

# 跨域
cors = CORS(app)

# ========== Kimi AI API密钥管理 ==========
KIMI_CONFIG_FILE = path.join('img', '.kimi_api_key')

def load_kimi_api_key_from_file():
    """从本地文件读取保存的API密钥"""
    try:
        if path.exists(KIMI_CONFIG_FILE):
            with open(KIMI_CONFIG_FILE, 'r', encoding='utf-8') as f:
                return f.read().strip()
    except Exception as e:
        print(f"⚠️  读取API密钥文件失败: {str(e)}")
    return None

def save_kimi_api_key_to_file(api_key):
    """将API密钥保存到本地文件"""
    try:
        # 确保img目录存在
        img_dir = path.abspath('img')
        if not path.exists(img_dir):
            makedirs(img_dir)
        
        config_file = path.join(img_dir, '.kimi_api_key')
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(api_key)
        print(f"✅ API密钥已保存到: {config_file}")
        return True
    except Exception as e:
        print(f"❌ 保存API密钥失败: {str(e)}")
        return False

# ========== Kimi AI 集成配置 ==========
# 从以下位置按优先级读取API密钥：
# 1. 本地文件 (img/.kimi_api_key) - 用户通过UI保存的
# 2. 环境变量 (KIMI_API_KEY 或 MOONSHOT_API_KEY)

kimi_api_key = None
api_key_source = "未配置"

# 优先级1：尝试从本地文件读取
local_key = load_kimi_api_key_from_file()
if local_key:
    kimi_api_key = local_key
    api_key_source = "本地文件 (img/.kimi_api_key)"
    print(f"✅ 从本地文件加载API密钥: {KIMI_CONFIG_FILE}")

# 优先级2：尝试从环境变量读取
if not kimi_api_key:
    kimi_api_key = os.environ.get('KIMI_API_KEY') or os.environ.get('MOONSHOT_API_KEY')
    if kimi_api_key:
        api_key_source = "环境变量"
        print(f"✅ 从环境变量加载API密钥")

if not kimi_api_key:
    print("⚠️  警告: 未检测到Kimi API密钥")
    print("   请通过以下方式设置:")
    print("   1. 在应用中点击 ⚙️ 按钮，访问 AI设置页面输入API密钥（推荐，会自动保存到本地）")
    print("   2. 或设置系统环境变量 KIMI_API_KEY 或 MOONSHOT_API_KEY")
    kimi_client = None
else:
    try:
        kimi_client = OpenAI(
            api_key=kimi_api_key,
            base_url="https://api.moonshot.cn/v1"
        )
        print(f"✅ Kimi API客户端初始化成功 (密钥来源: {api_key_source})")
    except Exception as e:
        print(f"❌ Kimi API客户端初始化失败: {str(e)}")
        kimi_client = None

# 全局对话历史（支持多个对话会话）
conversation_history = {
    "default": [
        {
            "role": "system",
            "content": "请作为一名专业的行测题目解析专家，仔细分析我提供的行测题目（无论是文字描述还是图片形式）。请提供准确的答案，并给出详细、清晰的解题步骤，阐述解题思路和方法。对于数量关系和资料分析题，请说明所用的数学原理、公式或速算技巧；对于判断推理题，请解释逻辑链条或推理过程；对于言语理解题，请分析选项的正确性及错误选项的误导性；对于常识判断题，请简要解释涉及的知识点。如果可能，请指出该题所属的具体题型（如：行程问题、削弱论证、主旨概括等）。力求简洁明了，但不失严谨，最终目标是帮助得到题目答案。"
        }
    ]
}

# 预设提示词模板

PRESET_PROMPTS = {
    "题目解析": "请仔细分析这张图片中的题目，提供详细的解题步骤和答案。",
    "代码审查": "请分析这张图片中的代码，指出可能的问题、改进建议，并提供优化方案。",
    "代码解题": "请分析这张图片中问题，理解其尝试解决的问题，并提供一个正确且高效的解决方案，附带详细解释。使用python编写代码",
    "数据分析": "请分析这张图片中的数据、图表或统计信息，并给出关键发现。",
}


# 全局错误处理器
@app.errorhandler(Exception)
def handle_error(error):
    """处理所有未捕获的异常"""
    app.logger.error(f"❌ 发生异常: {str(error)}", exc_info=True)
    return {
        'error': '❌ 服务器内部错误',
        'message': f'❌ {str(error)}'
    }, 500


# favicon 处理 - 统一使用SVG版本
@app.route('/favicon.svg')
def favicon_svg():
    """处理浏览器请求的favicon.svg"""
    try:
        favicon_path = get_resource_path('templates/favicon.svg')
        return send_file(favicon_path, mimetype='image/svg+xml')
    except:
        return '', 204

@app.route('/favicon.ico')
def favicon_ico():
    """处理旧版favicon.ico请求 - 重定向到SVG"""
    try:
        favicon_path = get_resource_path('templates/favicon.svg')
        return send_file(favicon_path, mimetype='image/svg+xml')
    except:
        return '', 204

@app.route('/templates/favicon.svg')
def templates_favicon_svg():
    """处理前端请求的templates路径下的favicon"""
    try:
        favicon_path = get_resource_path('templates/favicon.svg')
        return send_file(favicon_path, mimetype='image/svg+xml')
    except:
        return '', 204

save_path = './img'

# --------------------------------------------------------------工具方法 开始------------------------------------------------------
'''
获取当前时间 格式：2023-10-10 14:58:39
'''


def getCurrentTime():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


''''
获取当前时间时间戳 10位数字 eg: 1696921316
'''


def getNowTimeStamp():
    return int(datetime.now().timestamp())


'''
屏幕截图
'''


def grabScreenAndSave(save_path):

    save_path = path.abspath(save_path)
    # 判断文件是否存在，不存在则新建
    if not path.exists(save_path):
        print(f"📁 创建文件夹保存截图: {save_path}")
        makedirs(save_path)

    img = ImageGrab.grab()  # 无参数默认全屏截屏
    save_path = path.join(save_path, str(getNowTimeStamp()) + ".jpg")
    print(f"💾 保存文件: {save_path}")
    img.save(save_path)
    return True, getCurrentTime()


'''
获取所有图片名
'''


def getAllImageFileName():
    try:
        save_path_img = path.abspath(save_path)
        if not path.exists(save_path_img):
            print(f"⚠️  警告: 图片保存路径不存在: {save_path_img}")
            return []
        
        files = []
        for file in listdir(save_path_img):
            file_path = path.join(save_path_img, file)
            if path.isfile(file_path) and file_path.lower().endswith('.jpg'):
                files.append(file_path)

        files.sort()
        files.reverse()
        return files
    except Exception as e:
        print(f"❌ 错误: 获取图片列表失败: {str(e)}")
        return []
# --------------------------------------------------------------工具方法 结束------------------------------------------------------


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查端点，用于诊断问题"""
    return {'status': '✅ ok', 'message': '✨ 应用正在正常运行'}, 200


@app.route('/debug', methods=['GET'])
def debug_info():
    """调试信息端点，用于诊断配置问题"""
    try:
        img_path = path.abspath(save_path)
        img_exists = path.exists(img_path)
        img_count = len(getAllImageFileName()) if img_exists else 0
        
        return {
            'status': '✅ ok',
            'image_path': img_path,
            'image_path_exists': '✅ 存在' if img_exists else '❌ 不存在',
            'image_count': f'📸 {img_count} 张图片',
            'message': '✨ 应用配置正常'
        }, 200
    except Exception as e:
        return {
            'status': '❌ error',
            'message': f'❌ {str(e)}'
        }, 500


@app.route('/fontv2', methods=['GET'])
def font():
    """fontv2页面路由 - 返回美观的HTML页面"""
    app.logger.info("📄 加载fontv2页面")
    content = ''
    try:
        index_html_path = get_resource_path('index.html')
        with open(index_html_path, encoding='utf-8') as f:
            content = f.read()
        app.logger.info("📄 成功加载fontv2页面HTML")
    except Exception as e:
        app.logger.error(f"❌ 加载fontv2页面失败: {str(e)}")
        content = htmlText.text
    return content


@app.route('/kimi', methods=['GET'])
def kimi_page():
    """Kimi AI集成页面 - 左右分屏布局，包含AI聊天功能"""
    app.logger.info("📄 加载 Kimi AI 集成页面")
    content = ''
    try:
        kimi_html_path = get_resource_path('templates/kimi-integrated.html')
        with open(kimi_html_path, encoding='utf-8') as f:
            content = f.read()
        app.logger.info("📄 成功加载 Kimi AI 页面HTML")
    except Exception as e:
        app.logger.error(f"❌ 加载 Kimi AI 页面失败: {str(e)}")
        # 如果找不到文件，返回简单的错误页面
        content = '<h1>❌ 无法加载Kimi AI页面</h1><p>' + str(e) + '</p>'
    return content


'''
html页面
'''

@app.route('/')
def index():
    """根页面路由 - 返回带AYC404标识的HTML"""
    content = ''
    try:
        index_html_path = get_resource_path('index.html')
        with open(index_html_path, encoding='utf-8') as f:
            content = f.read()
        app.logger.info("📄 成功加载根页面HTML")
    except Exception as e:
        app.logger.error(f"❌ 加载根页面失败: {str(e)}")
        content = htmlText.text
    return content


'''
收到发送来的文本，拷贝到剪切板
'''


@app.route('/getContent', methods=['POST'])
def getContent():
    try:
        data = request.get_json()
        app.logger.info(f"📨 [{'POST'}] 接收到内容请求: {str(data)[:50]}...")
        text = data['content']
        copyToPlate(text)
        return {'status': '✅ success', 'message': '文本已复制到剪贴板'}, 200
    except Exception as e:
        app.logger.error(f"❌ 处理内容请求失败: {str(e)}")
        return {'status': '❌ error', 'message': str(e)}, 400


'''
截图
'''


@app.route('/grapScreen', methods=['GET'])
def grapScreen():
    isSuccess, filename = grabScreenAndSave(save_path)
    res = {
        "msg": "📸 截图成功！"
    }
    if isSuccess:
        # 获取最新的截图文件名
        files = getAllImageFileName()
        if files:
            latest_file = path.basename(files[0])
            res['fileName'] = latest_file
        return res, 200
    res['msg'] = "❌ 截图失败，请联系管理员"
    return res, 500


'''
返回最后一个图片
'''


@app.route('/getImageLast', methods=['GET'])
def get_image():
    try:
        files = getAllImageFileName()
        if not files:
            app.logger.warning("⚠️  未找到任何图片")
            return {'error': '❌ 没有找到图片'}, 404
        app.logger.info(f"📸 成功获取最新图片: {path.basename(files[0])}")
        return send_file(files[0], mimetype='image/jpeg')
    except Exception as e:
        app.logger.error(f"❌ 获取图片失败: {str(e)}")
        return {'error': f'❌ 获取图片失败: {str(e)}'}, 500


'''
根据文件名获取图片
'''


@app.route('/getImageByFileName/<string:fileName>', methods=['GET'])
def get_image_by_name(fileName):
    try:
        # 对URL编码的文件名进行解码
        fileName = unquote(fileName)
        # 获取文件名
        # file_name = request.args.get('fileName')
        file_path = path.join(path.abspath(save_path), fileName)
        if not path.exists(file_path):
            app.logger.warning(f"⚠️  文件不存在: {fileName}")
            return {'error': '❌ 文件不存在'}, 404
        app.logger.info(f"📸 成功获取指定图片: {fileName}")
        return send_file(file_path, mimetype='image/jpeg')
    except Exception as e:
        app.logger.error(f"❌ 获取指定图片失败: {str(e)}")
        return {'error': f'❌ 获取指定图片失败: {str(e)}'}, 500


'''
返回所有图片name
'''


@app.route('/getAllImageFileName', methods=['GET'])
def get_all_image_by_name():
    try:
        files = getAllImageFileName()
        file_names = [path.basename(f) for f in files]
        app.logger.info(f"📸 成功获取所有图片列表，共 {len(file_names)} 张")
        return json.dumps(file_names)
    except Exception as e:
        app.logger.error(f"❌ 获取所有图片文件名失败: {str(e)}")
        return json.dumps([])


'''
复制到剪切板
'''


def copyToPlate(text):
    pyperclip.copy(text)  # 将文本复制到剪贴板
    # 检查剪贴板中的内容是否与复制的文本一致
    clipboard_content = pyperclip.paste()
    if clipboard_content == text:
        app.logger.info(f"✅ [{getCurrentTime()}] 文本已成功复制到剪贴板: {text[:30]}...")
    else:
        app.logger.info(f"❌ [{getCurrentTime()}] 无法复制文本到剪贴板")


# ========== Kimi AI 功能路由 ==========

@app.route('/ai/settings', methods=['GET', 'POST'])
def ai_settings():
    """AI设置页面 - 允许用户输入或验证API密钥"""
    global kimi_client, kimi_api_key
    
    if request.method == 'POST':
        try:
            # 安全地获取JSON数据
            data = request.get_json(silent=True) or {}
            api_key = data.get('api_key', '').strip() if data else ''
            
            if not api_key:
                return {'status': '❌ error', 'message': 'API密钥不能为空'}, 400
            
            app.logger.info(f"🔑 正在验证API密钥...")
            
            # 测试API密钥是否有效
            test_client = OpenAI(
                api_key=api_key,
                base_url="https://api.moonshot.cn/v1"
            )
            
            # 尝试列出模型来验证密钥
            models = test_client.models.list()
            model_count = len(list(models.data))
            
            # 如果成功，更新全局客户端
            kimi_client = test_client
            kimi_api_key = api_key
            
            # 保存API密钥到本地文件
            save_success = save_kimi_api_key_to_file(api_key)
            
            app.logger.info(f"✅ API密钥验证成功，可用模型数: {model_count}")
            return {
                'status': '✅ success',
                'message': '✅ API密钥已验证并保存到本地' if save_success else '⚠️ API密钥已验证但保存失败',
                'models_available': model_count,
                'saved_to_file': save_success
            }, 200
            
        except Exception as e:
            error_msg = str(e)
            app.logger.error(f"❌ API密钥验证失败: {error_msg}")
            return {
                'status': '❌ error', 
                'message': f'验证失败: {error_msg[:100]}'
            }, 400
    
    # GET请求 - 返回当前配置状态
    return {
        'status': '✅ ok' if kimi_client else '❌ error',
        'api_key_configured': bool(kimi_api_key),
        'message': 'Kimi API已配置' if kimi_client else '请先配置Kimi API密钥'
    }, 200


@app.route('/ai/presets', methods=['GET'])
def get_presets():
    """获取预设提示词列表"""
    try:
        app.logger.info("📋 获取预设提示词列表")
        return {
            'status': '✅ success',
            'presets': PRESET_PROMPTS
        }, 200
    except Exception as e:
        app.logger.error(f"❌ 获取预设提示词失败: {str(e)}")
        return {'status': '❌ error', 'message': str(e)}, 500


@app.route('/ai/chat', methods=['POST'])
def ai_chat():
    """与Kimi AI进行对话"""
    if not kimi_client:
        return {
            'status': '❌ error',
            'message': '❌ Kimi API未配置，请先在设置中输入API密钥'
        }, 400
    
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id', 'default')
        
        if not user_message:
            return {'status': '❌ error', 'message': '消息不能为空'}, 400
        
        # 初始化新的会话历史
        if session_id not in conversation_history:
            conversation_history[session_id] = [
                {
                    "role": "system",
                    "content": "你是 Kimi，由 Moonshot AI 提供的人工智能助手，你更擅长中文和英文的对话。你会为用户提供安全，有帮助，准确的回答。同时，你会拒绝一切涉及恐怖主义，种族歧视，黄色暴力等问题的回答。Moonshot AI 为专有名词，不可翻译成其他语言。"
                }
            ]
        
        # 添加用户消息到对话历史
        conversation_history[session_id].append({
            "role": "user",
            "content": user_message
        })
        
        app.logger.info(f"📨 [用户] {user_message[:50]}...")
        
        # 检测对话历史中是否包含图片内容，如果包含则使用支持视觉的模型
        has_image_content = False
        for msg in conversation_history[session_id]:
            if isinstance(msg.get('content'), list):
                for content_item in msg['content']:
                    if isinstance(content_item, dict) and content_item.get('type') == 'image_url':
                        has_image_content = True
                        break
                if has_image_content:
                    break
        
        # 根据是否包含图片选择合适的模型
        if has_image_content:
            model_name = "moonshot-v1-8k-vision-preview"
            app.logger.info("🖼️ 检测到对话历史中包含图片，使用视觉模型")
        else:
            model_name = "kimi-k2-0905-preview"
            app.logger.info("💬 纯文本对话，使用标准模型")
        
        # 调用Kimi API
        response = kimi_client.chat.completions.create(
            model=model_name,
            messages=conversation_history[session_id],
            temperature=0.6,
            max_tokens=2048
        )
        
        assistant_message = response.choices[0].message.content
        
        # 添加AI回复到对话历史
        conversation_history[session_id].append({
            "role": "assistant",
            "content": assistant_message
        })
        
        app.logger.info(f"🤖 [Kimi] {assistant_message[:50]}...")
        
        return {
            'status': '✅ success',
            'message': assistant_message,
            'session_id': session_id,
            'token_usage': {
                'prompt_tokens': response.usage.prompt_tokens,
                'completion_tokens': response.usage.completion_tokens,
                'total_tokens': response.usage.total_tokens
            }
        }, 200
        
    except Exception as e:
        app.logger.error(f"❌ AI对话失败: {str(e)}")
        return {'status': '❌ error', 'message': f'AI对话失败: {str(e)}'}, 500


@app.route('/ai/analyze-image', methods=['POST'])
def analyze_image():
    """使用Kimi Vision模型分析图片"""
    if not kimi_client:
        return {
            'status': '❌ error',
            'message': '❌ Kimi API未配置，请先在设置中输入API密钥'
        }, 400
    
    try:
        data = request.get_json()
        image_path = data.get('image_path', '').strip()
        preset_key = data.get('preset', '题目解析')
        custom_prompt = data.get('prompt', '').strip()
        session_id = data.get('session_id', 'default')
        
        if not image_path:
            return {'status': '❌ error', 'message': '图片路径不能为空'}, 400
        
        # 转换为绝对路径
        abs_image_path = path.abspath(image_path)
        
        if not path.exists(abs_image_path):
            return {'status': '❌ error', 'message': f'图片文件不存在: {abs_image_path}'}, 404
        
        # 确定使用的提示词
        if custom_prompt:
            prompt_text = custom_prompt
        elif preset_key in PRESET_PROMPTS:
            prompt_text = PRESET_PROMPTS[preset_key]
        else:
            prompt_text = PRESET_PROMPTS['题目解析']
        
        app.logger.info(f"📸 分析图片: {abs_image_path}")
        app.logger.info(f"💬 使用提示词 [{preset_key}]: {prompt_text[:50]}...")
        
        # 将图片编码为base64
        with open(abs_image_path, 'rb') as f:
            image_base64 = base64.b64encode(f.read()).decode('utf-8')
        
        # 检测图片格式
        file_ext = path.splitext(abs_image_path)[1].lower()
        mime_type_map = {
            '.jpg': 'jpeg',
            '.jpeg': 'jpeg',
            '.png': 'png',
            '.gif': 'gif',
            '.webp': 'webp'
        }
        mime_type = mime_type_map.get(file_ext, 'jpeg')
        
        # 初始化会话（如果需要）
        if session_id not in conversation_history:
            conversation_history[session_id] = [
                {
                    "role": "system",
                    "content": "你是 Kimi，由 Moonshot AI 提供的人工智能助手，你更擅长中文和英文的对话。你会为用户提供安全，有帮助，准确的回答。同时，你会拒绝一切涉及恐怖主义，种族歧视，黄色暴力等问题的回答。Moonshot AI 为专有名词，不可翻译成其他语言。"
                }
            ]
        
        # 构建包含图片的消息
        user_message = {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/{mime_type};base64,{image_base64}"
                    }
                },
                {
                    "type": "text",
                    "text": prompt_text
                }
            ]
        }
        
        # 添加到对话历史
        conversation_history[session_id].append(user_message)
        
        # 调用Kimi Vision API
        response = kimi_client.chat.completions.create(
            model="moonshot-v1-8k-vision-preview",
            messages=conversation_history[session_id],
            temperature=0.6,
            max_tokens=2048
        )
        
        assistant_message = response.choices[0].message.content
        
        # 添加AI回复到对话历史
        conversation_history[session_id].append({
            "role": "assistant",
            "content": assistant_message
        })
        
        app.logger.info(f"✅ 图片分析成功: {assistant_message[:50]}...")
        
        # URL编码文件名以支持中文等特殊字符
        from urllib.parse import quote
        encoded_filename = quote(path.basename(abs_image_path), safe='')
        
        return {
            'status': '✅ success',
            'analysis': assistant_message,
            'preset_used': preset_key,
            'image_file': path.basename(abs_image_path),
            'image_url': f"/getImageByFileName/{encoded_filename}",
            'session_id': session_id,
            'token_usage': {
                'prompt_tokens': response.usage.prompt_tokens,
                'completion_tokens': response.usage.completion_tokens,
                'total_tokens': response.usage.total_tokens
            }
        }, 200
        
    except Exception as e:
        app.logger.error(f"❌ 图片分析失败: {str(e)}")
        return {'status': '❌ error', 'message': f'图片分析失败: {str(e)}'}, 500


@app.route('/ai/clear-history', methods=['POST'])
def clear_history():
    """清除对话历史"""
    global conversation_history
    
    try:
        data = request.get_json()
        session_id = data.get('session_id', 'default')
        
        if session_id in conversation_history:
            # 保留系统消息，清除其他
            conversation_history[session_id] = [
                {
                    "role": "system",
                    "content": "你是 Kimi，由 Moonshot AI 提供的人工智能助手，你更擅长中文和英文的对话。你会为用户提供安全，有帮助，准确的回答。同时，你会拒绝一切涉及恐怖主义，种族歧视，黄色暴力等问题的回答。Moonshot AI 为专有名词，不可翻译成其他语言。"
                }
            ]
            app.logger.info(f"🗑️  已清除会话 [{session_id}] 的对话历史")
            return {'status': '✅ success', 'message': '对话历史已清除'}, 200
        else:
            return {'status': '⚠️  warning', 'message': '会话不存在'}, 404
            
    except Exception as e:
        app.logger.error(f"❌ 清除对话历史失败: {str(e)}")
        return {'status': '❌ error', 'message': str(e)}, 500


if __name__ == '__main__':

    # 初始化输出优化
    from colorama import Fore, Back, Style, init
    init(autoreset=True)
    
    # 高端启动画面
    print("\n")
    print(Fore.CYAN + "╔" + "═"*58 + "╗" + Style.RESET_ALL)
    print(Fore.CYAN + "║" + Style.RESET_ALL + " "*14 + Fore.MAGENTA + "🚀 共享剪切板应用启动中" + Style.RESET_ALL + " "*20 + Fore.CYAN + "║" + Style.RESET_ALL)
    print(Fore.CYAN + "║" + Style.RESET_ALL + " "*18 + Fore.CYAN + "Shared Clipboard v0.2.1" + Style.RESET_ALL + " "*15 + Fore.CYAN + "║" + Style.RESET_ALL)
    print(Fore.CYAN + "╚" + "═"*58 + "╝" + Style.RESET_ALL + "\n")
    
    # ⚠️ 重要：首次运行时配置Windows防火墙
    # 这是确保远程连接能正常工作的关键步骤
    import subprocess
    import platform
    
    def setup_firewall_rule():
        """
        自动配置Windows防火墙规则，允许8088端口的入站连接
        这是首次运行时的必要操作，用于解决远程连接无法建立的问题
        """
        # 标记文件，用于记录防火墙是否已配置
        firewall_marker = path.join(path.dirname(os.path.abspath(__file__)), '.firewall_configured')
        
        # 如果已经配置过，跳过
        if path.exists(firewall_marker):
            print(Fore.GREEN + "✅ 防火墙规则已配置 (系统记录存在)" + Style.RESET_ALL)
            return
        
        # 仅在Windows系统上执行
        if platform.system() != 'Windows':
            print("⚠️  当前系统非Windows，跳过防火墙配置")
            return
        
        print(Fore.YELLOW + "┌─ 🔥 配置防火墙规则" + "─"*37 + "┐" + Style.RESET_ALL)
        
        try:
            # 执行netsh命令添加防火墙规则
            # 允许TCP端口8088的入站连接
            cmd = 'netsh advfirewall firewall add rule name="Allow Port 8088 TCP" dir=in action=allow protocol=tcp localport=8088 enable=yes'
            
            # 使用subprocess运行PowerShell命令，需要管理员权限
            # shell=True 确保命令能正确执行
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(Fore.GREEN + "└─ ✅ 防火墙规则配置成功！" + "─"*32 + "┘" + Style.RESET_ALL)
                print(Fore.GREEN + f"   ✓ 规则名称: Allow Port 8088 TCP" + Style.RESET_ALL)
                print(Fore.GREEN + f"   ✓ 协议: TCP | 端口: 8088 | 方向: 入站" + Style.RESET_ALL)
                
                # 创建标记文件，标记防火墙已配置
                try:
                    with open(firewall_marker, 'w') as f:
                        f.write('Firewall rule configured\n')
                except Exception as e:
                    pass
                    
            else:
                # 如果命令失败，可能是权限不足或规则已存在
                error_output = result.stderr.strip()
                
                # 检查是否是因为规则已存在
                if '存在' in error_output or 'exists' in error_output.lower():
                    print(Fore.GREEN + "└─ ✅ 防火墙规则已存在 (可复用)" + "─"*35 + "┘" + Style.RESET_ALL)
                    
                    # 创建标记文件
                    try:
                        with open(firewall_marker, 'w') as f:
                            f.write('Firewall rule configured\n')
                    except Exception as e:
                        pass
                else:
                    print(Fore.YELLOW + "└─ ⚠️  防火墙规则配置失败" + "─"*35 + "┘" + Style.RESET_ALL)
                    print(Fore.YELLOW + "   💡 可能原因:" + Style.RESET_ALL)
                    print(Fore.YELLOW + "      • 需要管理员权限 → 以管理员身份运行应用" + Style.RESET_ALL)
                    print(Fore.YELLOW + "      • 防火墙服务已禁用 → 检查Windows防火墙状态" + Style.RESET_ALL)
                    print(Fore.YELLOW + "      • 规则已存在 → 请手动验证防火墙规则" + Style.RESET_ALL)
                    
        except Exception as e:
            print(Fore.RED + "└─ ❌ 配置防火墙时发生错误" + "─"*34 + "┘" + Style.RESET_ALL)
    
    # 在应用启动前执行防火墙配置
    setup_firewall_rule()
    
    try:
        grabScreenAndSave(save_path)
        print(Fore.GREEN + "✅ 初始化截图成功" + Style.RESET_ALL)
    except Exception as e:
        app.logger.error(f"启动时截图失败: {str(e)}")
        print(Fore.YELLOW + f"⚠️  初始化截图失败: {str(e)}" + Style.RESET_ALL)
    
    ip_address = '127.0.0.1'
    try:
        # 获取本机主机名
        hostname = socket.gethostname()
        # 获取本机IP - 增强版本，支持多网卡和IPv4优先策略
        try:
            # 尝试获取IPv4地址
            ip_address = socket.gethostbyname(hostname)
        except socket.gaierror:
            # 如果主机名解析失败，尝试从套接字连接推断IP
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                ip_address = s.getsockname()[0]
                s.close()
            except Exception:
                ip_address = '127.0.0.1'
        
        print(Fore.CYAN + f"🖥️  IP 地址: {ip_address}" + Style.RESET_ALL)
        print(Fore.CYAN + f"🖥️  主机名: {hostname}" + Style.RESET_ALL)
    except Exception as e:
        app.logger.error(f"获取IP失败，使用本地地址: {str(e)}")
        print(Fore.YELLOW + f"⚠️  获取IP失败，使用本地地址: {str(e)}" + Style.RESET_ALL)
    
    # 默认打开地址 - 延迟启动（确保Flask已完全初始化）
    import time
    import threading
    
    # def open_browser_delayed():
    #     """在后台线程中延迟打开浏览器，避免阻塞Flask启动"""
    #     time.sleep(3)
    #     try:
    #         webbrowser.open('http://127.0.0.1:8088/')
    #         webbrowser.open('http://127.0.0.1:8088/fontv2')
    #         print("🌐 浏览器已自动打开\n")
    #     except Exception as e:
    #         app.logger.error(f"打开浏览器失败: {str(e)}")
    #         print(f"⚠️  打开浏览器失败: {str(e)}\n")
    
    # # 启动浏览器打开线程
    # browser_thread = threading.Thread(target=open_browser_delayed, daemon=True)
    # browser_thread.start()

    # 生成并显示二维码
    def display_qr_codes():
        """生成并在终端显示二维码"""
        try:
            import qrcode
            
            # 远程访问地址
            remote_url = f'http://{ip_address}:8088'
            # 字体页面地址
            fontv2_url = f'http://{ip_address}:8088/fontv2'
            
            print("\n" + Fore.MAGENTA + "╔" + "═"*58 + "╗" + Style.RESET_ALL)
            print(Fore.MAGENTA + "║" + Style.RESET_ALL + " "*15 + Fore.MAGENTA + "📲 扫描二维码快速访问" + Style.RESET_ALL + " "*20 + Fore.MAGENTA + "║" + Style.RESET_ALL)
            print(Fore.MAGENTA + "╚" + "═"*58 + "╝" + Style.RESET_ALL)
            
            # 生成远程访问二维码
            print(f"\n{Fore.GREEN}① 远程访问二维码 - {remote_url}{Style.RESET_ALL}")
            print("-"*60)
            qr_remote = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=1,
                border=2,
            )
            qr_remote.add_data(remote_url)
            qr_remote.make(fit=True)
            qr_remote.print_ascii(invert=True)
            
            # 生成字体页面二维码
            print(f"\n{Fore.MAGENTA}② 字体页面二维码 - {fontv2_url}{Style.RESET_ALL}")
            print("-"*60)
            qr_fontv2 = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=1,
                border=2,
            )
            qr_fontv2.add_data(fontv2_url)
            qr_fontv2.make(fit=True)
            qr_fontv2.print_ascii(invert=True)
            
            # 生成Kimi AI页面二维码
            kimi_url = f'http://{ip_address}:8088/kimi'
            print(f"\n{Fore.CYAN}③ Kimi AI 二维码 - {kimi_url}{Style.RESET_ALL}")
            print("-"*60)
            qr_kimi = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=1,
                border=2,
            )
            qr_kimi.add_data(kimi_url)
            qr_kimi.make(fit=True)
            qr_kimi.print_ascii(invert=True)
            
            print("\n" + "="*60)
        except ImportError:
            print("\n⚠️  二维码库未安装，请运行: pip install qrcode colorama")
        except Exception as e:
            print(f"\n⚠️  生成二维码失败: {str(e)}")

    # 显示二维码
    display_qr_codes()

    # 最终启动信息
    print("\n" + Fore.CYAN + "╔" + "═"*58 + "╗" + Style.RESET_ALL)
    print(Fore.CYAN + "║" + Style.RESET_ALL + " "*18 + Fore.CYAN + "✨ 应用即将启动！" + Style.RESET_ALL + " "*21 + Fore.CYAN + "║" + Style.RESET_ALL)
    print(Fore.CYAN + "║" + Style.RESET_ALL + " "*10 + "按 " + Fore.YELLOW + "CTRL+C" + Style.RESET_ALL + " 停止应用 | 按 " + Fore.YELLOW + "Q" + Style.RESET_ALL + " 查看帮助" + " "*16 + Fore.CYAN + "║" + Style.RESET_ALL)
    print(Fore.CYAN + "╠" + "═"*58 + "╣" + Style.RESET_ALL)
    print(Fore.CYAN + "║ " + Style.RESET_ALL + Fore.CYAN + "访问地址" + Style.RESET_ALL + " "*50 + Fore.CYAN + "║" + Style.RESET_ALL)
    print(Fore.CYAN + "║ " + Style.RESET_ALL + f"  🔗 本地: " + Fore.YELLOW + f"http://127.0.0.1:8088" + Style.RESET_ALL + " "*31 + Fore.CYAN + "║" + Style.RESET_ALL)
    print(Fore.CYAN + "║ " + Style.RESET_ALL + f"  🔗 远程: " + Fore.YELLOW + f"http://{ip_address}:8088" + Style.RESET_ALL + " "*33 + Fore.CYAN + "║" + Style.RESET_ALL)
    print(Fore.CYAN + "║ " + Style.RESET_ALL + f"  🔗 字体: " + Fore.YELLOW + f"http://{ip_address}:8088/fontv2" + Style.RESET_ALL + " "*26 + Fore.CYAN + "║" + Style.RESET_ALL)
    print(Fore.CYAN + "║ " + Style.RESET_ALL + f"  🤖 Kimi: " + Fore.YELLOW + f"http://{ip_address}:8088/kimi" + Style.RESET_ALL + " "*27 + Fore.CYAN + "║" + Style.RESET_ALL)
    print(Fore.CYAN + "╚" + "═"*58 + "╝" + Style.RESET_ALL)
    print("\n" + Fore.GREEN + "🚀 Flask 服务启动中..." + Style.RESET_ALL + "\n")
    
    # Flask启动 - 0.0.0.0绑定确保接受所有网络接口连接
    # 禁用Werkzeug的自动重载器（在打包环境中可能导致问题）
    app.run(port=8088, host='0.0.0.0', debug=False, use_reloader=False, threaded=True)    

