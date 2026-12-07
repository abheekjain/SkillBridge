from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Skill(db.Model):
    __tablename__ = 'skills'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    category = db.Column(db.String(50), default='General')

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    department = db.Column(db.String(100), default='Computer Science & Engineering')
    semester = db.Column(db.String(20), default='6th Semester')
    cgpa = db.Column(db.Float, default=8.4)
    overall_match = db.Column(db.Integer, default=82)
    profile_completion = db.Column(db.Integer, default=68)

    user = db.relationship('User', backref=db.backref('student_profile', uselist=False))
    skills = db.relationship('StudentSkill', backref='student', cascade='all, delete-orphan')
    applications = db.relationship('Application', backref='student', cascade='all, delete-orphan')

class StudentSkill(db.Model):
    __tablename__ = 'student_skills'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id'), nullable=False)
    proficiency = db.Column(db.Integer, nullable=False, default=50)

    skill = db.relationship('Skill')

class Industry(db.Model):
    __tablename__ = 'industries'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    company_name = db.Column(db.String(120), nullable=False)
    industry_type = db.Column(db.String(80), default='Information Technology')
    location = db.Column(db.String(100), default='Bengaluru')

    user = db.relationship('User', backref=db.backref('industry_profile', uselist=False))
    opportunities = db.relationship('Opportunity', backref='industry', cascade='all, delete-orphan')

class Opportunity(db.Model):
    __tablename__ = 'opportunities'
    id = db.Column(db.Integer, primary_key=True)
    industry_id = db.Column(db.Integer, db.ForeignKey('industries.id'), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    company_name = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    opp_type = db.Column(db.String(50), default='Internship')
    description = db.Column(db.Text, nullable=True)
    duration = db.Column(db.String(50), default='3 Months')
    stipend = db.Column(db.String(50), default='₹25,000 / mo')
    status = db.Column(db.String(20), default='Active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    required_skills = db.relationship('OpportunitySkill', backref='opportunity', cascade='all, delete-orphan')
    applications = db.relationship('Application', backref='opportunity', cascade='all, delete-orphan')

class OpportunitySkill(db.Model):
    __tablename__ = 'opportunity_skills'
    id = db.Column(db.Integer, primary_key=True)
    opportunity_id = db.Column(db.Integer, db.ForeignKey('opportunities.id'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id'), nullable=False)
    min_proficiency = db.Column(db.Integer, default=65)

    skill = db.relationship('Skill')

class Application(db.Model):
    __tablename__ = 'applications'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    opportunity_id = db.Column(db.Integer, db.ForeignKey('opportunities.id'), nullable=False)
    status = db.Column(db.String(30), default='Applied')
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)

class AssessmentQuestion(db.Model):
    __tablename__ = 'assessment_questions'
    id = db.Column(db.Integer, primary_key=True)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=False)
    option_d = db.Column(db.String(255), nullable=False)
    correct_option = db.Column(db.String(1), nullable=False)

    skill = db.relationship('Skill')

class LearningResource(db.Model):
    __tablename__ = 'learning_resources'
    id = db.Column(db.Integer, primary_key=True)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    platform = db.Column(db.String(100), default='SkillBridge Academy')
    duration = db.Column(db.String(50), default='4 hours')
    level = db.Column(db.String(30), default='Intermediate')
    url = db.Column(db.String(255), default='#')

    skill = db.relationship('Skill')
