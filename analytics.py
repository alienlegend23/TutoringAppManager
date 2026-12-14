def calculate_student_progress(
    student: dict,
    sessions: list[dict],
    marks: list[dict],
) -> dict:
    total_sessions = len(sessions)

    total_hours = 0.0
    for session in sessions:
        total_hours += session["duration_hours"]
    total_hours = round(total_hours, 2)

    total_earnings = round(total_hours * student["hourly_rate"], 2)

    percentages = []
    for mark in marks:
        pct = (mark["score"] / mark["max_score"]) * 100
        percentages.append(pct)

    if len(percentages) == 0:
        average_percentage = None
    else:
        total_pct = 0.0
        for pct in percentages:
            total_pct += pct
        average_percentage = round(total_pct / len(percentages), 2)

    if len(percentages) < 2:
        score_trend = "insufficient data"
    else:
        change = percentages[-1] - percentages[0]
        if change > 2.0:
            score_trend = "improving"
        elif change < -2.0:
            score_trend = "declining"
        else:
            score_trend = "stable"

    return {
        "student_id": student["id"],
        "full_name": student["full_name"],
        "subject": student["subject"],
        "hourly_rate": student["hourly_rate"],
        "total_sessions": total_sessions,
        "total_hours": total_hours,
        "total_earnings": total_earnings,
        "total_assessments": len(marks),
        "average_percentage": average_percentage,
        "score_trend": score_trend,
    }




def calculate_dashboard_summary(student_progress_list: list[dict]) -> dict:
    total_students = len(student_progress_list)
    total_sessions = 0
    total_hours = 0.0
    total_earnings = 0.0

    valid_averages = []

    for progress in student_progress_list:
        total_sessions += progress["total_sessions"]
        total_hours += progress["total_hours"]
        total_earnings += progress["total_earnings"]

        if progress["average_percentage"] is not None:
            valid_averages.append(progress["average_percentage"])

    total_hours = round(total_hours, 2)
    total_earnings = round(total_earnings, 2)

    if len(valid_averages) == 0:
        overall_average_percentage = None
    else:
        total_avg = 0.0
        for avg in valid_averages:
            total_avg += avg
        overall_average_percentage = round(total_avg / len(valid_averages), 2)

    return {
        "total_students": total_students,
        "total_sessions": total_sessions,
        "total_hours": total_hours,
        "total_earnings": total_earnings,
        "overall_average_percentage": overall_average_percentage,
        "students": student_progress_list,
    }