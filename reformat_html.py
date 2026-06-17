import json

with open("restored_chatbot_section.html", "r", encoding="utf-8") as f:
    content = f.read().strip()

# Let's decode the JSON string if it starts with a quote and ends with a quote
if content.startswith('"') and content.endswith('"'):
    try:
        decoded = json.loads(content)
    except Exception:
        # If standard json loads fails, try eval or unicode_escape
        try:
            decoded = content.encode('utf-8').decode('unicode_escape')
        except Exception:
            decoded = content
else:
    # Try loading it as json anyway or replacing escapes
    try:
        decoded = json.loads('"' + content + '"')
    except Exception:
        decoded = content.replace('\\n', '\n').replace('\\"', '"').replace('\\\\', '\\')

with open("restored_nice.html", "w", encoding="utf-8") as out:
    out.write(decoded)

print("Nicely formatted HTML written to restored_nice.html!")
