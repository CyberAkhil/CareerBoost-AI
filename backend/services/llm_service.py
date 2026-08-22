"""
LLM Service — Calls Google Gemini API with RAG context to generate analysis.
Falls back to structured mock data if API key is missing (for development).
Uses google-genai SDK (v2.x).
"""
import os
import json
import re
from google import genai
from google.genai import types as genai_types
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

if GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here":
    _client = genai.Client(api_key=GEMINI_API_KEY)
    _USE_REAL_AI = True
    print("[OK] Gemini AI configured.")
else:
    _client = None
    _USE_REAL_AI = False
    print("[WARN] No Gemini API key found. Using structured mock AI responses.")


ANALYSIS_PROMPT = """
You are CareerBoost AI, an expert placement preparation assistant for B.Tech students.

## Company Context (Retrieved via RAG)
{company_context}

## Student Resume
{resume_text}

## Target Company
{company_name}

## Student's Detected Skills
{detected_skills}

## Task
Analyze the student's resume against the target company's requirements and generate a comprehensive placement preparation report.

Return ONLY a valid JSON object (no markdown, no explanation) with EXACTLY this structure:
{{
  "resume_score": <integer 0-100, realistic match score>,
  "matched_skills": [<list of skills from student's resume that match company requirements>],
  "missing_skills": [<list of important skills the student is missing for this company>],
  "shortlisting_probability": "<High|Medium|Low>",
  "suggestions": [<5-7 specific, actionable improvement suggestions>],
  "target_role": "<most suitable role at this company based on resume>",
  "interview_questions": [
    {{
      "question": "<question text>",
      "answer": "<detailed answer>",
      "type": "<Technical|HR|System Design|Aptitude>",
      "difficulty": "<Easy|Medium|Hard>"
    }}
  ],
  "reviews_summary": {{
    "difficulty": "<Easy|Medium|Hard>",
    "rounds": <integer>,
    "avg_duration_days": <integer>,
    "summary": "<2-3 sentence summary of the interview process at this company>",
    "key_topics": [<list of 5-7 key topics to prepare>],
    "tips": [<list of 4-5 practical tips>]
  }},
  "roadmap": [
    {{
      "week": <week number>,
      "title": "<week focus title>",
      "focus_area": "<primary focus area>",
      "tasks": [<3-5 specific daily tasks for this week>],
      "resources": [<2-3 specific resource recommendations>]
    }}
  ]
}}

Requirements:
- resume_score: Be realistic. If skills match well, score 70-90. Poor match: 30-60.
- interview_questions: Include exactly 6 questions mixing Technical, HR, System Design based on company.
- roadmap: Generate 6 weeks of structured preparation.
- Be specific to the company's actual interview style.
- matched_skills and missing_skills should total 8-15 items combined.
"""


async def generate_analysis(
    resume_text: str,
    company_name: str,
    company_context: str,
    detected_skills: list[str],
) -> dict:
    """
    Generate full placement analysis using Gemini AI + RAG context.
    Falls back to mock if no API key configured.
    """
    if _USE_REAL_AI:
        return await _call_gemini(resume_text, company_name, company_context, detected_skills)
    else:
        return _generate_mock_analysis(company_name, detected_skills)


async def _call_gemini(
    resume_text: str,
    company_name: str,
    company_context: str,
    detected_skills: list[str],
) -> dict:
    """Call Google Gemini 2.0 Flash with structured prompt using the new genai SDK."""
    prompt = ANALYSIS_PROMPT.format(
        company_context=company_context[:4000],  # Limit context size
        resume_text=resume_text[:3000],
        company_name=company_name,
        detected_skills=", ".join(detected_skills) if detected_skills else "None detected",
    )

    try:
        response = _client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
            config=genai_types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=4096,
            ),
        )
        raw = response.text.strip()

        # Strip markdown code fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        result = json.loads(raw)
        return result

    except json.JSONDecodeError as e:
        print(f"JSON parse error from Gemini: {e}")
        return _generate_mock_analysis(company_name, detected_skills)
    except Exception as e:
        print(f"Gemini API error: {e}")
        return _generate_mock_analysis(company_name, detected_skills)


