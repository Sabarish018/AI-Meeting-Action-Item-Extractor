
from pathlib import Path
from gemini_extractor import extract_action_items

print("Reading meeting transcript...")

file_path = Path("data/test_meeting_5.txt")
transcript = file_path.read_text(encoding="utf-8")

print("Sending transcript to Gemini...")
print("Please wait...\n")

try:
    results = extract_action_items(transcript)

    print("===== GEMINI ACTION ITEMS =====\n")

    for i, item in enumerate(results, 1):
        print(f"Action Item {i}")
        print("Owner:", item["Owner"])
        print("Task:", item["Task"])
        print("Deadline:", item["Deadline"])
        print("-" * 40)

    print("Total action items:", len(results))

except Exception as error:
    print("Gemini extraction failed:")
    print(error)
