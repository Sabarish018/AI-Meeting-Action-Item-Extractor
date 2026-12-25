
# ==========================================================
# AI MEETING ACTION-ITEM EXTRACTOR
# Version 7: Improved Owner Detection and Sentence Patterns
# ==========================================================

import re
from dateutil import parser

# TRANSCRIPT WILL BE PROVIDED BY THE STREAMLIT APP
transcript = ""

# STEP 2: DEFINE ACTION VERBS AND DATE PATTERNS

action_verbs = [
    "prepare", "complete", "finish", "create", "develop", "design",
    "send", "share", "submit", "review", "test", "check", "update",
    "finalize", "coordinate", "analyze", "analyse", "organize",
    "organise", "deliver", "implement", "document", "approve", "inspect"
]

action_forms = [
    "prepare", "prepares", "prepared", "preparing",
    "complete", "completes", "completed", "completing",
    "finish", "finishes", "finished", "finishing",
    "create", "creates", "created", "creating",
    "develop", "develops", "developed", "developing",
    "design", "designs", "designed", "designing",
    "send", "sends", "sent", "sending",
    "share", "shares", "shared", "sharing",
    "submit", "submits", "submitted", "submitting",
    "review", "reviews", "reviewed", "reviewing",
    "test", "tests", "tested", "testing",
    "check", "checks", "checked", "checking",
    "update", "updates", "updated", "updating",
    "finalize", "finalizes", "finalized", "finalizing",
    "coordinate", "coordinates", "coordinated", "coordinating",
    "analyze", "analyzes", "analyzed", "analyzing",
    "analyse", "analyses", "analysed", "analysing",
    "organize", "organizes", "organized", "organizing",
    "organise", "organises", "organised", "organising",
    "deliver", "delivers", "delivered", "delivering",
    "implement", "implements", "implemented", "implementing",
    "document", "documents", "documented", "documenting",
    "approve", "approves", "approved", "approving",
    "inspect", "inspects", "inspected", "inspecting"
]

MONTH_DATE_PATTERN = (
    r"(?:January|February|March|April|May|June|July|August|"
    r"September|October|November|December)\s+\d{1,2}"
    r"(?:,\s+\d{4})?"
)

NUMERIC_DATE_PATTERN = r"\d{1,2}[/-]\d{1,2}[/-]\d{4}"

DATE_PATTERN = r"(?:" + MONTH_DATE_PATTERN + r"|" + NUMERIC_DATE_PATTERN + r")"


# CHECK WHETHER A SENTENCE CONTAINS AN ACTION

def is_action_sentence(conversation):
    text = conversation.strip()

    special_patterns = [
        r"\bis responsible for\b",
        r"\bwill be handled by\b",
        r"\bneeds to\b",
        r"\bneed to\b",
        r"\bmust\b",
        r"\bshould\b",
        r"\bplease\b",
        r"\bwill\b"
    ]

    if any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in special_patterns
    ):
        return True

    verb_pattern = r"\b(?:" + "|".join(
        map(re.escape, action_forms)
    ) + r")\b"

    return bool(re.search(verb_pattern, text, re.IGNORECASE))

# ACTION SENTENCES WILL BE IDENTIFIED WHEN THE FUNCTION IS CALLED

# STEP 4: EXTRACT DEADLINES

def extract_deadline(sentence):
    match = re.search(DATE_PATTERN, sentence, re.IGNORECASE)

    if not match:
        return "Not specified"

    date_text = match.group()

    try:
        if re.fullmatch(NUMERIC_DATE_PATTERN, date_text):
            parsed_date = parser.parse(date_text, dayfirst=True)
        else:
            parsed_date = parser.parse(
                date_text,
                default=parser.parse("2027-01-01")
            )

        return parsed_date.strftime("%Y-%m-%d")

    except (ValueError, OverflowError):
        return "Invalid date"


# STEP 5: REMOVE DEADLINE FROM TASK TEXT

def remove_deadline(task):
    task = re.sub(
        r"\s+(?:by|before|on)\s+" + DATE_PATTERN + r".*$",
        "",
        task,
        flags=re.IGNORECASE
    )

    return task.strip(" .,")


# STEP 6: NORMALIZE TASK WORDING

