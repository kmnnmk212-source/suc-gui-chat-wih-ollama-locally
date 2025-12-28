import customtkinter as ctk
import requests
import threading

# إعداد المظهر العام
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class OllamaChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("💬 Ollama Chat")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)

        # حدد النموذج (يمكنك تغييره إلى "mistral", "phi3", "qwen:0.5b", إلخ)
        self.model = "deepseek-r1:1.5b"

        # إطار الدردشة (قابل للتمرير)
        self.chat_frame = ctk.CTkScrollableFrame(root)
        self.chat_frame.pack(padx=10, pady=10, fill="both", expand=True)

        # إطار الإدخال
        self.input_frame = ctk.CTkFrame(root)
        self.input_frame.pack(padx=10, pady=(0, 10), fill="x")

        self.entry = ctk.CTkEntry(self.input_frame, placeholder_text="اكتب رسالتك هنا...")
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 10), pady=10)
        self.entry.bind("<Return>", self.send_message)

        self.send_button = ctk.CTkButton(self.input_frame, text="إرسال", command=self.send_message)
        self.send_button.pack(side="right", pady=10)

        # رسالة ترحيب
        self.add_message(f"مرحبًا! أنا أتحدث مع نموذج Ollama ({self.model}). كيف يمكنني مساعدتك؟", sender="bot")

    def add_message(self, text, sender="user"):
        if sender == "user":
            label = ctk.CTkLabel(
                self.chat_frame,
                text=text,
                fg_color="#3a7ebf",
                text_color="white",
                corner_radius=8,
                justify="right"
            )
            label.pack(anchor="e", padx=5, pady=3)
        else:
            label = ctk.CTkLabel(
                self.chat_frame,
                text=text,
                fg_color="#4a4a4a",
                text_color="white",
                corner_radius=8,
                justify="left"
            )
            label.pack(anchor="w", padx=5, pady=3)

        # تمرير الشاشة لأسفل تلقائيًا
        self.root.after(10, lambda: self.chat_frame._parent_canvas.yview_moveto(1.0))

    def send_message(self, event=None):
        user_text = self.entry.get().strip()
        if not user_text:
            return

        self.entry.delete(0, "end")
        self.add_message(user_text, sender="user")

        # رسالة تحميل مؤقتة
        loading = ctk.CTkLabel(self.chat_frame, text="جاري التفكير...", text_color="gray")
        loading.pack(anchor="w", padx=5, pady=2)
        self.root.after(10, lambda: self.chat_frame._parent_canvas.yview_moveto(1.0))

        # تشغيل طلب Ollama في خيط منفصل
        threading.Thread(target=self.fetch_response, args=(user_text, loading), daemon=True).start()

    def fetch_response(self, prompt, loading_widget):
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=120
            )
            if response.status_code == 200:
                bot_reply = response.json().get("response", "عذرًا، لم أستطع الرد.")
            else:
                bot_reply = "❌ خطأ: لم يتم تلقي رد من Ollama. تأكد من أنه يعمل."
        except Exception as e:
            bot_reply = f"⚠️ خطأ في الاتصال: {str(e)}"

        # إزالة رسالة التحميل وعرض الرد
        self.root.after(0, loading_widget.destroy)
        self.root.after(0, lambda: self.add_message(bot_reply, sender="bot"))


if __name__ == "__main__":
    app = ctk.CTk()
    OllamaChatApp(app)
    app.mainloop()
