def calculate_skill_match(student, opportunity):
    student_skill_map = {ss.skill.name.lower(): ss.proficiency for ss in student.skills}
    req_skills = opportunity.required_skills
    if not req_skills:
        return {'match_percentage': 100, 'matched_skills': [], 'missing_skills': []}

    matched_skills = []
    missing_skills = []

    for req in req_skills:
        skill_name = req.skill.name
        min_prof = req.min_proficiency
        current_prof = student_skill_map.get(skill_name.lower(), 0)

        if current_prof >= min_prof:
            matched_skills.append({
                'name': skill_name,
                'student_level': current_prof,
                'required_level': min_prof
            })
        else:
            missing_skills.append({
                'name': skill_name,
                'student_level': current_prof,
                'required_level': min_prof,
                'gap': min_prof - current_prof
            })

    total_req = len(req_skills)
    match_percentage = int(round((len(matched_skills) / total_req) * 100))

    return {
        'match_percentage': match_percentage,
        'matched_skills': matched_skills,
        'missing_skills': missing_skills
    }
