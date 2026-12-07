from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import os
from werkzeug.security import check_password_hash
from config import Config
from models.models import db, User, Student, Industry, Opportunity, Application, Skill, StudentSkill, OpportunitySkill, AssessmentQuestion, LearningResource
from services.matching import calculate_skill_match
from services.analytics import get_institution_analytics

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

@app.route('/')
def index():
    if 'role' in session:
        if session['role'] == 'student':
            return redirect(url_for('student_dashboard'))
        elif session['role'] == 'industry':
            return redirect(url_for('industry_dashboard'))
        elif session['role'] == 'institution':
            return redirect(url_for('institution_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['role'] = user.role
            session['name'] = user.name
            session['email'] = user.email

            if user.role == 'student':
                return redirect(url_for('student_dashboard'))
            elif user.role == 'industry':
                return redirect(url_for('industry_dashboard'))
            elif user.role == 'institution':
                return redirect(url_for('institution_dashboard'))
        
        return render_template('login.html', error='Invalid credentials. Use provided demo logins.')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/student/dashboard')
def student_dashboard():
    if 'role' not in session or session['role'] != 'student':
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    student = Student.query.filter_by(user_id=user.id).first()
    return render_template('student/dashboard.html', student=student, user=user)

@app.route('/api/student/dashboard-data')
def api_student_dashboard_data():
    if 'role' not in session or session['role'] != 'student':
        return jsonify({'error': 'Unauthorized'}), 401

    student = Student.query.filter_by(user_id=session['user_id']).first()
    
    skills_data = []
    gaps_data = []
    for ss in student.skills:
        skill_dict = {'name': ss.skill.name, 'score': ss.proficiency}
        skills_data.append(skill_dict)
        if ss.proficiency < 65:
            gaps_data.append(skill_dict)

    opps = Opportunity.query.filter_by(status='Active').all()
    applied_ids = {a.opportunity_id for a in student.applications}
    opportunities_data = []
    
    for opp in opps:
        match_result = calculate_skill_match(student, opp)
        opportunities_data.append({
            'id': opp.id,
            'title': opp.title,
            'company': opp.company_name,
            'location': opp.location,
            'type': opp.opp_type,
            'stipend': opp.stipend,
            'duration': opp.duration,
            'description': opp.description,
            'match_percentage': match_result['match_percentage'],
            'matched_skills': match_result['matched_skills'],
            'missing_skills': match_result['missing_skills'],
            'is_applied': opp.id in applied_ids
        })

    opportunities_data.sort(key=lambda x: x['match_percentage'], reverse=True)

    apps_data = []
    for app_item in student.applications:
        apps_data.append({
            'id': app_item.id,
            'role': app_item.opportunity.title,
            'company': app_item.opportunity.company_name,
            'status': app_item.status,
            'applied_date': app_item.applied_at.strftime('%b %d, %Y')
        })

    gap_skill_ids = [ss.skill_id for ss in student.skills if ss.proficiency < 65]
    resources = LearningResource.query.filter(LearningResource.skill_id.in_(gap_skill_ids)).all()
    if not resources:
        resources = LearningResource.query.limit(4).all()

    learning_data = [{
        'title': r.title,
        'skill': r.skill.name,
        'platform': r.platform,
        'duration': r.duration,
        'level': r.level
    } for r in resources]

    return jsonify({
        'student': {
            'name': student.user.name,
            'initials': "".join([p[0].upper() for p in student.user.name.split()[:2]]),
            'overall_match': student.overall_match,
            'profile_completion': student.profile_completion,
            'active_apps_count': len(student.applications),
            'shortlisted_count': sum(1 for a in student.applications if a.status == 'Shortlisted'),
            'skills': skills_data,
            'gaps': gaps_data
        },
        'opportunities': opportunities_data,
        'applications': apps_data,
        'learning': learning_data
    })

@app.route('/api/student/apply', methods=['POST'])
def api_student_apply():
    if 'role' not in session or session['role'] != 'student':
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json() or {}
    opp_id = data.get('opportunity_id')
    student = Student.query.filter_by(user_id=session['user_id']).first()
    if not opp_id or not Opportunity.query.get(opp_id):
        return jsonify({'success': False, 'message': 'Opportunity not found.'}), 404

    existing = Application.query.filter_by(student_id=student.id, opportunity_id=opp_id).first()
    if not existing:
        new_app = Application(student_id=student.id, opportunity_id=opp_id, status='Applied')
        db.session.add(new_app)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Application submitted successfully!'})
    return jsonify({'success': False, 'message': 'Already applied to this opportunity.'})

@app.route('/api/student/assessment-questions', methods=['GET'])
def api_assessment_questions():
    if 'role' not in session or session['role'] != 'student':
        return jsonify({'error': 'Unauthorized'}), 401
    questions = AssessmentQuestion.query.all()
    res = []
    for q in questions:
        res.append({
            'id': q.id,
            'skill': q.skill.name,
            'question': q.question_text,
            'options': {'A': q.option_a, 'B': q.option_b, 'C': q.option_c, 'D': q.option_d}
        })
    return jsonify(res)

@app.route('/api/student/submit-assessment', methods=['POST'])
def api_submit_assessment():
    if 'role' not in session or session['role'] != 'student':
        return jsonify({'error': 'Unauthorized'}), 401

    student = Student.query.filter_by(user_id=session['user_id']).first()
    answers = request.get_json().get('answers', {})

    correct_counts = {}
    total_counts = {}

    for q_id_str, user_ans in answers.items():
        q = AssessmentQuestion.query.get(int(q_id_str))
        if q:
            skill_name = q.skill.name
            total_counts[skill_name] = total_counts.get(skill_name, 0) + 1
            if user_ans.strip().upper() == q.correct_option.strip().upper():
                correct_counts[skill_name] = correct_counts.get(skill_name, 0) + 1

    for skill_name, total in total_counts.items():
        score = int((correct_counts.get(skill_name, 0) / total) * 100)
        skill_obj = Skill.query.filter_by(name=skill_name).first()
        if skill_obj:
            student_skill = StudentSkill.query.filter_by(student_id=student.id, skill_id=skill_obj.id).first()
            if student_skill:
                student_skill.proficiency = max(student_skill.proficiency, min(95, score + 20))
            else:
                student_skill = StudentSkill(student_id=student.id, skill_id=skill_obj.id, proficiency=score)
                db.session.add(student_skill)

    all_scores = [ss.proficiency for ss in student.skills]
    student.overall_match = int(sum(all_scores) / len(all_scores)) if all_scores else 80
    student.profile_completion = min(100, student.profile_completion + 15)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Skill assessment evaluated. Profile updated!'})

@app.route('/industry/dashboard')
def industry_dashboard():
    if 'role' not in session or session['role'] != 'industry':
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    industry = Industry.query.filter_by(user_id=user.id).first()
    return render_template('industry/dashboard.html', industry=industry, user=user)

@app.route('/api/industry/dashboard-data')
def api_industry_dashboard_data():
    if 'role' not in session or session['role'] != 'industry':
        return jsonify({'error': 'Unauthorized'}), 401

    industry = Industry.query.filter_by(user_id=session['user_id']).first()
    opps = Opportunity.query.filter_by(industry_id=industry.id).all()
    opp_ids = [o.id for o in opps]

    applications = Application.query.filter(Application.opportunity_id.in_(opp_ids)).all()
    total_applicants = len(applications)
    shortlisted = sum(1 for a in applications if a.status == 'Shortlisted')

    applicant_list = []
    total_match = 0
    for a in applications:
        match_data = calculate_skill_match(a.student, a.opportunity)
        total_match += match_data['match_percentage']
        applicant_list.append({
            'application_id': a.id,
            'student_name': a.student.user.name,
            'email': a.student.user.email,
            'department': a.student.department,
            'role_applied': a.opportunity.title,
            'match_percentage': match_data['match_percentage'],
            'matched_skills': [m['name'] for m in match_data['matched_skills']],
            'status': a.status,
            'applied_date': a.applied_at.strftime('%b %d')
        })

    avg_match = round(total_match / total_applicants, 1) if total_applicants > 0 else 84.0

    return jsonify({
        'company_name': industry.company_name,
        'stats': {
            'active_opportunities': len(opps),
            'total_applicants': total_applicants,
            'shortlisted_candidates': shortlisted,
            'average_match': f"{avg_match}%"
        },
        'opportunities': [{
            'id': o.id,
            'title': o.title,
            'location': o.location,
            'type': o.opp_type,
            'stipend': o.stipend,
            'applicants_count': len(o.applications),
            'status': o.status
        } for o in opps],
        'applicants': applicant_list
    })

@app.route('/api/industry/post-opportunity', methods=['POST'])
def api_industry_post_opportunity():
    if 'role' not in session or session['role'] != 'industry':
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json() or {}
    industry = Industry.query.filter_by(user_id=session['user_id']).first()

    new_opp = Opportunity(
        industry_id=industry.id,
        title=data.get('title'),
        company_name=industry.company_name,
        location=data.get('location', 'Bengaluru'),
        opp_type=data.get('type', 'Internship'),
        description=data.get('description', ''),
        duration=data.get('duration', '3 Months'),
        stipend=data.get('stipend', '₹20,000 / mo'),
        status='Active'
    )
    db.session.add(new_opp)
    db.session.flush()

    skills_csv = data.get('skills', '')
    for skill_name in [s.strip() for s in skills_csv.split(',') if s.strip()]:
        skill = Skill.query.filter(Skill.name.ilike(skill_name)).first()
        if not skill:
            skill = Skill(name=skill_name, category='Domain')
            db.session.add(skill)
            db.session.flush()
        
        opp_skill = OpportunitySkill(opportunity_id=new_opp.id, skill_id=skill.id, min_proficiency=int(data.get('min_proficiency', 65)))
        db.session.add(opp_skill)

    db.session.commit()
    return jsonify({'success': True, 'message': 'Opportunity posted successfully!'})

@app.route('/api/industry/application/<int:app_id>/status', methods=['POST'])
def api_update_app_status(app_id):
    if 'role' not in session or session['role'] != 'industry':
        return jsonify({'error': 'Unauthorized'}), 401

    new_status = request.get_json().get('status', 'Shortlisted')
    if new_status not in ('Applied', 'In review', 'Shortlisted', 'Rejected'):
        return jsonify({'error': 'Invalid status'}), 400
    industry = Industry.query.filter_by(user_id=session['user_id']).first()
    application = Application.query.get(app_id)
    if application and application.opportunity.industry_id != industry.id:
        return jsonify({'error': 'Forbidden'}), 403
    if application:
        application.status = new_status
        db.session.commit()
        return jsonify({'success': True, 'status': new_status})
    return jsonify({'error': 'Application not found'}), 404

@app.route('/institution/dashboard')
def institution_dashboard():
    if 'role' not in session or session['role'] != 'institution':
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('institution/dashboard.html', user=user)

@app.route('/api/institution/analytics')
def api_institution_analytics():
    if 'role' not in session or session['role'] != 'institution':
        return jsonify({'error': 'Unauthorized'}), 401

    analytics_data = get_institution_analytics()
    students = Student.query.all()
    roster = []
    for s in students:
        s_scores = [ss.proficiency for ss in s.skills]
        avg = round(sum(s_scores)/len(s_scores), 1) if s_scores else 0
        readiness = 'Placement Ready' if avg >= 75 else ('Internship Ready' if avg >= 60 else 'Foundation')
        roster.append({
            'id': s.id,
            'name': s.user.name,
            'department': s.department,
            'avg_score': avg,
            'cgpa': s.cgpa,
            'readiness': readiness
        })

    analytics_data['roster'] = roster
    return jsonify(analytics_data)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1', port=5000)
