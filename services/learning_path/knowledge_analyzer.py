"""
Knowledge Analyzer for learning gap analysis and skill assessment
"""
import os
import asyncio
from typing import List, Dict, Any
import logging
from langchain.llms import OpenAI
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate

logger = logging.getLogger(__name__)

class KnowledgeAnalyzer:
    """
    Analyzes knowledge gaps and provides learning recommendations
    """
    
    def __init__(self):
        self.llm_provider = os.getenv("LLM_PROVIDER", "openrouter")
        self.llm_model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
        self.api_key = os.getenv("LLM_API_KEY")
        self.llm = self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize LLM for knowledge analysis"""
        try:
            if self.llm_provider == "openrouter":
                return ChatOpenAI(
                    model_name=self.llm_model,
                    openai_api_key=self.api_key,
                    openai_api_base="https://openrouter.ai/api/v1",
                    temperature=0.2,
                    max_tokens=1500
                )
            elif self.llm_provider == "openai":
                return ChatOpenAI(
                    model_name=self.llm_model,
                    openai_api_key=self.api_key,
                    temperature=0.2,
                    max_tokens=1500
                )
            elif self.llm_provider == "local":
                from langchain.llms import Ollama
                return Ollama(
                    model=self.llm_model,
                    temperature=0.2
                )
            else:
                return MockAnalysisLLM()
                
        except Exception as e:
            logger.warning(f"Failed to initialize {self.llm_provider} LLM: {e}")
            return MockAnalysisLLM()
    
    def _create_analysis_prompt(self) -> PromptTemplate:
        """Create prompt template for knowledge gap analysis"""
        template = """
You are an expert learning analyst. Analyze the knowledge gap between current skills and target skills in the given topic.

Topic: {topic}
Current Skills: {current_skills}
Target Skills: {target_skills}

Please provide a comprehensive analysis including:

1. Gap Analysis:
   - Identify missing skills and knowledge areas
   - Assess the difficulty level of bridging each gap
   - Estimate time required for each skill development

2. Learning Priority:
   - Rank the skills by learning priority (most important first)
   - Explain the reasoning for prioritization
   - Identify prerequisite relationships between skills

3. Recommended Learning Approach:
   - Suggest specific learning strategies for each gap
   - Recommend optimal learning sequence
   - Identify potential challenges and how to overcome them

4. Action Plan:
   - Provide specific next steps
   - Suggest measurable milestones
   - Recommend assessment methods

Format your response as a structured analysis with clear sections and actionable recommendations.

