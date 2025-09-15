"""
Learning Path Generator using AI to create personalized learning recommendations
"""
import os
import asyncio
import uuid
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
from langchain.llms import OpenAI
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

logger = logging.getLogger(__name__)

class LearningPathGenerator:
    """
    Generates personalized learning paths using AI
    """
    
    def __init__(self):
        self.llm_provider = os.getenv("LLM_PROVIDER", "openrouter")
        self.llm_model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
        self.api_key = os.getenv("LLM_API_KEY")
        self.llm = self._initialize_llm()
        self.recent_paths = []  # In-memory storage for recent paths
    
    def _initialize_llm(self):
        """Initialize LLM based on provider configuration"""
        try:
            if self.llm_provider == "openrouter":
                return ChatOpenAI(
                    model_name=self.llm_model,
                    openai_api_key=self.api_key,
                    openai_api_base="https://openrouter.ai/api/v1",
                    temperature=0.3,
                    max_tokens=2000
                )
            elif self.llm_provider == "openai":
                return ChatOpenAI(
                    model_name=self.llm_model,
                    openai_api_key=self.api_key,
                    temperature=0.3,
                    max_tokens=2000
                )
            elif self.llm_provider == "local":
                from langchain.llms import Ollama
                return Ollama(
                    model=self.llm_model,
                    temperature=0.3
                )
            else:
                return MockLearningLLM()
                
        except Exception as e:
            logger.warning(f"Failed to initialize {self.llm_provider} LLM: {e}")
            logger.info("Falling back to mock LLM for development")
            return MockLearningLLM()
    
    def _create_path_prompt(self) -> PromptTemplate:
        """Create prompt template for learning path generation"""
        template = """
You are an expert learning designer and educator. Create a comprehensive, personalized learning path for the following request:

Topic: {topic}
Current Level: {current_level}
Learning Goals: {learning_goals}
Time Commitment: {time_commitment}
Preferred Formats: {preferred_formats}
Background Knowledge: {background_knowledge}

Please create a detailed learning path with the following structure:

1. Overall learning path summary including:
   - Total estimated duration
   - Difficulty progression
   - Key learning outcomes

2. Step-by-step learning plan with 5-8 steps, each including:
   - Step number and title
   - Detailed description of what to learn
   - Estimated duration for this step
   - Difficulty level (beginner/intermediate/advanced)
   - Specific resources (books, courses, tutorials, exercises)
   - Prerequisites for this step
   - Learning outcomes for this step

3. Additional resources for further learning
4. Assessment suggestions to measure progress

Format your response as a structured learning path that progresses logically from the current level to achieve the learning goals.
Focus on practical, actionable steps with specific resource recommendations.

Learning Path:"""
        
        return PromptTemplate(
            template=template,
            input_variables=[
                "topic", "current_level", "learning_goals", 
                "time_commitment", "preferred_formats", "background_knowledge"
            ]
        )
    
    async def generate_path(
        self,
        topic: str,
        current_level: str,
        learning_goals: List[str],
        time_commitment: str = "moderate",
        preferred_formats: List[str] = None,
        background_knowledge: List[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a personalized learning path
        """
        try:
            # Prepare inputs
            preferred_formats = preferred_formats or ["text", "video", "hands-on"]
            background_knowledge = background_knowledge or []
            
            # Format inputs for prompt
            goals_str = ", ".join(learning_goals)
            formats_str = ", ".join(preferred_formats)
            background_str = ", ".join(background_knowledge) if background_knowledge else "None specified"
            
            # Generate learning path using LLM
            prompt = self._create_path_prompt()
            
            if hasattr(self.llm, 'apredict'):
                response = await self.llm.apredict(
                    prompt.format(
                        topic=topic,
                        current_level=current_level,
                        learning_goals=goals_str,
                        time_commitment=time_commitment,
                        preferred_formats=formats_str,
                        background_knowledge=background_str
                    )
                )
            else:
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: self.llm.predict(
                        prompt.format(
                            topic=topic,
                            current_level=current_level,
                            learning_goals=goals_str,
                            time_commitment=time_commitment,
                            preferred_formats=formats_str,
                            background_knowledge=background_str
                        )
                    )
                )
            
            # Parse response into structured format
            parsed_path = self._parse_learning_path_response(
                response, topic, current_level, learning_goals
            )
            
            # Store path for future reference
            self._store_path(parsed_path)
            
            return parsed_path
            
        except Exception as e:
            logger.error(f"Error generating learning path: {e}")
            # Return a fallback structured path
            return self._create_fallback_path(topic, current_level, learning_goals)
    
    async def generate_path_from_profile(
        self,
        profile: Dict[str, Any],
        preferences: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate learning path from a structured profile
        """
        try:
            # Extract information from profile
            topic = profile["topic"]
            current_level = profile["current_level"]
            learning_goals = profile["learning_goals"]
            
            # Extract optional parameters
            time_commitment = profile.get("time_commitment", "moderate")
            preferred_formats = profile.get("preferred_formats", ["text", "video"])
            background_knowledge = profile.get("background_knowledge", [])
            
            # Apply preferences
            if preferences:
                time_commitment = preferences.get("time_commitment", time_commitment)
                preferred_formats = preferences.get("preferred_formats", preferred_formats)
            
            return await self.generate_path(
                topic=topic,
                current_level=current_level,
                learning_goals=learning_goals,
                time_commitment=time_commitment,
                preferred_formats=preferred_formats,
                background_knowledge=background_knowledge
            )
            
        except Exception as e:
            logger.error(f"Error generating path from profile: {e}")
            raise
    
    def _parse_learning_path_response(
        self, 
        response: str, 
        topic: str, 
        current_level: str, 
        learning_goals: List[str]
    ) -> Dict[str, Any]:
        """
        Parse LLM response into structured learning path
        """
        try:
            # Generate unique path ID
            path_id = str(uuid.uuid4())
            
            # Extract steps from response (this is a simplified parser)
            steps = self._extract_steps_from_response(response)
            
            # Calculate total duration
            total_duration = self._calculate_total_duration(steps)
            
            # Determine difficulty progression
            difficulty_progression = self._determine_difficulty_progression(current_level, steps)
            
            # Extract additional resources
            additional_resources = self._extract_additional_resources(response)
            
            # Extract assessment suggestions
            assessments = self._extract_assessments(response)
            
            return {
                "path_id": path_id,
                "topic": topic,
                "total_duration": total_duration,
                "difficulty_progression": difficulty_progression,
                "steps": steps,
                "additional_resources": additional_resources,
                "assessment_suggestions": assessments
            }
            
        except Exception as e:
            logger.error(f"Error parsing learning path response: {e}")
            return self._create_fallback_path(topic, current_level, learning_goals)
    
    def _extract_steps_from_response(self, response: str) -> List[Dict[str, Any]]:
        """Extract learning steps from LLM response"""
        steps = []
        
        # This is a simplified parser - in production, you'd want more robust parsing
        lines = response.split('\n')
        current_step = None
        step_number = 1
        
        for line in lines:
            line = line.strip()
            
            # Look for step indicators
            if any(indicator in line.lower() for indicator in ['step', 'phase', 'module', 'week']):
                if current_step:
                    steps.append(current_step)
                
                current_step = {
                    "step_number": step_number,
                    "title": line,
                    "description": "",
                    "estimated_duration": "1-2 weeks",
                    "difficulty_level": "intermediate",
                    "resources": [],
                    "prerequisites": [],
                    "learning_outcomes": []
                }
                step_number += 1
            
            elif current_step and line:
                current_step["description"] += line + " "
        
        if current_step:
            steps.append(current_step)
        
        # If no steps were parsed, create default steps
        if not steps:
            steps = self._create_default_steps()
        
        return steps[:8]  # Limit to 8 steps
    
    def _create_default_steps(self) -> List[Dict[str, Any]]:
        """Create default learning steps when parsing fails"""
        return [
            {
                "step_number": 1,
                "title": "Foundation and Basics",
                "description": "Learn the fundamental concepts and terminology.",
                "estimated_duration": "1-2 weeks",
                "difficulty_level": "beginner",
                "resources": [{"type": "tutorial", "title": "Basic concepts tutorial"}],
                "prerequisites": [],
                "learning_outcomes": ["Understand basic concepts"]
            },
            {
                "step_number": 2,
                "title": "Core Concepts",
                "description": "Dive deeper into the main concepts and principles.",
                "estimated_duration": "2-3 weeks",
                "difficulty_level": "intermediate",
                "resources": [{"type": "course", "title": "Core concepts course"}],
                "prerequisites": ["Foundation knowledge"],
                "learning_outcomes": ["Master core concepts"]
            },
            {
                "step_number": 3,
                "title": "Practical Application",
                "description": "Apply the learned concepts through hands-on practice.",
                "estimated_duration": "2-4 weeks",
                "difficulty_level": "intermediate",
                "resources": [{"type": "project", "title": "Practical exercises"}],
                "prerequisites": ["Core concepts"],
                "learning_outcomes": ["Apply knowledge practically"]
            }
        ]
    
    def _calculate_total_duration(self, steps: List[Dict[str, Any]]) -> str:
        """Calculate total duration from steps"""
        # Simple estimation based on number of steps
        total_weeks = len(steps) * 2  # Average 2 weeks per step
        if total_weeks <= 4:
            return f"{total_weeks} weeks"
        elif total_weeks <= 12:
            return f"{total_weeks // 4} months"
        else:
            return f"{total_weeks // 12} months"
    
    def _determine_difficulty_progression(self, start_level: str, steps: List[Dict[str, Any]]) -> str:
        """Determine difficulty progression"""
        if start_level == "beginner":
            return "Beginner → Intermediate → Advanced"
        elif start_level == "intermediate":
            return "Intermediate → Advanced"
        else:
            return "Advanced → Expert"
    
    def _extract_additional_resources(self, response: str) -> List[Dict[str, str]]:
        """Extract additional resources from response"""
        return [
            {"type": "book", "title": "Recommended reading materials"},
            {"type": "community", "title": "Online forums and communities"},
            {"type": "tools", "title": "Useful tools and software"}
        ]
    
    def _extract_assessments(self, response: str) -> List[str]:
        """Extract assessment suggestions from response"""
        return [
            "Complete practical projects at each step",
            "Take quizzes to test understanding",
            "Participate in peer discussions",
            "Build a portfolio of work"
        ]
    
    def _create_fallback_path(
        self, 
        topic: str, 
        current_level: str, 
        learning_goals: List[str]
    ) -> Dict[str, Any]:
        """Create a fallback learning path when AI generation fails"""
        path_id = str(uuid.uuid4())
        
        return {
            "path_id": path_id,
            "topic": topic,
            "total_duration": "2-3 months",
            "difficulty_progression": f"{current_level.title()} → Advanced",
            "steps": self._create_default_steps(),
            "additional_resources": [
                {"type": "documentation", "title": f"Official {topic} documentation"},
                {"type": "community", "title": f"{topic} community forums"},
                {"type": "practice", "title": "Hands-on practice platforms"}
            ],
            "assessment_suggestions": [
                "Complete practical exercises",
                "Build projects using learned concepts",
                "Take knowledge assessments",
                "Seek feedback from peers or mentors"
            ]
        }
    
    def _store_path(self, path: Dict[str, Any]):
        """Store generated path for future reference"""
        path["generated_at"] = datetime.now().isoformat()
        self.recent_paths.append(path)
        
        # Keep only last 10 paths
        if len(self.recent_paths) > 10:
            self.recent_paths = self.recent_paths[-10:]
    
    async def get_recent_paths(self) -> List[Dict[str, Any]]:
        """Get recently generated paths"""
        return [
            {
                "path_id": path["path_id"],
                "topic": path["topic"],
                "generated_at": path.get("generated_at", "Unknown"),
                "step_count": len(path["steps"]),
                "total_duration": path["total_duration"]
            }
            for path in self.recent_paths
        ]
    
    async def get_supported_topics(self) -> List[str]:
        """Get list of supported learning topics"""
        return [
            "Python Programming",
            "JavaScript Development",
            "Machine Learning",
            "Data Science",
            "Web Development",
            "Mobile App Development",
            "Cloud Computing",
            "DevOps",
            "Cybersecurity",
            "Database Management",
            "Project Management",
            "Digital Marketing",
            "UI/UX Design",
            "Software Engineering",
            "AI and Deep Learning"
        ]


class MockLearningLLM:
    """Mock LLM for learning path generation development/testing"""
    
    def predict(self, prompt: str) -> str:
        # Extract topic from prompt
        topic_start = prompt.find("Topic: ") + 7
        topic_end = prompt.find("\n", topic_start)
        topic = prompt[topic_start:topic_end] if topic_end != -1 else "Programming"
        
        return f"""
Learning Path for {topic}:

Total Duration: 8-12 weeks
Difficulty Progression: Beginner → Intermediate → Advanced

Step 1: Foundation and Setup
Learn the basic concepts and set up your development environment.
Duration: 1-2 weeks
Prerequisites: None
Resources: Online tutorials, documentation

Step 2: Core Concepts
Master the fundamental principles and concepts.
Duration: 2-3 weeks
Prerequisites: Foundation knowledge
Resources: Structured courses, practice exercises

Step 3: Hands-on Practice
Apply your knowledge through practical projects.
Duration: 2-3 weeks
Prerequisites: Core concepts
Resources: Project tutorials, coding challenges

Step 4: Advanced Topics
Explore advanced features and best practices.
Duration: 3-4 weeks
Prerequisites: Practical experience
Resources: Advanced courses, real-world projects

Additional Resources:
- Official documentation
- Community forums
- Practice platforms

Assessment Suggestions:
- Complete projects at each step
- Take quizzes and assessments
- Participate in code reviews
- Build a portfolio

[MOCK LEARNING PATH - This is a development placeholder]
"""
    
    async def apredict(self, prompt: str) -> str:
        return self.predict(prompt)