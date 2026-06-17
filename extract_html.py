import json
import re

transcript_path = r"C:\Users\Shweta\.gemini\antigravity\brain\56a68c44-91ec-4fc7-936e-be0785365356\.system_generated\logs\transcript.jsonl"

with open(transcript_path, "r", encoding="utf-8") as f:
    for line in f:
        try:
            step = json.loads(line)
            step_str = json.dumps(step)
            if "index.html" in step_str and "replace_file_content" in step_str:
                tool_calls = step.get('tool_calls', [])
                for tc in tool_calls:
                    if tc.get('name') == 'replace_file_content':
                        args = tc.get('args', {})
                        target = args.get('TargetContent', '')
                        replacement = args.get('ReplacementContent', '')
                        
                        # Let's save target content to see what was deleted!
                        with open("old_chatbot.txt", "w", encoding="utf-8") as out:
                            out.write("--- DELETED CONTENT (TARGET) ---\n")
                            out.write(target)
                            out.write("\n\n--- REPLACEMENT CONTENT ---\n")
                            out.write(replacement)
                            out.write("\n")
                        print("Saved to old_chatbot.txt")
                        break
        except Exception as e:
            pass
