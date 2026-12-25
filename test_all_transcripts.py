
from pathlib import Path
from gemini_extractor import extract_action_items

data_folder = Path("data")
transcript_files = sorted(data_folder.glob("*.txt"))

print("=" * 55)
print("GEMINI - MULTIPLE TRANSCRIPT TESTING")
print("=" * 55)

print(f"\nTotal transcripts found: {len(transcript_files)}")

successful = 0
failed = 0

for file_path in transcript_files:

    print("\n" + "=" * 55)
    print("Testing:", file_path.name)
    print("=" * 55)

    try:
        transcript = file_path.read_text(encoding="utf-8")

        print("Sending transcript to Gemini...")

        results = extract_action_items(transcript)

        for number, item in enumerate(results, start=1):
            print(f"\nAction Item {number}")
            print("Owner:", item["Owner"])
            print("Task:", item["Task"])
            print("Deadline:", item["Deadline"])

        print("\nTotal action items:", len(results))
        print("Status: SUCCESS")

        successful += 1

    except Exception as error:
        print("\nStatus: FAILED")
        print("Error:", error)

        failed += 1

print("\n" + "=" * 55)
print("FINAL TEST SUMMARY")
print("=" * 55)

print("Successful transcripts:", successful)
print("Failed transcripts:", failed)
print("Total transcripts:", len(transcript_files))