def _generate_mock_analysis(company_name: str, detected_skills: list[str]) -> dict:
    """
    Generate a realistic structured mock analysis.
    Used for development/demo when no API key is available.
    """
    all_required = {
        "Google": ["Data Structures", "Algorithms", "System Design", "Python", "C++", "Distributed Systems"],
        "Microsoft": ["OOP", "C#", "Java", "System Design", "Data Structures", "Azure"],
        "Amazon": ["Data Structures", "Algorithms", "AWS", "Java", "Leadership Principles"],
        "TCS": ["Java", "C", "SQL", "OOP", "Aptitude"],
        "Infosys": ["Java", "Python", "SQL", "OOP"],
        "Wipro": ["C", "Java", "Python", "SQL", "OOP"],
        "Accenture": ["Java", "Python", "SQL", "Cloud Basics", "OOP"],
        "Deloitte": ["Python", "SQL", "Data Analysis", "Communication"],
        "Cognizant": ["Java", "C", "SQL", "OOP"],
        "Goldman Sachs": ["Data Structures", "Algorithms", "C++", "Mathematics", "Probability"],
    }
    required = all_required.get(company_name, ["Python", "Data Structures", "SQL", "OOP", "Problem Solving"])

    detected_lower = [s.lower() for s in detected_skills]
    matched = [s for s in required if s.lower() in detected_lower]
    missing = [s for s in required if s.lower() not in detected_lower]

    score = max(30, min(92, int(len(matched) / max(len(required), 1) * 100)))

    prob = "High" if score >= 75 else ("Medium" if score >= 50 else "Low")

    return {
        "resume_score": score,
        "matched_skills": matched or ["Python", "SQL"],
        "missing_skills": missing or ["System Design", "Docker"],
        "shortlisting_probability": prob,
        "target_role": f"Software Engineer at {company_name}",
        "suggestions": [
            f"Focus on mastering {'Data Structures and Algorithms' if 'Algorithms' in missing else 'System Design'}",
            f"Build a project using {missing[0] if missing else 'Docker'} to demonstrate hands-on skills",
            "Add quantifiable achievements to resume bullet points (e.g., 'improved performance by 30%')",
            "Practice 3-5 LeetCode problems daily targeting medium difficulty",
            f"Research {company_name}'s recent projects, products, and engineering blog",
            "Get your resume reviewed by seniors who have been placed at similar companies",
            "Practice mock interviews with a timer to improve articulation under pressure",
        ],
        "interview_questions": [
            {
                "question": "Explain the difference between BFS and DFS. When would you use each?",
                "answer": "BFS uses a queue, explores level by level — ideal for shortest path problems. DFS uses a stack (or recursion), goes deep — ideal for cycle detection, topological sort, and maze problems. BFS guarantees shortest path in unweighted graphs.",
                "type": "Technical",
                "difficulty": "Easy",
            },
            {
                "question": f"Design a simplified version of {company_name}'s core product.",
                "answer": "Break it down: identify core entities, define API contracts, choose appropriate data stores (relational vs NoSQL), design for scalability with load balancing and caching, address fault tolerance with replication.",
                "type": "System Design",
                "difficulty": "Hard",
            },
            {
                "question": "Implement a function to detect a cycle in a linked list.",
                "answer": "Floyd's Cycle Detection (Tortoise and Hare): Use two pointers — slow moves 1 step, fast moves 2 steps. If they meet, a cycle exists. O(n) time, O(1) space.",
                "type": "Technical",
                "difficulty": "Medium",
            },
            {
                "question": "Tell me about your most challenging technical project.",
                "answer": "STAR format: Describe the project, the technical challenge faced, your specific contribution and decision-making, and the outcome. Quantify impact. Relate it to the company's tech stack.",
                "type": "HR",
                "difficulty": "Easy",
            },
            {
                "question": "What is the time complexity of common sorting algorithms?",
                "answer": "Bubble/Selection/Insertion: O(n²) avg. Merge Sort: O(n log n) always. Quick Sort: O(n log n) avg, O(n²) worst. Heap Sort: O(n log n). Counting/Radix: O(n+k). Merge Sort is preferred for linked lists; Quick Sort for arrays.",
                "type": "Technical",
                "difficulty": "Easy",
            },
            {
                "question": f"Why do you want to work at {company_name}?",
                "answer": f"Research {company_name}'s culture, products, and impact. Align your answer with their mission. Mention specific teams or projects you're excited about. Show genuine enthusiasm and how your skills complement their needs.",
                "type": "HR",
                "difficulty": "Easy",
            },
        ],
        "reviews_summary": {
            "difficulty": "Medium",
            "rounds": 4,
            "avg_duration_days": 21,
            "summary": f"{company_name}'s campus hiring process is competitive but structured. Candidates report that preparation with LeetCode and system design resources is essential. Interviewers are approachable and focus on thought process over perfect answers.",
            "key_topics": ["Data Structures", "Algorithms", "System Design", "OOP", "Resume Projects", "Communication"],
            "tips": [
                "Think out loud during coding interviews — interviewers value your problem-solving process",
                "Prepare 3-5 projects to discuss in depth with clear impact metrics",
                f"Research {company_name}'s recent news, products, and engineering blog before interviews",
                "Practice with a timer — most online rounds are 90 minutes for 2-3 problems",
            ],
        },
        "roadmap": [
            {
                "week": 1,
                "title": "Foundation — Arrays, Strings & Basic Algorithms",
                "focus_area": "Core Data Structures",
                "tasks": [
                    "Solve 10 LeetCode Easy problems on Arrays and Strings",
                    "Review Big-O notation and time/space complexity analysis",
                    "Implement common sorting algorithms from scratch",
                    "Practice Two Pointer and Sliding Window patterns",
                ],
                "resources": [
                    "LeetCode — Arrays and Strings section",
                    "NeetCode.io — Roadmap for systematic practice",
                    "GeeksforGeeks — Sorting Algorithms",
                ],
            },
            {
                "week": 2,
                "title": "Linked Lists, Stacks & Queues",
                "focus_area": "Linear Data Structures",
                "tasks": [
                    "Implement singly and doubly linked lists from scratch",
                    "Solve 8 linked list problems (reverse, detect cycle, merge sorted)",
                    "Master stack and queue applications (balanced parentheses, BFS)",
                    "Review recursion and understand the call stack",
                ],
                "resources": [
                    "LeetCode — Linked List section",
                    "Abdul Bari — Data Structures playlist (YouTube)",
                    "Striver's SDE Sheet — Day 5-7",
                ],
            },
            {
                "week": 3,
                "title": "Trees, Graphs & BFS/DFS",
                "focus_area": "Non-Linear Data Structures",
                "tasks": [
                    "Master binary tree traversals (inorder, preorder, postorder, level-order)",
                    "Practice BST operations (insert, delete, search, validation)",
                    "Implement BFS and DFS on graphs",
                    "Solve 10 tree and graph problems on LeetCode",
                ],
                "resources": [
                    "LeetCode — Trees and Graphs sections",
                    "Striver's Tree Series (YouTube)",
                    "Visualgo.net — Tree/Graph animations",
                ],
            },
            {
                "week": 4,
                "title": "Dynamic Programming & Greedy",
                "focus_area": "Advanced Algorithms",
                "tasks": [
                    "Understand memoization vs tabulation approaches",
                    "Solve classic DP problems: Fibonacci, Knapsack, LCS, LIS",
                    "Practice Greedy problems: Activity Selection, Huffman",
                    "Aim for 2 medium DP problems per day",
                ],
                "resources": [
                    "Aditya Verma — DP Series (YouTube)",
                    "LeetCode — Dynamic Programming section",
                    "InterviewBit — DP problems",
                ],
            },
            {
                "week": 5,
                "title": f"System Design & {company_name}-Specific Prep",
                "focus_area": "System Design + Company Research",
                "tasks": [
                    "Study system design fundamentals: Load Balancing, Caching, Databases",
                    f"Research {company_name}'s tech stack, products, and engineering culture",
                    "Practice designing 2-3 common systems (URL shortener, chat app)",
                    f"Study {company_name}-specific interview questions and past experiences",
                    "Work on STAR method answers for behavioral questions",
                ],
                "resources": [
                    "Grokking System Design (Educative.io)",
                    f"{company_name} Engineering Blog",
                    "Glassdoor — Recent interview experiences",
                ],
            },
            {
                "week": 6,
                "title": "Mock Interviews & Final Polish",
                "focus_area": "Interview Readiness",
                "tasks": [
                    "Do 3 timed mock coding interviews (90 min each)",
                    "Review and improve resume with feedback from peers",
                    f"Practice {company_name}-specific behavioral questions",
                    "Solve 5 random medium LeetCode problems under time pressure",
                    "Prepare questions to ask the interviewer",
                ],
                "resources": [
                    "Pramp.com — Free peer mock interviews",
                    "Interviewing.io — Practice with engineers",
                    "LeetCode — Weekly Contest for time-pressured practice",
                ],
            },
        ],
    }
