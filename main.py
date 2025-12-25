import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from openai import OpenAI

app = FastAPI()

# --- API KEY SETTING ---
# এখানে আপনার OpenAI API Key বসান।
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY_HERE" 
client = OpenAI(api_key=OPENAI_API_KEY)

# ক্লায়েন্টের তথ্য (Knowledge Base)
SHOP_DATA = """
নাম: লুমিক্স ইলেকট্রনিক্স (Lumix Electronics)
বিবরণ: এটি একটি প্রিমিয়াম টেক শপ যা স্মার্ট গ্যাজেট এবং হোম অটোমেশন নিয়ে কাজ করে।

পণ্যের তালিকা:
- স্মার্ট লাইট: ১২০০ টাকা (২ বছর ওয়ারেন্টি)
- রোবট ভ্যাকুয়াম: ১৫,৫০০ টাকা
- সিকিউরিটি ক্যামেরা: ৩,৫০০ টাকা (নাইট ভিশনসহ)

ডেলিভারি তথ্য:
- ঢাকার ভেতরে ডেলিভারি চার্জ ৬০ টাকা, ঢাকার বাইরে ১৫০ টাকা।
"""

def get_ai_response(user_input):
    try:
        # যদি এপিআই কি বসানো না থাকে
        if "YOUR_OPENAI_API_KEY" in OPENAI_API_KEY:
            return "সিস্টেম কনফিগারেশন এরর: দয়া করে আপনার OpenAI API Key সেট করুন।"

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": f"তুমি 'লুমিক্স ইলেকট্রনিক্স' এর একজন দক্ষ কাস্টমার সাপোর্ট। এই তথ্যের ভিত্তিতে উত্তর দাও: {SHOP_DATA}"},
                {"role": "user", "content": user_input}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return "দুঃখিত, আমি এই মুহূর্তে কানেক্ট হতে পারছি না। এপিআই কি অথবা ব্যালেন্স চেক করুন।"

@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <html lang="bn">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Lumix Support AI | Portfolio Demo</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <style>
            body { background: #0f172a; min-height: 100vh; font-family: 'Inter', sans-serif; }
            .glass { background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(12px); border: 1px solid rgba(255, 255, 255, 0.1); }
            .chat-container { height: 450px; overflow-y: auto; scrollbar-width: none; }
            .bot-msg { background: #334155; border-radius: 0 18px 18px 18px; color: #e2e8f0; }
            .user-msg { background: linear-gradient(135deg, #2563eb, #7c3aed); border-radius: 18px 0 18px 18px; color: white; }
        </style>
    </head>
    <body class="flex items-center justify-center p-4">
        <div class="w-full max-w-xl glass rounded-[2.5rem] overflow-hidden shadow-2xl flex flex-col">
            <div class="p-6 bg-white/5 border-b border-white/10 flex items-center gap-4">
                <div class="w-12 h-12 bg-blue-600 rounded-2xl flex items-center justify-center shadow-lg"><i class="fas fa-robot text-white text-xl"></i></div>
                <div><h1 class="text-white font-bold text-lg">Lumix AI Assistant</h1><p class="text-blue-400 text-xs uppercase tracking-widest">Enterprise Edition</p></div>
            </div>

            <div id="chat-box" class="chat-container p-6 space-y-5">
                <div class="bot-msg p-4 text-sm max-w-[85%]">আসসালামু আলাইকুম! আমি লুমিক্স ইলেকট্রনিক্সের এআই সাপোর্ট। প্রজেক্ট ডেমো দেখার জন্য আপনার API Key বসিয়ে রান করুন।</div>
            </div>

            <div class="p-6 bg-slate-900/50 flex gap-2">
                <input type="text" id="userInput" class="flex-1 bg-slate-800 border border-white/5 rounded-2xl p-4 text-white focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="আপনার প্রশ্নটি লিখুন...">
                <button onclick="send()" class="bg-blue-600 px-6 rounded-xl text-white shadow-lg active:scale-95 transition-all"><i class="fas fa-paper-plane"></i></button>
            </div>
        </div>

        <script>
            async function send() {
                const input = document.getElementById('userInput');
                const box = document.getElementById('chat-box');
                const text = input.value.trim();
                if(!text) return;

                box.innerHTML += `<div class="flex justify-end"><div class="user-msg p-4 text-sm max-w-[85%]">${text}</div></div>`;
                input.value = '';
                box.scrollTop = box.scrollHeight;

                try {
                    const res = await fetch(`/chat?q=${encodeURIComponent(text)}`);
                    const data = await res.text();
                    box.innerHTML += `<div class="flex justify-start"><div class="bot-msg p-4 text-sm max-w-[85%]">${data}</div></div>`;
                    box.scrollTop = box.scrollHeight;
                } catch(e) { console.error(e); }
            }
            document.getElementById('userInput').addEventListener('keypress', (e) => { if(e.key === 'Enter') send(); });
        </script>
    </body>
    </html>
    """

@app.get("/chat")
async def chat(q: str):
    return get_ai_response(q)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)