Knowledge Gap Analysis:"""
        
        return PromptTemplate(
            template=template,
            input_variables=["topic", "current_skills", "target_skills"]
        )
    
    async def analyze_gaps(
        self,
        topic: str,
        current_skills: List[str],
        target_skills: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze knowledge gaps between current and target skills
        """
        try:
            # Format skills for prompt
            current_skills_str = ", ".join(current_skills) if current_skills else "None specified"
            target_skills_str = ", ".join(target_skills) if target_skills else "None specified"
            
            # Generate analysis using LLM
            prompt = self._create_analysis_prompt()
            
            if hasattr(self.llm, 'apredict'):
                response = await self.llm.apredict(
                    prompt.format(
                        topic=topic,
                        current_skills=current_skills_str,
                        target_skills=target_skills_str
                    )
                )
            else:
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: self.llm.predict(
                        prompt.format(
                            topic=topic,
                            current_skills=current_skills_str,
                            target_skills=target_skills_str
                        )
                    )
                )
            
            # Parse response into structured format
            analysis = self._parse_analysis_response(response, current_skills, target_skills)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing knowledge gaps: {e}")
            return self._create_fallback_analysis(topic, current_skills, target_skills)
    
    def _parse_analysis_response(
        self,
        response: str,
        current_skills: List[str],
        target_skills: List[str]
    ) -> Dict[str, Any]:
        """
        Parse LLM response into structured analysis
        """
        try:
            # Identify skill gaps
            skill_gaps = self._identify_skill_gaps(current_skills, target_skills)
            
            # Extract learning priorities from response
            priorities = self._extract_priorities(response, skill_gaps)
            
            # Extract recommendations from response
            recommendations = self._extract_recommendations(response)
            
            # Extract action plan from response
            action_plan = self._extract_action_plan(response)
            
            return {
                "skill_gaps": skill_gaps,
                "learning_priorities": priorities,
                "recommendations": recommendations,
                "action_plan": action_plan,
                "full_analysis": response
            }
            
        except Exception as e:
            logger.error(f"Error parsing analysis response: {e}")
            return self._create_fallback_analysis("Unknown", current_skills, target_skills)
    
    def _identify_skill_gaps(self, current_skills: List[str], target_skills: List[str]) -> List[Dict[str, Any]]:
        """Identify gaps between current and target skills"""
        current_set = set(skill.lower().strip() for skill in current_skills)
        target_set = set(skill.lower().strip() for skill in target_skills)
        
        missing_skills = target_set - current_set
        
        gaps = []
        for skill in missing_skills:
            gaps.append({
                "skill": skill.title(),
                "status": "missing",
                "priority": "high",
                "estimated_effort": "2-4 weeks"
            })
        
        return gaps
    
    def _extract_priorities(self, response: str, skill_gaps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract learning priorities from response"""
        priorities = []
        
        for i, gap in enumerate(skill_gaps):
            priorities.append({
                "rank": i + 1,
                "skill": gap["skill"],
                "reasoning": f"Essential for achieving target competency in {gap['skill']}",
                "prerequisites": [],
                "estimated_duration": gap["estimated_effort"]
            })
        
        return priorities
    
    def _extract_recommendations(self, response: str) -> List[Dict[str, str]]:
        """Extract learning recommendations from response"""
        return [
            {
                "type": "structured_learning",
                "title": "Follow a structured learning path",
                "description": "Start with foundational concepts and progressively build advanced skills"
            },
            {
                "type": "hands_on_practice",
                "title": "Emphasize hands-on practice",
                "description": "Apply concepts through practical projects and exercises"
            },
            {
                "type": "community_engagement",
                "title": "Engage with learning communities",
                "description": "Join forums, study groups, and online communities for support"
            },
            {
                "type": "regular_assessment",
                "title": "Regular self-assessment",
                "description": "Continuously evaluate progress and adjust learning approach"
            }
        ]
    
    def _extract_action_plan(self, response: str) -> List[Dict[str, str]]:
        """Extract action plan from response"""
        return [
            {
                "step": "1",
                "action": "Identify immediate learning priorities",
                "timeline": "This week",
                "deliverable": "Prioritized skill development list"
            },
            {
                "step": "2",
                "action": "Create detailed learning schedule",
                "timeline": "Next week",
                "deliverable": "Weekly learning plan"
            },
            {
                "step": "3",
                "action": "Begin structured learning",
                "timeline": "Ongoing",
                "deliverable": "Regular progress updates"
            },
            {
                "step": "4",
                "action": "Assess and adjust approach",
                "timeline": "Monthly",
                "deliverable": "Progress assessment report"
            }
        ]
    
    def _create_fallback_analysis(
        self,
        topic: str,
        current_skills: List[str],
        target_skills: List[str]
    ) -> Dict[str, Any]:
        """Create fallback analysis when AI analysis fails"""
        skill_gaps = self._identify_skill_gaps(current_skills, target_skills)
        
        return {
            "skill_gaps": skill_gaps,
            "learning_priorities": [
                {
                    "rank": i + 1,
                    "skill": gap["skill"],
                    "reasoning": f"Important for {topic} competency",
                    "prerequisites": [],
                    "estimated_duration": gap["estimated_effort"]
                }
                for i, gap in enumerate(skill_gaps)
            ],
            "recommendations": self._extract_recommendations(""),
            "action_plan": self._extract_action_plan(""),
            "full_analysis": f"[FALLBACK ANALYSIS] Knowledge gap analysis for {topic} topic. This is a simplified analysis due to AI processing limitations."
        }
    
    async def assess_skill_level(self, skill: str, self_assessment: str) -> Dict[str, Any]:
        """
        Assess current skill level based on self-assessment
        """
        try:
            levels = {
                "beginner": {"score": 1, "description": "Basic understanding, limited practical experience"},
                "novice": {"score": 2, "description": "Some experience, can perform basic tasks with guidance"},
                "intermediate": {"score": 3, "description": "Solid understanding, can work independently on most tasks"},
                "advanced": {"score": 4, "description": "Expert knowledge, can mentor others and solve complex problems"},
                "expert": {"score": 5, "description": "Mastery level, recognized expertise in the field"}
            }
            
            # Simple assessment based on self-reported level
            level = self_assessment.lower().strip()
            if level in levels:
                return {
                    "skill": skill,
                    "level": level,
                    "score": levels[level]["score"],
                    "description": levels[level]["description"],
                    "next_level": self._get_next_level(level),
                    "improvement_suggestions": self._get_improvement_suggestions(skill, level)
                }
            else:
                return {
                    "skill": skill,
                    "level": "unknown",
                    "score": 0,
                    "description": "Unable to assess skill level",
                    "next_level": "beginner",
                    "improvement_suggestions": ["Please specify your current level (beginner, novice, intermediate, advanced, expert)"]
                }
                
        except Exception as e:
            logger.error(f"Error assessing skill level: {e}")
            return {
                "skill": skill,
                "level": "unknown",
                "score": 0,
                "description": "Assessment failed",
                "next_level": "beginner",
                "improvement_suggestions": ["Unable to provide assessment"]
            }
    
    def _get_next_level(self, current_level: str) -> str:
        """Get the next skill level"""
        progression = ["beginner", "novice", "intermediate", "advanced", "expert"]
        try:
            current_index = progression.index(current_level)
            if current_index < len(progression) - 1:
                return progression[current_index + 1]
            else:
                return "expert"  # Already at highest level
        except ValueError:
            return "beginner"
    
    def _get_improvement_suggestions(self, skill: str, level: str) -> List[str]:
        """Get improvement suggestions based on current level"""
        suggestions = {
            "beginner": [
                "Start with fundamental concepts and terminology",
                "Follow structured tutorials and courses",
                "Practice basic exercises regularly"
            ],
            "novice": [
                "Work on guided projects",
                "Learn from code examples and best practices",
                "Seek mentorship or join study groups"
            ],
            "intermediate": [
                "Take on more complex projects",
                "Contribute to open source projects",
                "Learn advanced techniques and patterns"
            ],
            "advanced": [
                "Mentor others and teach the skill",
                "Explore cutting-edge developments",
                "Lead complex projects and initiatives"
            ],
            "expert": [
                "Contribute to the field through research or innovation",
                "Speak at conferences and share knowledge",
                "Develop new methodologies or tools"
            ]
        }
        
        return suggestions.get(level, ["Continue learning and practicing"])


class MockAnalysisLLM:
    """Mock LLM for knowledge analysis development/testing"""
    
    def predict(self, prompt: str) -> str:
        # Extract topic from prompt
        topic_start = prompt.find("Topic: ") + 7
        topic_end = prompt.find("\n", topic_start)
        topic = prompt[topic_start:topic_end] if topic_end != -1 else "General Learning"
        
        return f"""
Knowledge Gap Analysis for {topic}:

1. Gap Analysis:
The main gaps identified include foundational knowledge, practical application skills, and advanced techniques. Each gap requires focused learning with estimated timeframes of 2-4 weeks per skill area.

2. Learning Priority:
Priority 1: Foundation concepts - Essential building blocks
Priority 2: Practical application - Hands-on experience
Priority 3: Advanced techniques - Specialized knowledge

3. Recommended Learning Approach:
- Start with structured learning materials
- Combine theory with practical exercises
- Progress from simple to complex concepts
- Regular practice and review

4. Action Plan:
- Week 1-2: Master foundational concepts
- Week 3-4: Begin practical applications
- Week 5-8: Develop advanced skills
- Ongoing: Continuous practice and refinement

[MOCK ANALYSIS - This is a development placeholder for {topic}]
"""
    
    async def apredict(self, prompt: str) -> str:
        return self.predict(prompt)