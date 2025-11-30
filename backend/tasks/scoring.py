from datetime import date
from collections import defaultdict, deque

def detect_circular_dependencies(all_tasks):
    # Build graph: task_id -> list of dependencies
    graph = {task.get("id", i+1): task.get("dependencies", []) for i, task in enumerate(all_tasks)}
    # Also build reverse for cycle detection
    visited = set()
    rec_stack = set()

    def has_cycle(node):
        visited.add(node)
        rec_stack.add(node)
        for dep in graph.get(node, []):
            if dep not in visited:
                if has_cycle(dep):
                    return True
            elif dep in rec_stack:
                return True
        rec_stack.remove(node)
        return False

    for task_id in graph:
        if task_id not in visited:
            if has_cycle(task_id):
                return True
    return False

def calculate_priority_label(score, all_scores):
    if not all_scores:
        return "Medium"
    sorted_scores = sorted(all_scores, reverse=True)
    high_threshold = sorted_scores[len(sorted_scores)//3]
    low_threshold = sorted_scores[2*len(sorted_scores)//3]
    if score >= high_threshold:
        return "High"
    elif score <= low_threshold:
        return "Low"
    else:
        return "Medium"

def smart_balance(task, all_tasks):
    today = date.today()
    due = task["due_date"]
    days_left = (due - today).days

    if days_left < 0:
        urgency = 10
    elif days_left <= 3:
        urgency = 8
    elif days_left <= 7:
        urgency = 6
    else:
        urgency = 3

    importance = task["importance"]
    effort_score = max(1, 10 - task["estimated_hours"])
    dependency_score = len(task.get("dependencies", [])) * 2

    final = (
        (0.4 * urgency)
        + (0.35 * importance)
        + (0.2 * effort_score)
        + (0.05 * dependency_score)
    )

    explanation = f"Urgency ({urgency}/10 due to {days_left} days left), Importance ({importance}/10), Effort ({effort_score}/10), Dependencies ({dependency_score}/10)."
    return round(final, 2), explanation

def fastest_wins(task, all_tasks):
    effort_score = max(1, 10 - task["estimated_hours"])
    importance = task["importance"]
    today = date.today()
    due = task["due_date"]
    days_left = (due - today).days
    urgency = 10 if days_left < 0 else max(1, 10 - days_left // 7)
    dependency_score = len(task.get("dependencies", [])) * 2

    final = (
        (0.1 * urgency)
        + (0.2 * importance)
        + (0.6 * effort_score)
        + (0.1 * dependency_score)
    )

    explanation = f"Prioritizing low effort ({effort_score}/10), with some consideration for urgency ({urgency}/10), importance ({importance}/10), and dependencies ({dependency_score}/10)."
    return round(final, 2), explanation

def high_impact(task, all_tasks):
    importance = task["importance"]
    today = date.today()
    due = task["due_date"]
    days_left = (due - today).days
    urgency = 10 if days_left < 0 else max(1, 10 - days_left // 7)
    effort_score = max(1, 10 - task["estimated_hours"])
    dependency_score = len(task.get("dependencies", [])) * 2

    final = (
        (0.1 * urgency)
        + (0.7 * importance)
        + (0.1 * effort_score)
        + (0.1 * dependency_score)
    )

    explanation = f"Prioritizing high importance ({importance}/10), with minor adjustments for urgency ({urgency}/10), effort ({effort_score}/10), and dependencies ({dependency_score}/10)."
    return round(final, 2), explanation

def deadline_driven(task, all_tasks):
    today = date.today()
    due = task["due_date"]
    days_left = (due - today).days

    if days_left < 0:
        urgency = 10
    elif days_left <= 3:
        urgency = 8
    elif days_left <= 7:
        urgency = 6
    else:
        urgency = 3

    importance = task["importance"]
    effort_score = max(1, 10 - task["estimated_hours"])
    dependency_score = len(task.get("dependencies", [])) * 2

    final = (
        (0.7 * urgency)
        + (0.1 * importance)
        + (0.1 * effort_score)
        + (0.1 * dependency_score)
    )

    explanation = f"Prioritizing deadline urgency ({urgency}/10 due to {days_left} days left), with minor consideration for importance ({importance}/10), effort ({effort_score}/10), and dependencies ({dependency_score}/10)."
    return round(final, 2), explanation

def score_task(task, all_tasks, strategy="smart"):
    if detect_circular_dependencies(all_tasks):
        raise ValueError("Circular dependencies detected in tasks.")

    strategies = {
        "smart": smart_balance,
        "fast": fastest_wins,
        "impact": high_impact,
        "deadline": deadline_driven
    }

    if strategy not in strategies:
        strategy = "smart"

    score, explanation = strategies[strategy](task, all_tasks)
    return score, explanation
