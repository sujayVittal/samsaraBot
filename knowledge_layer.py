import json
from typing import Dict, List

class KnowledgeLayer:
    """
    Instead of cramming everything into one giant prompt, we extract and store
    domain knowledge once, then reference it efficiently. This is way more scalable
    than what most companies do with their 10k+ token context windows.
    """
    
    def __init__(self):
        self.domain_knowledge = {}
        self.company_patterns = {}
        
    def extract_domain_knowledge(self, stories: List[Dict]):
        """
        Parse through customer stories once and extract reusable knowledge.
        This gets fed in during initialization, not on every query.
        """
        industries = {}
        common_challenges = set()
        roi_patterns = {}
        
        for story in stories:
            content = story.get('content', '').lower()
            company = story.get('company', '')
            
            # Build industry-specific knowledge
            for industry in ['construction', 'logistics', 'waste', 'transportation', 'food']:
                if industry in content:
                    if industry not in industries:
                        industries[industry] = {'companies': [], 'common_metrics': set()}
                    industries[industry]['companies'].append(company)
                    
            # Extract common pain points (these repeat across customers)
            pain_points = ['safety', 'efficiency', 'cost', 'compliance', 'visibility']
            for pain in pain_points:
                if pain in content:
                    common_challenges.add(pain)
                    
            # Pattern recognition for ROI discussions
            if any(word in content for word in ['reduction', 'improvement', 'savings', 'increase']):
                roi_patterns[company] = self._extract_metrics(content)
        
        self.domain_knowledge = {
            'industries': industries,
            'challenges': list(common_challenges),
            'roi_patterns': roi_patterns
        }
        
    def _extract_metrics(self, text: str) -> List[str]:
        """Pull out numbers that matter - percentages, dollar amounts, etc."""
        import re
        return re.findall(r'\d+%|\$[\d,]+(?:K|M)?|\d+x', text)
    
    def get_context_for_query(self, query: str) -> str:
        """
        Instead of sending everything, we intelligently select what's relevant.
        This is the key difference - contextual knowledge retrieval, not dump-everything.
        """
        query_lower = query.lower()
        context_parts = []
        
        # Industry-specific context
        for industry, data in self.domain_knowledge.get('industries', {}).items():
            if industry in query_lower:
                context_parts.append(
                    f"Industry context: {len(data['companies'])} {industry} customers"
                )
        
        # ROI context if asking about returns/savings
        if any(word in query_lower for word in ['roi', 'savings', 'return', 'cost']):
            roi_count = len(self.domain_knowledge.get('roi_patterns', {}))
            context_parts.append(f"ROI data available for {roi_count} customers")
        
        return " | ".join(context_parts) if context_parts else ""


class PromptSkills:
    """
    Modular prompt add-ons that can be mixed and matched.
    Think of these as plugins you enable based on the query type.
    Much cleaner than one monolithic prompt template.
    """
    
    @staticmethod
    def sales_focused():
        """When you need to emphasize business value and ROI"""
        return """Focus on quantifiable business outcomes. Highlight specific metrics, 
cost savings, and competitive advantages. Use concrete numbers."""
    
    @staticmethod
    def technical_detail():
        """For queries about implementation or features"""
        return """Provide technical specifics about implementation, integrations, 
and platform capabilities. Mention specific Samsara products when relevant."""
    
    @staticmethod
    def comparison_mode():
        """When comparing against competitors"""
        return """Draw clear comparisons. Highlight differentiators and 
specific reasons customers switched. Use before/after metrics."""
    
    @staticmethod
    def industry_specific(industry: str):
        """Tailor response to industry context"""
        return f"""Frame the answer specifically for the {industry} industry. 
Use relevant terminology and focus on challenges unique to this sector."""
    
    @staticmethod
    def executive_summary():
        """High-level overview for busy executives"""
        return """Keep it concise and high-level. Lead with the most impactful 
numbers. Avoid technical jargon."""
    
    def select_skills(self, query: str) -> List[str]:
        """
        Auto-detect which skills to apply based on query.
        This is smarter than having one-size-fits-all prompts.
        """
        query_lower = query.lower()
        skills = []
        
        if any(word in query_lower for word in ['roi', 'savings', 'cost', 'value']):
            skills.append(self.sales_focused())
            
        if any(word in query_lower for word in ['how', 'implement', 'integrate', 'feature']):
            skills.append(self.technical_detail())
            
        if any(word in query_lower for word in ['vs', 'versus', 'compared', 'switch', 'competitor']):
            skills.append(self.comparison_mode())
            
        if any(word in query_lower for word in ['quick', 'summary', 'brief', 'tldr']):
            skills.append(self.executive_summary())
        
        # Industry detection
        industries = ['construction', 'logistics', 'waste', 'transportation', 'food']
        for industry in industries:
            if industry in query_lower:
                skills.append(self.industry_specific(industry))
                break
        
        return skills


class EnhancedPromptBuilder:
    """
    Combines knowledge layer + prompt skills for efficient, targeted prompts.
    This is the architecture you were describing - way better than giant static prompts.
    """
    
    def __init__(self, knowledge_layer: KnowledgeLayer, prompt_skills: PromptSkills):
        self.knowledge = knowledge_layer
        self.skills = prompt_skills
        
    def build_prompt(self, query: str, retrieved_chunks: List[str]) -> Dict[str, str]:
        """
        Construct a lean, targeted prompt using:
        1. Relevant domain knowledge (not everything)
        2. Retrieved content (RAG)
        3. Appropriate skills (modular add-ons)
        """
        
        # Get contextual knowledge (not dumping everything)
        domain_context = self.knowledge.get_context_for_query(query)
        
        # Select relevant prompt skills
        active_skills = self.skills.select_skills(query)
        
        # Build the system prompt with active skills
        system_parts = [
            "You are a Samsara customer success expert.",
            "Use the provided context to answer questions accurately."
        ]
        
        if active_skills:
            system_parts.append("\nGuidelines:")
            system_parts.extend(active_skills)
        
        system_prompt = "\n".join(system_parts)
        
        # Build user prompt with knowledge context
        user_parts = []
        
        if domain_context:
            user_parts.append(f"Knowledge context: {domain_context}\n")
            
        user_parts.append("Customer story excerpts:")
        user_parts.append("\n\n".join(retrieved_chunks))
        user_parts.append(f"\nQuestion: {query}")
        
        user_prompt = "\n".join(user_parts)
        
        return {
            "system": system_prompt,
            "user": user_prompt
        }
