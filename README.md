---
title: NetChat
emoji: 🐦
colorFrom: pink
colorTo: blue
sdk: streamlit
sdk_version: 1.65.0
python_version: 3.11
app_file: app.py
pinned: false
license: mit
preload_from_hub:
  - Qwen/Qwen2.5-1.5B-Instruct-GGUF qwen2.5-1.5b-instruct-q4_k_m.gguf 91cad51170dc346986eccefdc2dd33a9da36ead9
short_description: Chat with Website using RAG
---

<div align="center">

<img src="images/logo.svg" width="96" alt="NetChat logo">

# NetChat

**Ask questions about a web page. Get answers that show the passages they came from.**

<a href="#install"><b>Get Started</b></a>

<sub>Free · No token or account · No graphics card needed</sub>

</div>

<p align="center">
  <img src="images/screenshot.png" width="880" alt="NetChat with the Wikipedia page on the memex loaded, ready for a question">
</p>

## What It Does

Give NetChat the address of a public web page. It reads the page, and you ask questions about it in
plain English.

- **Shows its sources.** Every answer comes with the passages from the page that it was based on.
- **Sticks to the page.** The model is told to answer only from the page, and to say when the answer
  isn't there.
- **Remembers the conversation.** You can ask follow-up questions.
- **Recovers from errors.** If a request fails, your conversation is kept and you can try again.

## Install

You need Python 3.11 or newer and about 1.5 GB of free disk space. Then run:

```bash
git clone https://github.com/CaptainBlue793/NetChat.git
cd NetChat
python -m pip install -r requirements.txt
python -m streamlit run app.py          # opens NetChat at http://localhost:8501
```

The language model (1.1 GB) downloads the first time you ask a question. After that it is kept on your
computer.

## Your First Question

1. Paste an address, such as `https://en.wikipedia.org/wiki/Memex`, and click **Load webpage**.
2. Ask something, such as *"Who came up with the idea?"*
3. Open **Source passages** under the answer to check it.

## How It Works

<p align="center">
  <img src="images/diagrams/01-overview.svg" alt="How NetChat works: a public HTML page is read and cut into overlapping passages of 1,400 characters; for each question, NetChat takes the opening passage and the best two found by TF-IDF, a Qwen2.5 1.5B model running on the CPU writes the answer, and the chat page shows it with its passages">
</p>

<p align="center"><sub>🟦 you · 🟨 checks the page · 🟩 processing · 🟪 uses an AI model · 🟥 interface</sub></p>

1. **Read.** NetChat downloads the page, takes out the readable text and cuts it into passages.
2. **Search.** It takes the page's opening passage and the two others whose words best match your question.
3. **Answer.** A small language model writes the answer from those passages and your recent messages.

The model is [Qwen2.5 1.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF). It runs on the
processor of the computer NetChat runs on, so there is nothing to pay for and no usage limit.

### Built With

Python, Beautiful Soup, llama.cpp and Streamlit, with 9 tests. The tests use a stand-in for the model, so
they run in seconds:

```bash
python -m unittest -v
```

## Privacy

- Your questions and the page's text are not sent to any AI service. The model runs inside NetChat.
- NetChat doesn't save your conversation. It is gone when you close the page or load another one.

## Good To Know

- It reads one page at a time, not a whole website.
- PDFs, pages behind a login and pages that need JavaScript don't work. Pages can be up to 2 MB.
- Search is by words, not meaning, so use words that are likely to be on the page.
- The model is small, so answers can be wrong. Check them against the passages.
- On a free Hugging Face Space, answers take longer than on most computers, and one is written at a time.
- NetChat refuses private and local addresses, but this is a basic check. Don't rely on it alone if you
  host NetChat for other people.
