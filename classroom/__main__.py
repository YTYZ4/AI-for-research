"""Loopback-only classroom server. Start with python -m classroom."""
import argparse
import json
import mimetypes
import re
import threading
import urllib.error
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .core import (TITLES, BASE, LIMITS, prepare, stream_chat, question, grade, replays,
                   experiment, credentials)

HERE=Path(__file__).parent
MODULES=HERE/'node_modules'
FILES={'/':HERE/'web/index.html', '/app.js':HERE/'web/app.js',
       **{'/'+f:HERE/'web'/f for f in ['guide.js', 'study.js', 'experiments.js', 'files.js']},
       '/fflate.js':MODULES/'fflate/esm/browser.js',
       '/style.css':HERE/'static/style.css', '/plots.js':HERE/'static/plots.js',
       '/modeling.svg':HERE/'static/modeling.svg',
       '/modeling-32.png':HERE/'static/modeling-32.png',
       '/modeling-180.png':HERE/'static/modeling-180.png',
       '/favicon.ico':HERE/'static/favicon.ico',
       '/marked.js':MODULES/'marked/lib/marked.esm.js',
       '/purify.js':MODULES/'dompurify/dist/purify.es.mjs',
       '/katex.js':MODULES/'katex/dist/katex.mjs',
       '/katex.css':MODULES/'katex/dist/katex.min.css'}
SLOTS=threading.BoundedSemaphore(3)
ERRORS={401:'密钥无效，请重新配置。',402:'账户余额不足。',403:'账号无访问权限。',
        429:'请求过于频繁，请稍后再试。',404:'请核对模型名称。'}


def encode(obj):
    return (json.dumps(obj,ensure_ascii=False)+'\n').encode()


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def headers_for(self,kind,status=200):
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers()

    def reply(self,data,status=200):
        self.headers_for('application/json; charset=utf-8',status)
        self.wfile.write(encode(data))

    def allowed(self):
        return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'

    def do_GET(self):
        if not self.allowed():
            return self.reply({},403)
        if self.path=='/api/start':
            try:
                key,model=credentials(backend='deepseek')
            except (OSError,ValueError):
                key=model=None
            return self.reply(dict(model=model if key else None,app='model-classroom',
                                   problems=[question(k) for k in TITLES],base=BASE,limits=LIMITS))
        file=FILES.get(self.path)
        if re.fullmatch('/fonts/KaTeX_[A-Za-z0-9-]+[.](woff2?|ttf)',self.path):
            file=MODULES/'katex/dist'/self.path[1:]
        if not file or not file.is_file():
            return self.reply({},404)
        mime=mimetypes.guess_type(file.name)[0] or 'application/octet-stream'
        self.headers_for(mime+('; charset=utf-8' if mime.startswith('text/') else ''))
        self.wfile.write(file.read_bytes())

    def do_POST(self):
        if (not self.allowed() or self.headers.get('Origin')!='http://'+self.headers['Host']
                or self.headers.get_content_type()!='application/json'):
            return self.reply({},403)
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<=250000:
                raise ValueError
            body=json.loads(self.rfile.read(size))
            if not isinstance(body,dict):
                raise ValueError
            if self.path=='/api/grade':
                key=body['case']
                return self.reply({**grade(key),'replay':replays()[key]})
            if self.path=='/api/solve':
                return self.reply(experiment(body))
            if self.path!='/api/chat':
                return self.reply({},404)
            messages=prepare(body)
        except (ValueError,KeyError,TypeError,RecursionError):
            return self.reply({'error':'请检查输入。对话过长时，请新建对话或缩短题目。'},400)
        except Exception:
            return self.reply({'error':'本地计算失败，请检查数据后重试。'},500)
        if not SLOTS.acquire(blocking=False):
            return self.reply({'error':'正在处理其他对话，请稍后再试。'},429)
        try:
            self.headers_for('application/x-ndjson; charset=utf-8')
            try:
                for chunk in stream_chat(messages):
                    self.wfile.write(encode({'text':chunk}))
                self.wfile.write(encode({'done':True}))
                return
            except urllib.error.HTTPError as exc:
                error=f'DeepSeek {exc.code}，'+ERRORS.get(exc.code,'服务暂时不可用。')
            except RuntimeError as exc:
                error=str(exc) if str(exc).startswith(('请在本机','回复未')) else '生成中断，请重试。'
            except (ConnectionResetError,BrokenPipeError):
                return
            except Exception:
                error='未能接收 DeepSeek 的完整回复，请检查网络和本地配置。'
            self.wfile.write(encode({'error':error}))
        finally:
            SLOTS.release()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',default=8765,type=int)
    parser.add_argument('--open',action='store_true')
    args=parser.parse_args()
    if not all(f.is_file() for f in FILES.values()):
        raise SystemExit('缺少前端文件，请运行 npm --prefix classroom ci --ignore-scripts')
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        url=f'http://127.0.0.1:{server.server_port}/'
        print('数学建模课堂已启动',url,'  按 Control+C 停止。',flush=True)
        if args.open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
