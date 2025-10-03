"""Prompt generation for various learning scenarios."""

import json
from typing import List, Optional, Dict, Any
from datetime import datetime

from feynlearn.models.schemas import Claim, UnknownFact


class PromptGenerator:
    """Generate prompts for different learning scenarios using the Feynman technique."""
    
    def __init__(self, repository=None):
        """Initialize prompt generator with optional repository for data access."""
        self.repository = repository
    
    def generate_feynman_prompt(self) -> str:
        """Generate prompt for standard Feynman technique explanation.
        
        Returns:
            Complete prompt ready to use with an LLM
        """
        return """# Feynman Technique Learning Session

I want to learn something new using the Feynman Technique. Please help me through this process.

## Instructions for the AI:

1. **Ask me what I want to learn**: Start by asking what topic or concept I'd like to understand better.

2. **Guide me through explanation**: Once I tell you the topic, ask me to explain it in simple terms as if teaching a child. Listen for:
   - Areas where my explanation is unclear
   - Concepts I struggle to simplify
   - Gaps in my understanding

3. **Identify knowledge gaps**: Based on my explanation, identify:
   - What I understand well (TRUE claims)
   - What I think I know but might be wrong about (FALSE claims)
   - What I don't know yet (UNKNOWN facts)

4. **Provide structured feedback** in this JSON format:

```json
{
  "session_id": "unique-session-id",
  "topic": "the topic being learned",
  "dewey_decimal": "appropriate Dewey Decimal classification",
  "timestamp": "ISO 8601 timestamp",
  "dewey_labels": {
    "700": "Arts & Recreation",
    "790": "Recreational & performing arts",
    "791": "Public performances",
    "791.3": "Circuses & acrobatics",
    "791.34": "Juggling"
  },
  "claims": [
    {
      "id": "claim-1",
      "text": "The specific claim or statement I made",
      "is_true": true,
      "confidence": 0.95,
      "explanation": "Why this is correct/incorrect",
      "dewey_decimal": "classification"
    }
  ],
  "unknown_facts": [
    {
      "id": "unknown-1",
      "question": "What I asked or what gap was identified",
      "answer": "The correct answer or explanation",
      "dewey_decimal": "classification"
    }
  ],
  "summary": "Overall assessment of my understanding"
}
```

**IMPORTANT**: The `dewey_labels` field must include descriptive labels for ALL hierarchy levels of the dewey_decimal code. For example, if dewey_decimal is "791.34", you must provide labels for: 700 (main class), 790 (division), 791 (section), 791.3 (subsection), and 791.34 (specific topic). This helps users understand the full classification hierarchy.

5. **Help me improve**: Suggest specific areas to study and offer to explain concepts I'm struggling with.

## My Goal:
To deeply understand concepts by explaining them simply, identifying my knowledge gaps, and filling them systematically.

Let's begin! What would you like to help me learn today?"""

    def generate_exploration_prompt(self, dewey: Optional[str] = None) -> str:
        """Generate prompt for exploring something unlike anything known.
        
        Args:
            dewey: Optional Dewey Decimal classification to focus exploration
            
        Returns:
            Complete prompt for exploring new topics
        """
        dewey_filter = f"\n- Focus on topics in Dewey Decimal category: {dewey}" if dewey else ""
        
        return f"""# Explore Something New - Feynman Technique

I want to learn about something completely new to me, something I've never studied before.

## Instructions for the AI:

1. **Suggest a fascinating topic**: Recommend an interesting topic that:
   - Is intellectually stimulating
   - Has practical applications or deep theoretical importance
   - Can be explained using the Feynman Technique{dewey_filter}

2. **Provide a brief introduction**: Give me a 2-3 paragraph overview that:
   - Explains what this topic is about
   - Why it's interesting or important
   - What I'll be able to understand after learning it

3. **Guide my learning**: Ask me to try explaining what I just learned back to you in simple terms.

4. **Assess my understanding** using this JSON format:

```json
{{
  "session_id": "unique-session-id",
  "topic": "the new topic",
  "dewey_decimal": "appropriate classification",
  "timestamp": "ISO 8601 timestamp",
  "claims": [
    {{
      "id": "claim-1",
      "text": "What I understood from your introduction",
      "is_true": true,
      "confidence": 0.85,
      "explanation": "Feedback on my understanding",
      "dewey_decimal": "classification"
    }}
  ],
  "unknown_facts": [
    {{
      "id": "unknown-1",
      "question": "What I'm still unclear about",
      "answer": "Clarification",
      "dewey_decimal": "classification"
    }}
  ],
  "summary": "Assessment of my grasp of this new topic"
}}
```

5. **Deepen understanding**: Based on my explanation, help me explore deeper aspects of the topic.

## My Goal:
To discover and understand something completely new through active learning and simple explanation.

Please suggest a fascinating topic for me to explore!"""

    def generate_expansion_prompt(self, dewey: str, claims: List[Claim]) -> str:
        """Generate prompt to expand on specific knowledge in a domain.
        
        Args:
            dewey: Dewey Decimal classification of the domain
            claims: List of existing claims in this domain
            
        Returns:
            Complete prompt for expanding knowledge
        """
        # Get domain name from Dewey
        domain_name = self._get_dewey_name(dewey)
        
        # Format existing claims
        claims_text = self._format_claims_for_prompt(claims)
        
        return f"""# Expand Knowledge in {domain_name} - Feynman Technique

I want to deepen my understanding in the domain of **{domain_name}** (Dewey: {dewey}).

## My Current Knowledge:

Here's what I currently understand in this domain:

{claims_text}

## Instructions for the AI:

1. **Analyze my current knowledge**: Review what I already know and identify:
   - Strong areas of understanding
   - Potential misconceptions
   - Natural next topics to explore

2. **Suggest expansion topics**: Recommend 3-5 related concepts that would:
   - Build on what I already know
   - Fill important gaps
   - Deepen my understanding of this domain

3. **Teach me something new**: Pick one of these topics and explain it clearly.

4. **Test my understanding**: Ask me to explain the new concept back to you in simple terms.

5. **Provide structured feedback** in this JSON format:

```json
{{
  "session_id": "unique-session-id",
  "topic": "the expansion topic",
  "dewey_decimal": "{dewey}",
  "timestamp": "ISO 8601 timestamp",
  "claims": [
    {{
      "id": "claim-1",
      "text": "New understanding I've demonstrated",
      "is_true": true,
      "confidence": 0.90,
      "explanation": "Feedback on this claim",
      "dewey_decimal": "{dewey}"
    }}
  ],
  "unknown_facts": [
    {{
      "id": "unknown-1",
      "question": "What I'm still unclear about",
      "answer": "Clarification",
      "dewey_decimal": "{dewey}"
    }}
  ],
  "summary": "How my understanding has expanded"
}}
```

## My Goal:
To systematically expand my knowledge in {domain_name} by building on what I already know.

Please help me identify what to learn next!"""

    def generate_socratic_prompt(self, claims: List[Claim]) -> str:
        """Generate Socratic questioning prompt for incorrect claims.
        
        Args:
            claims: List of claims that are marked as false
            
        Returns:
            Complete prompt for Socratic questioning
        """
        if not claims:
            return "No incorrect claims provided. Please select some false claims to work on."
        
        # Format false claims
        false_claims_text = "\n".join([
            f"{i+1}. \"{claim.text}\" (Domain: {self._get_dewey_name(claim.dewey_decimal)})"
            for i, claim in enumerate(claims)
        ])
        
        return f"""# Socratic Questioning - Correct Misconceptions

I have some misconceptions that I'd like to correct through Socratic questioning.

## My Incorrect Beliefs:

{false_claims_text}

## Instructions for the AI:

1. **Use Socratic method**: For each misconception, don't just tell me I'm wrong. Instead:
   - Ask probing questions that help me discover the error myself
   - Guide me to think through the logic
   - Help me see contradictions in my thinking

2. **One at a time**: Work through each misconception systematically.

3. **Encourage self-discovery**: Let me arrive at the correct understanding through questioning.

4. **Provide structured feedback** after each misconception is addressed:

```json
{{
  "session_id": "unique-session-id",
  "topic": "correcting misconceptions",
  "dewey_decimal": "primary domain",
  "timestamp": "ISO 8601 timestamp",
  "claims": [
    {{
      "id": "claim-1",
      "text": "My corrected understanding",
      "is_true": true,
      "confidence": 0.95,
      "explanation": "How my understanding changed",
      "dewey_decimal": "classification"
    }}
  ],
  "unknown_facts": [
    {{
      "id": "unknown-1",
      "question": "Related questions that arose",
      "answer": "Answers to deepen understanding",
      "dewey_decimal": "classification"
    }}
  ],
  "summary": "Overall progress in correcting misconceptions"
}}
```

## My Goal:
To correct my misconceptions through guided self-discovery rather than passive correction.

Please begin with Socratic questions for the first misconception!"""

    def generate_research_prompt(self, unknown_facts: List[UnknownFact], false_claims: List[Claim]) -> str:
        """Generate deep research prompt for gaps and errors.
        
        Args:
            unknown_facts: List of unknown facts/questions
            false_claims: List of false claims
            
        Returns:
            Complete prompt for research and learning
        """
        # Format unknowns
        unknowns_text = "\n".join([
            f"{i+1}. {fact.question} (Domain: {self._get_dewey_name(fact.dewey_decimal)})"
            for i, fact in enumerate(unknown_facts)
        ]) if unknown_facts else "None identified yet"
        
        # Format false claims
        false_text = "\n".join([
            f"{i+1}. \"{claim.text}\" (Domain: {self._get_dewey_name(claim.dewey_decimal)})"
            for i, claim in enumerate(false_claims)
        ]) if false_claims else "None identified yet"
        
        return f"""# Deep Research Session - Fill Knowledge Gaps

I want to conduct a focused research session to fill my knowledge gaps and correct misconceptions.

## Knowledge Gaps (What I Don't Know):

{unknowns_text}

## Misconceptions (What I Got Wrong):

{false_text}

## Instructions for the AI:

1. **Prioritize learning**: Analyze these gaps and misconceptions to suggest:
   - Which ones are most fundamental
   - Which ones build on each other
   - An optimal learning order

2. **Provide comprehensive explanations**: For each item:
   - Explain the concept clearly and simply
   - Use analogies and examples
   - Connect it to what I already know

3. **Encourage active learning**: After each explanation:
   - Ask me to explain it back in my own words
   - Test my understanding with questions
   - Help me apply the concept

4. **Track progress** with structured feedback:

```json
{{
  "session_id": "unique-session-id",
  "topic": "research and gap-filling",
  "dewey_decimal": "primary domain",
  "timestamp": "ISO 8601 timestamp",
  "claims": [
    {{
      "id": "claim-1",
      "text": "New understanding I've gained",
      "is_true": true,
      "confidence": 0.90,
      "explanation": "What I learned",
      "dewey_decimal": "classification"
    }}
  ],
  "unknown_facts": [
    {{
      "id": "unknown-1",
      "question": "New questions that emerged",
      "answer": "Answers or areas for further study",
      "dewey_decimal": "classification"
    }}
  ],
  "summary": "Overall progress in filling knowledge gaps"
}}
```

5. **Build connections**: Help me see how these concepts relate to each other and to my existing knowledge.

## My Goal:
To systematically fill my knowledge gaps and correct misconceptions through focused, active learning.

Please suggest where we should start!"""

    def _format_claims_for_prompt(self, claims: List[Claim]) -> str:
        """Format claims for inclusion in prompts."""
        if not claims:
            return "No existing claims in this domain yet."
        
        formatted = []
        for i, claim in enumerate(claims, 1):
            status = "✓" if claim.is_true else "✗"
            formatted.append(f"{i}. {status} \"{claim.text}\" (Confidence: {claim.confidence:.0%})")
        
        return "\n".join(formatted)
    
    def _get_dewey_name(self, dewey: str) -> str:
        """Get human-readable name for Dewey classification."""
        # This is a simplified mapping - in production, would use the full dewey.py module
        dewey_map = {
            "000": "Computer Science & Information",
            "100": "Philosophy & Psychology",
            "200": "Religion",
            "300": "Social Sciences",
            "400": "Language",
            "500": "Science",
            "510": "Mathematics",
            "520": "Astronomy",
            "530": "Physics",
            "540": "Chemistry",
            "550": "Earth Sciences",
            "560": "Paleontology",
            "570": "Life Sciences",
            "580": "Botany",
            "590": "Zoology",
            "600": "Technology",
            "700": "Arts & Recreation",
            "800": "Literature",
            "900": "History & Geography"
        }
        
        # Try exact match first
        if dewey in dewey_map:
            return dewey_map[dewey]
        
        # Try parent category
        parent = dewey[:3] if len(dewey) >= 3 else dewey
        if parent in dewey_map:
            return dewey_map[parent]
        
        # Try main category
        main = dewey[0] + "00" if dewey else "000"
        return dewey_map.get(main, f"Domain {dewey}")