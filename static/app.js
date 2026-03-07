const form = document.getElementById("chat-form");
const input = document.getElementById("message");
const sendButton = document.getElementById("send-button");
const messagesEl = document.getElementById("messages");

const history = [];

function addMessage(role, text) {
  const bubble = document.createElement("div");
  bubble.className = `message ${role}`;
  bubble.textContent = text;
  messagesEl.appendChild(bubble);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

async function sendMessage(text) {
  sendButton.disabled = true;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        history,
      }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Unknown error");
    }

    const modeLabel = data.mode === "openai" ? "AI" : "Local";
    const assistantText = `[${modeLabel}] ${data.reply}`;

    history.push({ role: "user", content: text });
    history.push({ role: "assistant", content: assistantText });
    if (history.length > 40) {
      history.splice(0, history.length - 40);
    }

    addMessage("assistant", assistantText);
  } catch (error) {
    addMessage("system", `エラー: ${error.message}`);
  } finally {
    sendButton.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) {
    return;
  }

  addMessage("user", text);
  input.value = "";
  await sendMessage(text);
});

addMessage("assistant", "[System] チャットボットが起動しました。メッセージを入力してください。");
