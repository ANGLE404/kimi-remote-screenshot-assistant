text = '''<!DOCTYPE html>
<html>

<head>
    <title>AYC404 - 共享剪切板</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #f5f0ff 0%, #ede5ff 100%);
            color: #4a4a6a;
        }
        .ayc404-badge {
            position: fixed;
            top: 0;
            right: 0;
            background: linear-gradient(135deg, #9370db 0%, #c8a3f7 100%);
            color: white;
            padding: 8px 16px;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 1px;
            box-shadow: 0 4px 12px rgba(147, 112, 219, 0.3);
            border-radius: 0 0 0 10px;
            z-index: 999;
            display: flex;
            align-items: center;
            gap: 6px;
        }
    </style>
</head>

<body>
    <!-- AYC404 品牌徽章 -->
    <div class="ayc404-badge">✨ AYC404</div>

    <h1></h1>

    <!-- <input type="text" id="myInput" placeholder="在这里输入文本"> -->
    <textarea id="mytextArea" rows="10" cols="100"> </textarea>
    <br />

    <button onclick="myFunction()">发送</button>

    <button style="margin-left: 20px;" onclick="clearAll()">清空</button>

    <button style="margin-left: 20px;" onclick="grapScreen()">截屏</button>

    <br />
    <br />

    <a href="/getImageLast" target="_blank">
        <img id="myImg" width="50%" src="/getImageLast" alt="最近截图">
    </a>
    <script>

        // 截屏
        function grapScreen() {
            sendHttpGetRequest('/grapScreen');
            sleep(100)
            location.reload();
        }

        // 睡眠
        function sleep(time) {
            var timeStamp = new Date().getTime();
            var endTime = timeStamp + time;
            while (true) {
                if (new Date().getTime() > endTime) {
                    return;
                }
            }
        }

        // 清空文本
        function clearAll() {
            document.getElementById("mytextArea").value = "";
        }

        // 发送文本
        function myFunction() {
            var inputValue = document.getElementById("mytextArea").value;
            var requestBody = {
                content: inputValue
            };
            sendHttpPostRequest('/getContent', requestBody);
            alert("输入的文本是: " + inputValue);
        }

        function sendHttpGetRequest(url) {
            var xhr = new XMLHttpRequest();
            xhr.open('GET', url, true);

            xhr.onreadystatechange = function () {
                if (xhr.readyState === XMLHttpRequest.DONE) {
                    if (xhr.status === 200) {
                        var response = JSON.parse(xhr.responseText);
                        console.log(response);
                        alert(response['msg'])
                    } else {
                        console.log('请求失败');
                        alert(response['msg'])
                    }
                }
            };
            xhr.send();
        };

        function sendHttpPostRequest(url, requestBody) {
            var xhr = new XMLHttpRequest();
            host = window.location.host;
            xhr.open('POST', url, true);
            xhr.setRequestHeader('Content-Type', 'application/json');
            xhr.onreadystatechange = function () {
                if (xhr.readyState === 4 && xhr.status === 200) {
                    var response = xhr.responseText;
                    console.log('请求成功：', response);
                } else if (xhr.readyState === 4) {
                    console.log('请求失败：', xhr.status);
                }
            };

            xhr.send(JSON.stringify(requestBody));
        }
    </script>
</body>

</html>'''