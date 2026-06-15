'''
Created on 24 Mar 2026

@author: andre
'''
import re
import os
from pickle import FALSE

# === CONFIG ===
CHAT_FILE = "chat.txt"
MEDIA_FOLDER = "media"
OUTPUT_FILE = "chat.html"
YOUR_NAME = "Andre"   # <-- CHANGE THIS to your name in the chat

message_pattern = re.compile(
    r"\[(\d{1,4}/\d{1,2}/\d{1,2}), (\d{1,2}:\d{1,2}:\d{1,2})\] (.*?): (.*)"
)

def parse_chat(file_path):
    messages = []
    current_msg = None

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip().replace("\u200E", "")

            image = False
            if "<attached: " in line or "image ommited" in line or "video omitted" in line:
                image = True
            match = message_pattern.match(line)
            if match:
                date_str, time_str, sender, message = match.groups()
                if not image:
                    current_msg = {
                        "datetime": f"{date_str} {time_str}",
                        "sender": sender,
                        "message": message
                    }
                    messages.append(current_msg)
                if image:
                    media = None
                    if message.startswith("<attached: "):
                        message = message.replace("<attached: ", "").replace(">", "")
                        current_msg = {
                            "datetime": f"{date_str} {time_str}",
                            "sender": sender,
                            "message": message
                        }
                        messages.append(current_msg)
                    else:
                        start = message.find("<attached: ")
                        if start >= 0:
                            media = message[start:].replace("<attached: ", "").replace(">", "")
                            message = message[0:start]
                        else:
                            media = "no_image.png"
                            message = message.replace(" image omitted", "").replace(" video omitted", "")  
                        current_msg = {
                            "datetime": f"{date_str} {time_str}",
                            "sender": sender,
                            "message": message
                        }
                        messages.append(current_msg)
                        current_msg = {
                            "datetime": f"{date_str} {time_str}",
                            "sender": sender,
                            "message": media
                        }
                        messages.append(current_msg)

    return messages


def link_media(message, index):
    media_pattern = r"(\d{1,8}-PHOTO-\d+-\d+-\d+-\d+-\d+-\d+\.\w+|\d{1,8}-VIDEO-\d+-\d+-\d+-\d+-\d+-\d+\.\w+|no_image.png)"
    matches = re.findall(media_pattern, message)

    if len(matches) > 0:
        for match in matches:
            file_path = os.path.join(MEDIA_FOLDER, match)
            if os.path.exists(file_path):
    
                if match.lower().endswith((".jpg", ".jpeg", ".png", ".gif")):
                    html_tag = f'''
                    <a href="{MEDIA_FOLDER}/{match}" target="_blank">
                        <img src="{MEDIA_FOLDER}/{match}" class="thumb">
                    </a>
                    '''
                elif match.lower().endswith((".mp4", ".mov")):
                    html_tag = f'''
                    <video controls class="thumb">
                        <source src="{MEDIA_FOLDER}/{match}">
                    </video>
                    '''
                else:
                    html_tag = f'<a href="{MEDIA_FOLDER}/{match}">{match}</a>'
    
                message = message.replace(match, html_tag)
    else:
        ele = f"{index:08d}"
        html_tag = f'<textarea id="{ele}" rows="4" cols="50">{message}</textarea><button onclick="changeText(\'{ele}\')">Update</button>'
        message = html_tag
    return message


def generate_html(messages):

    html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>WhatsApp Chat</title>

<style>
body {{
    font-family: Arial;
    margin: 0;
    background: #111;
    color: #eee;
}}

.container {{
    max-width: 900px;
    margin: auto;
    padding: 10px;
}}

.msg {{
    max-width: 70%;
    padding: 10px;
    margin: 8px;
    border-radius: 10px;
    clear: both;
}}

.left {{
    background: #262626;
    float: left;
}}

.right {{
    background: #005c4b;
    float: right;
}}

.sender {{
    font-weight: bold;
}}

.time {{
    font-size: 0.75em;
    opacity: 0.7;
}}

.thumb {{
    max-width: 250px;
    border-radius: 6px;
    margin-top: 5px;
}}

#search {{
    width: 100%;
    padding: 10px;
    margin-bottom: 10px;
    font-size: 16px;
}}

.toggle {{
    margin-bottom: 10px;
    cursor: pointer;
}}
</style>

<script>
function searchChat() {{
    let input = document.getElementById("search").value.toLowerCase();
    let messages = document.getElementsByClassName("msg");

    for (let msg of messages) {{
        msg.style.display = msg.innerText.toLowerCase().includes(input) ? "" : "none";
    }}
}}

function toggleMode() {{
    let body = document.body;
    if (body.style.background === "white") {{
        body.style.background = "#111";
        body.style.color = "#eee";
    }} else {{
        body.style.background = "white";
        body.style.color = "black";
    }}
}}

function changeText(ele) {{
    var txtele = document.getElementById(ele);
    alert(txtele.value);
    txtele.textContent = txtele.value;
}}

</script>

</head>
<body>

<div class="container">

<input type="text" id="search" onkeyup="searchChat()" placeholder="Search messages...">
<button class="toggle" onclick="toggleMode()">Toggle Dark/Light</button>

"""

    index = 1
    for msg in messages:
        side = "right" if msg["sender"] == YOUR_NAME else "left"
        message_html = link_media(msg["message"], index)
        index += 1

        html += f"""
        <div class="msg {side}">
            <div class="sender">{msg['sender']}</div>
            <div>{message_html}</div>
            <div class="time">{msg['datetime']}</div>
        </div>
        """

    html += """
<div style="clear: both;"></div>
</div>
</body>
</html>
"""

    return html


def main():
    messages = parse_chat(CHAT_FILE)
    html_content = generate_html(messages)
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"Done! Open {OUTPUT_FILE} in your browser.")


if __name__ == "__main__":
    main()