flowchart TD
    A[Meeting Transcript] --> B[Streamlit Interface]
    B --> C[Gemini AI Extraction]
    C -->|Success| E[Structured Action Items]
    C -->|Failure| D[Rule-Based Fallback]
    D --> E
    E --> F[Owner, Task, Deadline]
    F --> G[CSV Export]
    ![alt text][def]

[def]: image.png