from models.models import Student, StudentSkill, Skill, Opportunity, Application


def get_institution_analytics():
    students = Student.query.all()
    student_skills = StudentSkill.query.all()
    total_students = len(students)

    skill_totals = {}
    skill_counts = {}
    for ss in student_skills:
        skill_name = ss.skill.name
        skill_totals[skill_name] = skill_totals.get(skill_name, 0) + ss.proficiency
        skill_counts[skill_name] = skill_counts.get(skill_name, 0) + 1

    skill_labels = []
    skill_averages = []
    gap_labels = []
    gap_values = []

    for skill_name in sorted(skill_totals):
        avg_score = round(skill_totals[skill_name] / skill_counts[skill_name], 1)
        skill_labels.append(skill_name)
        skill_averages.append(avg_score)

        if avg_score < 68:
            gap_labels.append(skill_name)
            gap_values.append(avg_score)

    readiness_data = []
    for s in students:
        s_scores = [ss.proficiency for ss in s.skills]
        avg_score = sum(s_scores) / len(s_scores) if s_scores else 0
        readiness_data.append(avg_score)

    placement_ready = sum(1 for score in readiness_data if score >= 75)
    internship_ready = sum(1 for score in readiness_data if 60 <= score < 75)
    foundation_phase = sum(1 for score in readiness_data if score < 60)
    avg_skill_score = round(sum(readiness_data) / len(readiness_data), 1) if readiness_data else 0.0

    return {
        'total_students': total_students,
        'placement_ready': placement_ready,
        'internship_ready': internship_ready,
        'avg_skill_score': avg_skill_score,
        'active_internships': len(Opportunity.query.filter_by(status='Active').all()),
        'charts': {
            'skill_distribution': {
                'labels': skill_labels,
                'data': skill_averages
            },
            'top_skill_gaps': {
                'labels': gap_labels,
                'data': gap_values
            },
            'readiness_breakdown': {
                'labels': ['Placement Ready (≥75%)', 'Internship Ready (60-74%)', 'Foundation Phase (<60%)'],
                'data': [placement_ready, internship_ready, foundation_phase]
            }
        }
    }
