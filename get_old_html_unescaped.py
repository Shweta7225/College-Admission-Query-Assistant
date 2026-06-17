import json

transcript_path = r"C:\Users\Shweta\.gemini\antigravity\brain\56a68c44-91ec-4fc7-936e-be0785365356\.system_generated\logs\transcript.jsonl"

with open(transcript_path, "r", encoding="utf-8") as f:
    for line in f:
        try:
            step = json.loads(line)
            if step.get('step_index') == 318:
                tool_calls = step.get('tool_calls', [])
                for tc in tool_calls:
                    if tc.get('name') == 'replace_file_content':
                        args = tc.get('args', {})
                        target = args.get('TargetContent', '')
                        # Let's make sure we unescape it if it's double escaped, though it should be a normal string.
                        # If target has literal '\n' and '\"', we can decode it.
                        if '\\n' in target:
                            # It's escaped, let's decode it
                            target = target.encode('utf-8').decode('unicode_escape')
                        with open("restored_chatbot_section.html", "w", encoding="utf-8") as out:
                            out.write(target)
                        print("Saved unescaped HTML to restored_chatbot_section.html!")
                        break
        except Exception as e:
            print("Error:", e)
