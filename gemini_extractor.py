
import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.5-flash"


def extract_action_items(transcript):

    if not API_KEY:
        raise ValueError("Gemini API key not found.")

    client = genai.Client(api_key=API_KEY)

    
    prompt = f"""
You are an expert AI meeting action-item extraction assistant.

Your job is to identify EVERY individual action item from the meeting transcript.

For each action item, extract:
1. Owner
2. Task
3. Deadline

STRICT EXTRACTION RULES:

1. ATOMIC TASK EXTRACTION:
Every independently actionable task must be a separate action item.

2. SPLIT MULTIPLE ACTIONS:
If one sentence contains multiple actions joined by "and",
split them into separate action items.

Example:
"Arun will prepare the dashboard design and send it to the manager."

Correct output:
- Arun: Prepare the dashboard design.
- Arun: Send the dashboard design to the manager.

3. SAME OWNER:
If multiple tasks belong to the same person, create
separate records for each task. Never combine them.

4. DIFFERENT ACTIONS:
"Review the application security and prepare the security report"
must become two separate tasks.

5. OWNER IDENTIFICATION:
- If a person says "I will", use that speaker as owner.
- If a manager assigns a task to a named person,
  use that person's name.
- If the owner cannot be identified, use "Not specified".

6. DEADLINE:
- Convert dates to YYYY-MM-DD format.
- If a task has no deadline, use "Not specified".
- If multiple tasks share one sentence and one deadline,
  apply that deadline to both tasks.
- Never invent a deadline.

7. IGNORE:
- Meeting titles.
- Greetings and ordinary discussions.
- Simple confirmations such as "Sure, I will do it".
- Tasks that are already completed.

8. ACCURACY:
- Do not miss any genuine action item.
- Do not invent tasks or owners.
- Preserve the original meaning.
- Do not merge independent actions.

9. OUTPUT:
Return every action item separately using the required JSON schema.

MEETING TRANSCRIPT:
{transcript}
"""


    schema = {
        "type": "OBJECT",
        "properties": {
            "action_items": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "owner": {"type": "STRING"},
                        "task": {"type": "STRING"},
                        "deadline": {"type": "STRING"}
                    },
                    "required": ["owner", "task", "deadline"]
                }
            }
        },
        "required": ["action_items"]
    }

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": schema
            }
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        data = json.loads(response.text)

        results = []

        for item in data.get("action_items", []):
            task = str(item.get("task", "")).strip()

            if task:
                results.append({
                    "Owner": str(item.get("owner") or "Not specified"),
                    "Task": task,
                    "Deadline": str(
                        item.get("deadline") or "Not specified"
                    )
                })

        return results

    finally:
        client.close()
