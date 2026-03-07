from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from flask import Flask, jsonify, render_template, request


SYSTEM_PROMPT = (
    "You are a helpful Japanese assistant for a website chatbot. "
    "Keep responses concise, practical, and polite."
)

FALLBACK_REPLY = (
    "今はローカル応答モードです。`OPENAI_API_KEY` を設定すると、"
    "AIモデルの応答に切り替わります。"
)


def _load_dotenv(path: str = ".env") -> None:
    if not os.path.exists(path):
        return

    try:
        with open(path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip("'").strip('"')
                if key and key not in os.environ:
                    os.environ[key] = value
    except OSError:
        # .env is optional; ignore read failures.
        pass


def _extract_text_from_responses_api(data: dict[str, Any]) -> str:
    output_text = data.get("output_text")
    if isinstance(output_text, str) and output_text.strip():
        return output_text.strip()

    chunks: list[str] = []
    for item in data.get("output", []):
        if item.get("type") != "message":
            continue
        for content in item.get("content", []):
            text = content.get("text")
            if isinstance(text, str) and text.strip():
                chunks.append(text.strip())
    return "\n".join(chunks).strip()


def _call_openai(messages: list[dict[str, str]]) -> str:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")

    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip()
    payload = {
        "model": model,
        "input": [
            {"role": "system", "content": [{"type": "input_text", "text": SYSTEM_PROMPT}]},
            *[
                {"role": m["role"], "content": [{"type": "input_text", "text": m["content"]}]}
                for m in messages
            ],
        ],
        "temperature": 0.7,
        "max_output_tokens": 600,
    }
    body = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        data=body,
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            data = json.loads(res.read().decode("utf-8"))
            text = _extract_text_from_responses_api(data)
            if not text:
                raise RuntimeError("Model response was empty.")
            return text
    except urllib.error.HTTPError as err:
        details = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"OpenAI API error ({err.code}): {details}") from err
    except urllib.error.URLError as err:
        raise RuntimeError(f"Network error: {err.reason}") from err


def _fallback_chat(message: str) -> str:
    text = message.lower()
    if "使い方" in message or "help" in text:
        return (
            "使い方:\n"
            "1. 入力欄に質問を入れて送信\n"
            "2. `OPENAI_API_KEY` を環境変数に設定するとAI応答\n"
            "3. 未設定時はローカル応答で動作"
        )
    if "python" in text:
        return "Pythonの質問ですね。具体的なエラーやコードを貼ると、より正確に回答できます。"
    if "こんにちは" in message or "hello" in text:
        return "こんにちは。チャットボットの初期実装は完了しています。質問をどうぞ。"
    return f"{FALLBACK_REPLY}\n\n受け取ったメッセージ: {message}"


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")

    @app.get("/")
    def index() -> str:
        return render_template("index.html")

    @app.post("/api/chat")
    def chat() -> Any:
        data = request.get_json(silent=True) or {}
        message = str(data.get("message", "")).strip()
        history = data.get("history", [])

        if not message:
            return jsonify({"error": "message is required"}), 400
        if not isinstance(history, list):
            return jsonify({"error": "history must be a list"}), 400

        safe_history: list[dict[str, str]] = []
        for item in history[-20:]:
            if not isinstance(item, dict):
                continue
            role = str(item.get("role", "")).strip()
            content = str(item.get("content", "")).strip()
            if role in {"user", "assistant"} and content:
                safe_history.append({"role": role, "content": content[:4000]})

        try:
            reply = _call_openai([*safe_history, {"role": "user", "content": message[:4000]}])
            mode = "openai"
        except Exception as err:
            reply = _fallback_chat(message)
            mode = "fallback"
            app.logger.warning("Falling back to local reply: %s", err)

        return jsonify({"reply": reply, "mode": mode})

    return app


_load_dotenv()
app = create_app()


if __name__ == "__main__":
    host = os.getenv("APP_HOST", "127.0.0.1")
    port = int(os.getenv("APP_PORT", "5000"))
    debug = os.getenv("APP_DEBUG", "false").lower() == "true"
    app.run(host=host, port=port, debug=debug)