def normalize_gerund_phrase(phrase):
    """Convert common gerund action phrases into clear task wording."""

    phrase = phrase.strip(" .,")

    mappings = {
        "completing": "Complete",
        "preparing": "Prepare",
        "finishing": "Finish",
        "creating": "Create",
        "developing": "Develop",
        "designing": "Design",
        "sending": "Send",
        "sharing": "Share",
        "submitting": "Submit",
        "reviewing": "Review",
        "testing": "Test",
        "checking": "Check",
        "updating": "Update",
        "finalizing": "Finalize",
        "coordinating": "Coordinate",
        "analysing": "Analyse",
        "analyzing": "Analyze",
        "organising": "Organise",
        "organizing": "Organize",
        "delivering": "Deliver",
        "implementing": "Implement",
        "documenting": "Document",
        "approving": "Approve",
        "inspecting": "Inspect"
    }

    first_word_match = re.match(r"^([A-Za-z]+)\b\s*(.*)$", phrase)

    if first_word_match:
        first_word = first_word_match.group(1).lower()
        remainder = first_word_match.group(2).strip()

        if first_word in mappings:
            return mappings[first_word] + (" " + remainder if remainder else "")

    if phrase:
        return phrase[0].upper() + phrase[1:]

    return phrase


def clean_task(task):
    task = task.strip()

    # Remove common sentence openings.
    prefixes = [
        "please ", "i will ", "i must ", "i should ",
        "we need to ", "we must ", "we should ", "also "
    ]

    changed = True
    while changed:
        changed = False
        for prefix in prefixes:
            if task.lower().startswith(prefix):
                task = task[len(prefix):].strip()
                changed = True
                break

    # Convert passive sentences into clear task wording.
    passive_pattern = (
        r"^(the\s+.+?)\s+"
        r"(?:must|should|needs to|has to)\s+be\s+"
        r"(completed|finished|prepared|submitted|reviewed|tested|"
        r"updated|finalized|created|delivered|checked|approved|shared|sent)\b"
    )

    passive_match = re.match(passive_pattern, task, re.IGNORECASE)

    if passive_match:
        task_object = passive_match.group(1).strip()
        passive_verb = passive_match.group(2).lower()
        task_object = task_object[0].lower() + task_object[1:]

        verb_mapping = {
            "completed": "Complete", "finished": "Finish",
            "prepared": "Prepare", "submitted": "Submit",
            "reviewed": "Review", "tested": "Test",
            "updated": "Update", "finalized": "Finalize",
            "created": "Create", "delivered": "Deliver",
            "checked": "Check", "approved": "Approve",
            "shared": "Share", "sent": "Send"
        }

        task = verb_mapping[passive_verb] + " " + task_object

    # Remove unnecessary trailing wording.
    task = re.sub(
        r"\s+and finish it(?:\s+by)?(?:\s+.*)?$",
        "",
        task,
        flags=re.IGNORECASE
    )

    task = task.strip(" .,")

    if task:
        task = task[0].upper() + task[1:]

    return task


# STEP 7: SPLIT MULTIPLE TASKS

def split_multiple_tasks(task):
    verb_pattern = "|".join(re.escape(verb) for verb in action_verbs)

    split_pattern = r"\s+and\s+(?=(?:" + verb_pattern + r")\b)"

    parts = re.split(split_pattern, task, flags=re.IGNORECASE)

    return [part.strip() for part in parts if part.strip()]


# STEP 8: RESOLVE SIMPLE REFERENCES SUCH AS "IT"

