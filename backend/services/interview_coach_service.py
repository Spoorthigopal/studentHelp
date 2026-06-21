
import logging
from config.ai_clients import AIClients
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class InterviewCoachService:
    def __init__(self):
        self.openai = AIClients.get_openai()
    
    def generate_interview_questions(self, job_title, company, experience_level):
        """Generate interview questions for a specific role"""
        try:
            response = self.openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{
                    "role": "user",
                    "content": f"""Generate 10 realistic interview questions for a {experience_level} level 
{job_title} position at {company}.

Include:
- 3 technical questions
- 3 behavioral questions  
- 2 situational questions
- 2 questions about company

Return as JSON array with 'question' and 'tips' for each."""
                }],
                temperature=0.7,
                max_tokens=1500
            )
            
            content = response.choices[0].message.content
            content = content.replace('```json', '').replace('```', '')
            questions = json.loads(content)
            return questions
        except Exception as e:
            logger.error(f"Error generating questions: {e}")
            return []
    
    def evaluate_answer(self, question, user_answer, model_answer=None):
        """Evaluate user's interview answer"""
        try:
            prompt = f"""Evaluate this interview answer. Be constructive but honest.

Question: {question}

User's Answer: {user_answer}

"""
            if model_answer:
                prompt += f"Model Answer (for reference): {model_answer}\n"
            
            prompt += """Provide JSON with:
- score (0-100)
- strengths (list)
- improvements (list)
- revised_answer (better version)"""
            
            response = self.openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                max_tokens=1000
            )
            
            content = response.choices[0].message.content
            content = content.replace('```json', '').replace('```', '')
            evaluation = json.loads(content)
            return evaluation
        except Exception as e:
            logger.error(f"Error evaluating answer: {e}")
            return {}
    
    def provide_interview_tips(self, job_title, company):
        """Provide tips for a specific interview"""
        try:
            response = self.openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{
                    "role": "user",
                    "content": f"""Provide interview tips for {job_title} role at {company}.

Include:
- Company research points
- Technical preparation advice
- Behavioral prep tips
- Day-of tips
- Questions to ask interviewer
- Closing statements

Return as JSON with these sections."""
                }],
                temperature=0.6,
                max_tokens=1000
            )
            
            content = response.choices[0].message.content
            content = content.replace('```json', '').replace('```', '')
            tips = json.loads(content)
            return tips
        except Exception as e:
            logger.error(f"Error providing tips: {e}")
            return {}
    
    def conduct_mock_interview(self, job_title, experience_level):
        """Start a conversational mock interview"""
        return {
            'status': 'started',
            'job_title': job_title,
            'level': experience_level,
            'questions_asked': 0,
            'current_question': None
        }
