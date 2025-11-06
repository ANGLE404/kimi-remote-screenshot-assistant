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


# 全局错误处理器
@app.errorhandler(Exception)
def handle_error(error):
    """处理所有未捕获的异常"""
    app.logger.error(f"❌ 发生异常: {str(error)}", exc_info=True)
    return {
        'error': '❌ 服务器内部错误',
        'message': f'❌ {str(error)}'
    }, 500


# favicon 处理 - 避免404错误
@app.route('/favicon.ico')
def favicon():
    """处理浏览器自动请求的favicon.ico - 重定向到SVG"""
    try:
        favicon_path = get_resource_path('templates/favicon.svg')
        return send_file(favicon_path, mimetype='image/svg+xml')
    except:
        # 如果favicon不存在，返回空响应
        return '', 204

@app.route('/favicon.svg')
def favicon_svg():
    """处理SVG格式的favicon"""
    try:
        favicon_path = get_resource_path('templates/favicon.svg')
        return send_file(favicon_path, mimetype='image/svg+xml')
    except:
        # 如果favicon不存在，返回空响应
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


if __name__ == '__main__':

    # 初始化截图（增加异常处理）
    print("\n" + "="*60)
    print("🚀 共享剪切板应用启动中...")
    print("="*60 + "\n")
    
    try:
        grabScreenAndSave(save_path)
        print("✅ 初始化截图成功！\n")
    except Exception as e:
        app.logger.error(f"启动时截图失败: {str(e)}")
        print(f"⚠️  启动时截图失败: {str(e)}\n")
    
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
        
        print(f"🖥️  获取本机IP地址: {ip_address}")
        print(f"🖥️  获取主机名: {hostname}\n")
    except Exception as e:
        app.logger.error(f"获取IP失败，使用本地地址: {str(e)}")
        print(f"⚠️  获取IP失败，使用本地地址: {str(e)}\n")
    
    # 默认打开地址 - 延迟启动（确保Flask已完全初始化）
    import time
    import threading
    
    def open_browser_delayed():
        """在后台线程中延迟打开浏览器，避免阻塞Flask启动"""
        time.sleep(3)
        try:
            webbrowser.open('http://127.0.0.1:8088/')
            webbrowser.open('http://127.0.0.1:8088/fontv2')
            print("🌐 浏览器已自动打开\n")
        except Exception as e:
            app.logger.error(f"打开浏览器失败: {str(e)}")
            print(f"⚠️  打开浏览器失败: {str(e)}\n")
    
    # 启动浏览器打开线程
    browser_thread = threading.Thread(target=open_browser_delayed, daemon=True)
    browser_thread.start()

    print("="*60)
    print("✨ 应用即将启动！")
    print("="*60)
    print(f"📱 访问地址:")
    print(f"   🔗 本地访问: http://127.0.0.1:8088")
    print(f"   🔗 远程访问: http://{ip_address}:8088")
    print(f"   🔗 字体页面: http://{ip_address}:8088/fontv2")
    print("="*60)
    print("💡 提示: 按 CTRL+C 可停止应用")
    print("💡 提示: 首次运行时可能需要防火墙授权\n")
    print("🚀 Flask服务启动中...\n")
    
    # Flask启动 - 0.0.0.0绑定确保接受所有网络接口连接
    # 禁用Werkzeug的自动重载器（在打包环境中可能导致问题）
    app.run(port=8088, host='0.0.0.0', debug=False, use_reloader=False, threaded=True)    

