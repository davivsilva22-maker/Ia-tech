import json
import os
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            dados = json.loads(self.rfile.read(tamanho))

            mensagem = dados.get("mensagem", "")

            chave = os.environ.get("AI_API_KEY")
            url = os.environ.get("AI_API_URL")
            modelo = os.environ.get("AI_MODEL")

            if not chave or not url or not modelo:
                raise Exception("Configure AI_API_KEY, AI_API_URL e AI_MODEL na Vercel.")

            payload = {
                "model": modelo,
                "messages": [
                    {
                        "role": "system",
                        "content": "Você é a Minha IA, um assistente inteligente que responde em português brasileiro."
                    },
                    {
                        "role": "user",
                        "content": mensagem
                    }
                ]
            }

            requisicao = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {chave}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )

            with urllib.request.urlopen(requisicao, timeout=20) as resposta:
                resultado = json.loads(resposta.read())

            texto = resultado["choices"][0]["message"]["content"]

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            self.wfile.write(
                json.dumps({"resposta": texto}).encode("utf-8")
            )

        except Exception as erro:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            self.wfile.write(
                json.dumps({"erro": str(erro)}).encode("utf-8")
            )