def get_task_object(task):
    verb_pattern = "|".join(re.escape(verb) for verb in action_verbs)

    cleaned = re.sub(
        r"^(?:" + verb_pattern + r")\s+",
        "",
        task,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(r"^(?:the|a|an)\s+", "", cleaned, flags=re.IGNORECASE)

    return cleaned.strip(" .,")


def resolve_reference(task, previous_object):
    if previous_object:
        task = re.sub(
            r"\bit\b",
            previous_object,
            task,
            flags=re.IGNORECASE
        )

    return task


# STEP 9: EXTRACT OWNER AND TASKS

def extract_tasks(sentence):
    speaker, conversation = sentence.split(":", 1)

    speaker = speaker.strip()
    task = conversation.strip()
    owner = "Not specified"

    # Extract and remove deadline before matching sentence structures.
    deadline = extract_deadline(sentence)
    task = remove_deadline(task)

    # Remove continuation phrase: "and finish it"
    task = re.sub(
         r"\s+and\s+finish it$",
         "",
         task,
         flags=re.IGNORECASE
     )

    # Pattern 1: "Rahul is responsible for completing the review."
    responsibility_match = re.match(
        r"^([A-Z][A-Za-z .'-]*?)\s+is responsible for\s+(.+)$",
        task,
        re.IGNORECASE
    )

    if responsibility_match:
        owner = responsibility_match.group(1).strip()
        task = normalize_gerund_phrase(responsibility_match.group(2))

    else:
        # Pattern 2: "The database testing will be handled by Priya."
        handled_match = re.match(
            r"^(?:the\s+)?(.+?)\s+will be handled by\s+"
            r"([A-Z][A-Za-z .'-]*?)\s*(?:$|[,.])",
            task,
            re.IGNORECASE
        )

        if handled_match:
            task_object = handled_match.group(1).strip()
            owner = handled_match.group(2).strip()

            if not task_object.lower().startswith(("the ", "a ", "an ")):
                task = "Complete the " + task_object
            else:
                task = "Complete " + task_object

        else:
            # Pattern 3: "Arun needs to submit the final report."
            needs_match = re.match(
                r"^([A-Z][A-Za-z .'-]*?)\s+needs to\s+(.+)$",
                task,
                re.IGNORECASE
            )

            if needs_match:
                owner = needs_match.group(1).strip()
                task = needs_match.group(2).strip()

            else:
                # Pattern 4: Manager directly assigns a named person.
                if speaker.lower() == "manager":
                    assigned_match = re.match(
                        r"^([A-Z][A-Za-z .'-]*?),\s*(.*)$",
                        task
                    )

                    if assigned_match:
                        owner = assigned_match.group(1).strip()
                        task = assigned_match.group(2).strip()

                else:
                    # Speaker is the owner when they explicitly commit.
                    if re.match(
                        r"^I\s+(will|must|should)\b",
                        task,
                        re.IGNORECASE
                    ):
                        owner = speaker

    # Remove commitment phrases without changing ownership.
    task = re.sub(
        r"^I\s+(?:will|must|should)\s+",
        "",
        task,
        flags=re.IGNORECASE
    )

    task = re.sub(
        r"^We\s+(?:need to|must|should)\s+",
        "",
        task,
        flags=re.IGNORECASE
    )

    # Handle team-level assignments without inventing an individual owner.
    task = re.sub(
        r"^The team\s+(?:must|should|needs to|need to)\s+",
        "",
        task,
        flags=re.IGNORECASE
    )

    task_parts = split_multiple_tasks(task)

    records = []
    previous_object = None

    for part in task_parts:
        part = resolve_reference(part, previous_object)
        cleaned_task = clean_task(part)

        if cleaned_task:
            records.append({
                "Owner": owner,
                "Task": cleaned_task,
                "Deadline": deadline
            })

            previous_object = get_task_object(part)

    return records

# REUSABLE RULE-BASED EXTRACTION FUNCTION

def extract_rule_based_action_items(transcript_text):

    action_sentences = []

    # Identify action sentences
    for line in transcript_text.splitlines():
        line = line.strip()

        if not line or ":" not in line:
            continue

        speaker, conversation = line.split(":", 1)
        speaker = speaker.strip()
        conversation = conversation.strip()

        if speaker.lower() in ["meeting title", "title"]:
            continue

        confirmation_pattern = (
            r"^(sure|okay|ok|yes|alright|all right)"
            r"\s*,?\s*i\s+will\b"
        )

        if re.match(confirmation_pattern, conversation, re.IGNORECASE):
            continue

        if is_action_sentence(conversation):
            action_sentences.append(line)

    # Extract action items
    task_records = []

    for sentence in action_sentences:
        extracted_records = extract_tasks(sentence)
        task_records.extend(extracted_records)

    # Remove exact duplicates
    unique_records = []
    seen_tasks = set()

    for record in task_records:
        duplicate_key = (
            record["Owner"].lower(),
            record["Task"].lower(),
            record["Deadline"]
        )

        if duplicate_key not in seen_tasks:
            seen_tasks.add(duplicate_key)
            unique_records.append(record)

    return unique_records