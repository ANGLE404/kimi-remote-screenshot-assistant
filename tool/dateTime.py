from datetime import datetime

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