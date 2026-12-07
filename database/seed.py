import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from werkzeug.security import generate_password_hash
from app import app
from models.models import db, User, Student, Industry, Skill, StudentSkill, Opportunity, OpportunitySkill, Application, AssessmentQuestion, LearningResource

def seed_database():
    with app.app_context():
        print("Clearing tables...")
        db.drop_all()
        db.create_all()

        print("Seeding Users...")
        u_student = User(email='student@skillbridge.demo', password=generate_password_hash('student123'), role='student', name='Riya Shah')
        u_student2 = User(email='aarav@skillbridge.demo', password=generate_password_hash('password'), role='student', name='Aarav Patel')
        u_student3 = User(email='meera@skillbridge.demo', password=generate_password_hash('password'), role='student', name='Meera Shah')
        u_student4 = User(email='dev@skillbridge.demo', password=generate_password_hash('password'), role='student', name='Dev Patel')
        u_student5 = User(email='ananya@skillbridge.demo', password=generate_password_hash('password'), role='student', name='Ananya Iyer')

        u_industry = User(email='industry@skillbridge.demo', password=generate_password_hash('industry123'), role='industry', name='Zephyr Analytics HQ')
        u_institution = User(email='institution@skillbridge.demo', password=generate_password_hash('institution123'), role='institution', name='Apex Institute of Technology')

        db.session.add_all([u_student, u_student2, u_student3, u_student4, u_student5, u_industry, u_institution])
        db.session.commit()

        s1 = Student(user_id=u_student.id, department='Computer Science & Engineering', semester='6th Semester', cgpa=8.6, overall_match=82, profile_completion=68)
        s2 = Student(user_id=u_student2.id, department='Information Technology', semester='6th Semester', cgpa=7.9, overall_match=74, profile_completion=75)
        s3 = Student(user_id=u_student3.id, department='Computer Science & Engineering', semester='8th Semester', cgpa=9.1, overall_match=89, profile_completion=90)
        s4 = Student(user_id=u_student4.id, department='Data Science', semester='6th Semester', cgpa=7.2, overall_match=62, profile_completion=60)
        s5 = Student(user_id=u_student5.id, department='Computer Science & Engineering', semester='6th Semester', cgpa=8.8, overall_match=85, profile_completion=80)
        
        ind1 = Industry(user_id=u_industry.id, company_name='Zephyr Analytics', industry_type='Analytics & Cloud', location='Bengaluru')
        db.session.add_all([s1, s2, s3, s4, s5, ind1])
        db.session.commit()

        print("Seeding Skills...")
        skills_dict = {
            'Python': Skill(name='Python', category='Technical'),
            'SQL': Skill(name='SQL', category='Technical'),
            'HTML/CSS': Skill(name='HTML/CSS', category='Frontend'),
            'Excel': Skill(name='Excel', category='Analytics'),
            'Communication': Skill(name='Communication', category='Soft Skills'),
            'Data Visualization': Skill(name='Data Visualization', category='Analytics'),
            'Git': Skill(name='Git', category='Technical'),
            'React': Skill(name='React', category='Frontend'),
            'Machine Learning': Skill(name='Machine Learning', category='AI/ML'),
            'Testing': Skill(name='Testing', category='QA')
        }
        db.session.add_all(skills_dict.values())
        db.session.commit()

        print("Seeding Student Proficiencies...")
        riya_skills = [
            StudentSkill(student_id=s1.id, skill_id=skills_dict['Python'].id, proficiency=85),
            StudentSkill(student_id=s1.id, skill_id=skills_dict['SQL'].id, proficiency=72),
            StudentSkill(student_id=s1.id, skill_id=skills_dict['HTML/CSS'].id, proficiency=80),
            StudentSkill(student_id=s1.id, skill_id=skills_dict['Excel'].id, proficiency=75),
            StudentSkill(student_id=s1.id, skill_id=skills_dict['Communication'].id, proficiency=80),
            StudentSkill(student_id=s1.id, skill_id=skills_dict['Data Visualization'].id, proficiency=38),
            StudentSkill(student_id=s1.id, skill_id=skills_dict['Git'].id, proficiency=40),
        ]
        s2_skills = [
            StudentSkill(student_id=s2.id, skill_id=skills_dict['Python'].id, proficiency=60),
            StudentSkill(student_id=s2.id, skill_id=skills_dict['SQL'].id, proficiency=65),
            StudentSkill(student_id=s2.id, skill_id=skills_dict['Git'].id, proficiency=55),
            StudentSkill(student_id=s2.id, skill_id=skills_dict['Data Visualization'].id, proficiency=45)
        ]
        s3_skills = [
            StudentSkill(student_id=s3.id, skill_id=skills_dict['Python'].id, proficiency=92),
            StudentSkill(student_id=s3.id, skill_id=skills_dict['SQL'].id, proficiency=88),
            StudentSkill(student_id=s3.id, skill_id=skills_dict['Git'].id, proficiency=85),
            StudentSkill(student_id=s3.id, skill_id=skills_dict['React'].id, proficiency=78)
        ]
        s4_skills = [
            StudentSkill(student_id=s4.id, skill_id=skills_dict['Python'].id, proficiency=55),
            StudentSkill(student_id=s4.id, skill_id=skills_dict['Excel'].id, proficiency=60),
            StudentSkill(student_id=s4.id, skill_id=skills_dict['Data Visualization'].id, proficiency=40)
        ]
        s5_skills = [
            StudentSkill(student_id=s5.id, skill_id=skills_dict['Python'].id, proficiency=88),
            StudentSkill(student_id=s5.id, skill_id=skills_dict['SQL'].id, proficiency=82),
            StudentSkill(student_id=s5.id, skill_id=skills_dict['HTML/CSS'].id, proficiency=84),
            StudentSkill(student_id=s5.id, skill_id=skills_dict['Git'].id, proficiency=70)
        ]
        db.session.add_all(riya_skills + s2_skills + s3_skills + s4_skills + s5_skills)
        db.session.commit()

        print("Seeding Opportunities...")
        opp1 = Opportunity(industry_id=ind1.id, title='Data Analyst Intern', company_name='Zephyr Analytics', location='Bengaluru', opp_type='Internship', description='Analyze datasets and automate report generation using Python, SQL and Excel.', duration='6 Months', stipend='₹25,000 / mo')
        opp2 = Opportunity(industry_id=ind1.id, title='Frontend Developer — Apprentice', company_name='Nimbus Retail Tech', location='Remote', opp_type='Apprenticeship', description='Build interactive interfaces with HTML/CSS, React and version control with Git.', duration='3 Months', stipend='₹18,000 / mo')
        opp3 = Opportunity(industry_id=ind1.id, title='Business Research Intern', company_name='Ashoka Consulting Group', location='Pune', opp_type='Internship', description='Conduct secondary market research and synthesize communication memos.', duration='4 Months', stipend='₹22,000 / mo')
        opp4 = Opportunity(industry_id=ind1.id, title='QA & Testing Trainee', company_name='Vellum Software Labs', location='Hyderabad', opp_type='Internship', description='Perform automated Python test scripts and validate API response payloads.', duration='3 Months', stipend='₹15,000 / mo')
        db.session.add_all([opp1, opp2, opp3, opp4])
        db.session.commit()

        opp_skills = [
            OpportunitySkill(opportunity_id=opp1.id, skill_id=skills_dict['Python'].id, min_proficiency=70),
            OpportunitySkill(opportunity_id=opp1.id, skill_id=skills_dict['SQL'].id, min_proficiency=70),
            OpportunitySkill(opportunity_id=opp1.id, skill_id=skills_dict['Excel'].id, min_proficiency=65),

            OpportunitySkill(opportunity_id=opp2.id, skill_id=skills_dict['HTML/CSS'].id, min_proficiency=70),
            OpportunitySkill(opportunity_id=opp2.id, skill_id=skills_dict['Git'].id, min_proficiency=65),

            OpportunitySkill(opportunity_id=opp3.id, skill_id=skills_dict['Communication'].id, min_proficiency=70),
            OpportunitySkill(opportunity_id=opp3.id, skill_id=skills_dict['Excel'].id, min_proficiency=65),

            OpportunitySkill(opportunity_id=opp4.id, skill_id=skills_dict['Python'].id, min_proficiency=70),
            OpportunitySkill(opportunity_id=opp4.id, skill_id=skills_dict['Testing'].id, min_proficiency=60),
        ]
        db.session.add_all(opp_skills)
        db.session.commit()

        print("Seeding Applications...")
        app1 = Application(student_id=s1.id, opportunity_id=opp1.id, status='Shortlisted')
        app2 = Application(student_id=s1.id, opportunity_id=opp2.id, status='In review')
        app3 = Application(student_id=s2.id, opportunity_id=opp1.id, status='Applied')
        app4 = Application(student_id=s3.id, opportunity_id=opp1.id, status='Shortlisted')
        db.session.add_all([app1, app2, app3, app4])
        db.session.commit()

        print("Seeding Questions & Learning Resources...")
        q1 = AssessmentQuestion(skill_id=skills_dict['Git'].id, question_text="Which Git command creates and immediately switches to a new branch?", option_a="git branch -n <branch>", option_b="git checkout -b <branch>", option_c="git switch -create <branch>", option_d="git commit -b <branch>", correct_option="B")
        q2 = AssessmentQuestion(skill_id=skills_dict['Git'].id, question_text="What is the purpose of 'git stash'?", option_a="Permanently deletes untracked files", option_b="Pushes changes directly to remote production branch", option_c="Temporarily shelves uncommitted changes to work on another branch", option_d="Merges master into feature branch", correct_option="C")
        q3 = AssessmentQuestion(skill_id=skills_dict['Python'].id, question_text="What will list comprehension [x**2 for x in range(4)] produce?", option_a="[1, 4, 9, 16]", option_b="[0, 1, 4, 9]", option_c="[0, 2, 4, 6]", option_d="Error: Invalid Syntax", correct_option="B")
        db.session.add_all([q1, q2, q3])

        lr1 = LearningResource(skill_id=skills_dict['Git'].id, title='Git & GitHub Workflow for Engineering Teams', platform='SkillBridge Academy', duration='2.5 Hours', level='Intermediate')
        lr2 = LearningResource(skill_id=skills_dict['Data Visualization'].id, title='Interactive Data Dashboards with Python & Plotly', platform='SkillBridge Academy', duration='5 Hours', level='Advanced')
        lr3 = LearningResource(skill_id=skills_dict['Testing'].id, title='Unit Testing & Test-Driven Development with PyTest', platform='Coursera Partner', duration='4 Hours', level='Beginner')
        db.session.add_all([lr1, lr2, lr3])
        db.session.commit()

        print("Seeding completed successfully!")

if __name__ == '__main__':
    seed_database()
