import json

transcript_path = r"C:\Users\Shweta\.gemini\antigravity\brain\56a68c44-91ec-4fc7-936e-be0785365356\.system_generated\logs\transcript.jsonl"

with open(transcript_path, "r", encoding="utf-8") as f:
    for line in f:
        try:
            step = json.loads(line)
            # Look for index.html tool calls or content
            step_str = json.dumps(step)
            if "index.html" in step_str and "replace_file_content" in step_str:
                print(f"Step Index: {step.get('step_index')}")
                print(f"Type: {step.get('type')}")
                tool_calls = step.get('tool_calls', [])
                for tc in tool_calls:
                    if tc.get('name') == 'replace_file_content':
                        args = tc.get('args', {})
                        print(f"TargetFile: {args.get('TargetFile')}")
                        print(f"TargetContent: {args.get('TargetContent')[:200]}...")
                        print(f"ReplacementContent: {args.get('ReplacementContent')[:200]}...")
                        print("="*40)
        except Exception as e:
            pass
