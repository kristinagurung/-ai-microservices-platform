from backend.utils.llm_utils import llm_manager
from backend.models.schemas import LearningPathRequest, LearningPathResponse, LearningStep
import logging
import json
import re
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class LearningPathService:
    """Service for generating dynamic learning paths using LLM"""
    
    def __init__(self):
        self.skill_level_weights = {
            'beginner': 1.0,
            'intermediate': 1.5,
            'advanced': 2.0
        }
    
    def generate_learning_path(self, request: LearningPathRequest) -> LearningPathResponse:
        """Generate a personalized learning path"""
        try:
            # Create a comprehensive prompt for learning path generation
            prompt = self._create_learning_path_prompt(request)
            
            # Generate learning path using LLM
            llm_response = llm_manager.generate_completion(prompt)
            
            # Parse the response into structured format
            learning_path = self._parse_learning_path_response(llm_response, request)
            
            return learning_path
        
        except Exception as e:
            logger.error(f"Error generating learning path: {e}")
            raise
    
    def _create_learning_path_prompt(self, request: LearningPathRequest) -> str:
        """Create a detailed prompt for learning path generation"""
        
        goals_text = ""
        if request.goals:
            goals_text = f"Specific goals: {', '.join(request.goals)}"
        
        time_text = ""
        if request.time_commitment:
            time_text = f"Time available: {request.time_commitment} hours per week"
        
        prompt = f"""
Create a comprehensive learning path for the topic: {request.topic}

Requirements:
- Skill level: {request.skill_level}
- Learning style: {request.learning_style}
{time_text}
{goals_text}

Please provide a structured learning path in the following JSON format:

{{
  "topic": "{request.topic}",
  "total_duration": "estimated total time",
  "difficulty_progression": "description of how difficulty increases",
  "steps": [
    {{
      "step_number": 1,
      "title": "Step title",
      "description": "Detailed description of what to learn",
      "estimated_time": "time needed",
      "resources": ["resource1", "resource2"],
      "prerequisites": ["prerequisite1"],
      "difficulty": "beginner/intermediate/advanced"
    }}
  ],
  "additional_resources": ["bonus resource1", "bonus resource2"]
}}

Make sure the learning path is:
1. Progressive - each step builds on previous ones
2. Practical - includes hands-on activities
3. Comprehensive - covers all essential aspects
4. Realistic - time estimates are achievable
5. Personalized - adapted to the specified skill level and goals

Generate 5-8 learning steps depending on the complexity of the topic.
"""
        
        return prompt
    
    def _parse_learning_path_response(self, llm_response: str, request: LearningPathRequest) -> LearningPathResponse:
        """Parse LLM response into structured learning path"""
        try:
            # Try to extract JSON from the response
            json_match = re.search(r'\{.*\}', llm_response, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                parsed_data = json.loads(json_str)
            else:
                # Fallback: create structured response from text
                parsed_data = self._create_fallback_learning_path(llm_response, request)
            
            # Convert to LearningStep objects
            steps = []
            for step_data in parsed_data.get('steps', []):
                step = LearningStep(
                    step_number=step_data.get('step_number', len(steps) + 1),
                    title=step_data.get('title', f"Step {len(steps) + 1}"),
                    description=step_data.get('description', ''),
                    estimated_time=step_data.get('estimated_time', '1-2 hours'),
                    resources=step_data.get('resources', []),
                    prerequisites=step_data.get('prerequisites', []),
                    difficulty=step_data.get('difficulty', request.skill_level)
                )
                steps.append(step)
            
            return LearningPathResponse(
                topic=parsed_data.get('topic', request.topic),
                total_duration=parsed_data.get('total_duration', 'Variable'),
                difficulty_progression=parsed_data.get('difficulty_progression', 'Progressive increase'),
                steps=steps,
                additional_resources=parsed_data.get('additional_resources', []),
                timestamp=datetime.now()
            )
        
        except json.JSONDecodeError:
            logger.warning("Failed to parse JSON from LLM response, creating fallback")
            return self._create_fallback_learning_path(llm_response, request)
        except Exception as e:
            logger.error(f"Error parsing learning path response: {e}")
            raise
    
    def _create_fallback_learning_path(self, text_response: str, request: LearningPathRequest) -> Dict[str, Any]:
        """Create a fallback learning path when JSON parsing fails"""
        
        # Split response into sections
        lines = text_response.split('\n')
        
        # Create basic structure
        steps = []
        current_step = 1
        
        # Extract key information from text
        for i, line in enumerate(lines):
            line = line.strip()
            if line and (line.startswith(str(current_step)) or 'step' in line.lower()):
                # This looks like a step
                title = line
                description = ""
                
                # Look for description in following lines
                for j in range(i + 1, min(i + 5, len(lines))):
                    if lines[j].strip() and not lines[j].strip().startswith(str(current_step + 1)):
                        description += lines[j].strip() + " "
                    else:
                        break
                
                step = {
                    'step_number': current_step,
                    'title': title,
                    'description': description.strip(),
                    'estimated_time': '2-3 hours',
                    'resources': [f"Research {request.topic} - Step {current_step}"],
                    'prerequisites': [f"Complete Step {current_step - 1}"] if current_step > 1 else [],
                    'difficulty': request.skill_level
                }
                steps.append(step)
                current_step += 1
        
        # If no steps found, create generic ones
        if not steps:
            steps = self._create_generic_steps(request)
        
        return {
            'topic': request.topic,
            'total_duration': f"{len(steps) * 3} hours (approximate)",
            'difficulty_progression': 'Gradual increase in complexity',
            'steps': steps,
            'additional_resources': [
                f"Official {request.topic} documentation",
                f"Online courses about {request.topic}",
                f"Community forums and discussions"
            ]
        }
    
    def _create_generic_steps(self, request: LearningPathRequest) -> List[Dict[str, Any]]:
        """Create generic learning steps as ultimate fallback"""
        
        generic_steps = [
            {
                'step_number': 1,
                'title': f"Introduction to {request.topic}",
                'description': f"Learn the basics and fundamentals of {request.topic}",
                'estimated_time': '2-3 hours',
                'resources': [f"Introduction guides for {request.topic}"],
                'prerequisites': [],
                'difficulty': 'beginner'
            },
            {
                'step_number': 2,
                'title': f"Core Concepts of {request.topic}",
                'description': f"Understand the key principles and concepts in {request.topic}",
                'estimated_time': '3-4 hours',
                'resources': [f"Core concept tutorials for {request.topic}"],
                'prerequisites': ['Complete Step 1'],
                'difficulty': 'beginner'
            },
            {
                'step_number': 3,
                'title': f"Practical Application",
                'description': f"Apply {request.topic} knowledge through hands-on exercises",
                'estimated_time': '4-5 hours',
                'resources': [f"Practice exercises for {request.topic}"],
                'prerequisites': ['Complete Step 2'],
                'difficulty': 'intermediate'
            },
            {
                'step_number': 4,
                'title': f"Advanced {request.topic}",
                'description': f"Explore advanced topics and best practices in {request.topic}",
                'estimated_time': '5-6 hours',
                'resources': [f"Advanced guides for {request.topic}"],
                'prerequisites': ['Complete Step 3'],
                'difficulty': 'intermediate'
            },
            {
                'step_number': 5,
                'title': f"Real-world Projects",
                'description': f"Build real projects using {request.topic}",
                'estimated_time': '8-10 hours',
                'resources': [f"Project ideas for {request.topic}"],
                'prerequisites': ['Complete Step 4'],
                'difficulty': 'advanced'
            }
        ]
        
        # Filter steps based on skill level
        if request.skill_level == 'intermediate':
            generic_steps = generic_steps[1:]  # Skip beginner step
        elif request.skill_level == 'advanced':
            generic_steps = generic_steps[2:]  # Skip beginner and basic intermediate
        
        return generic_steps
    
    def get_learning_recommendations(self, topic: str, completed_steps: List[int]) -> Dict[str, Any]:
        """Get recommendations based on completed learning steps"""
        try:
            prompt = f"""
Based on the learning topic "{topic}" and completed steps {completed_steps}, 
provide recommendations for:

1. Next steps to take
2. Areas that might need reinforcement
3. Related topics to explore
4. Projects to work on

Please provide practical and actionable recommendations.
"""
            
            recommendations = llm_manager.generate_completion(prompt)
            
            return {
                'topic': topic,
                'completed_steps': completed_steps,
                'recommendations': recommendations.strip(),
                'timestamp': datetime.now().isoformat()
            }
        
        except Exception as e:
            logger.error(f"Error getting learning recommendations: {e}")
            raise
    
    def assess_learning_progress(self, topic: str, self_assessment: Dict[str, Any]) -> Dict[str, Any]:
        """Assess learning progress and provide feedback"""
        try:
            assessment_text = json.dumps(self_assessment, indent=2)
            
            prompt = f"""
Based on the following self-assessment for learning "{topic}":

{assessment_text}

Please provide:
1. Overall progress evaluation
2. Strengths identified
3. Areas for improvement
4. Specific next steps
5. Confidence level assessment (1-10)

Assessment:
"""
            
            assessment = llm_manager.generate_completion(prompt)
            
            return {
                'topic': topic,
                'assessment': assessment.strip(),
                'timestamp': datetime.now().isoformat()
            }
        
        except Exception as e:
            logger.error(f"Error assessing learning progress: {e}")
            raise

# Global service instance
learning_path_service = LearningPathService()