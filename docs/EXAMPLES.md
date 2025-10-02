# FeynLearn Examples

**Last Updated:** 2025-10-02T14:19:13Z

This document contains example JSON schemas, prompts, and usage scenarios for FeynLearn.

## Example Learning Session JSON

Here's a complete example of a learning session JSON that should be output by the LLM after you explain a topic:

```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2024-01-15T14:30:00Z",
  "dewey_decimal": "531.1",
  "subject_title": "Classical Mechanics - Newton's Laws",
  "subject_hierarchy": [
    "500 Science",
    "530 Physics", 
    "531 Classical Mechanics",
    "531.1 Newton's Laws"
  ],
  "claims": [
    {
      "claim_id": "claim-001",
      "text": "Newton's first law states that objects in motion stay in motion unless acted upon by an external force",
      "is_true": true,
      "error_type": null,
      "correct_version": null,
      "reasoning_gap": null,
      "confidence": "high"
    },
    {
      "claim_id": "claim-002",
      "text": "Force equals mass times velocity, so F=mv",
      "is_true": false,
      "error_type": "factual",
      "correct_version": "Force equals mass times acceleration (F=ma), not velocity",
      "reasoning_gap": null,
      "confidence": "medium"
    },
    {
      "claim_id": "claim-003",
      "text": "If all forces on an object are balanced, the object must be stationary",
      "is_true": false,
      "error_type": "logical",
      "correct_version": "If all forces are balanced (net force = 0), the object maintains constant velocity, which could be zero (stationary) or non-zero (moving)",
      "reasoning_gap": "Confused zero net force with zero velocity. Failed to consider that balanced forces mean zero acceleration, not zero velocity. An object moving at constant velocity has balanced forces.",
      "confidence": "low"
    },
    {
      "claim_id": "claim-004",
      "text": "Newton's third law means that if I push on a wall, the wall pushes back with equal force",
      "is_true": true,
      "error_type": null,
      "correct_version": null,
      "reasoning_gap": null,
      "confidence": "high"
    },
    {
      "claim_id": "claim-005",
      "text": "Heavier objects fall faster than lighter objects",
      "is_true": false,
      "error_type": "factual",
      "correct_version": "In a vacuum, all objects fall at the same rate regardless of mass. Air resistance causes lighter objects to fall slower in atmosphere.",
      "reasoning_gap": null,
      "confidence": "high"
    }
  ],
  "unknown_facts": [
    {
      "fact_id": "unknown-001",
      "description": "The mathematical relationship between torque and angular momentum",
      "category": "gap",
      "related_claims": ["claim-001"]
    },
    {
      "fact_id": "unknown-002", 
      "description": "How to calculate the center of mass for irregular objects",
      "category": "gap",
      "related_claims": []
    },
    {
      "fact_id": "unknown-003",
      "description": "The difference between static and kinetic friction coefficients",
      "category": "gap",
      "related_claims": []
    }
  ],
  "metadata": {
    "duration_minutes": 45,
    "llm_model": "claude-3-5-sonnet-20241022",
    "session_type": "explanation"
  }
}
```

## Example: Biology Session

```json
{
  "session_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "timestamp": "2024-02-20T10:15:00Z",
  "dewey_decimal": "571.6",
  "subject_title": "Cell Biology - Cellular Respiration",
  "subject_hierarchy": [
    "500 Science",
    "570 Biology",
    "571 Physiology",
    "571.6 Cell metabolism"
  ],
  "claims": [
    {
      "claim_id": "bio-001",
      "text": "Cellular respiration occurs in the mitochondria",
      "is_true": true,
      "error_type": null,
      "confidence": "high"
    },
    {
      "claim_id": "bio-002",
      "text": "Photosynthesis and cellular respiration are opposite processes",
      "is_true": false,
      "error_type": "logical",
      "correct_version": "While they have inverse overall equations, they are not simply opposite processes. They involve different mechanisms, occur in different organelles, and serve different purposes.",
      "reasoning_gap": "Oversimplified the relationship by focusing only on the chemical equations without considering the mechanisms and purposes",
      "confidence": "medium"
    },
    {
      "claim_id": "bio-003",
      "text": "Glycolysis produces 2 ATP molecules per glucose",
      "is_true": true,
      "error_type": null,
      "confidence": "medium"
    }
  ],
  "unknown_facts": [
    {
      "fact_id": "bio-unknown-001",
      "description": "The exact mechanism of ATP synthase and how it uses the proton gradient",
      "category": "gap",
      "related_claims": ["bio-001"]
    }
  ],
  "metadata": {
    "duration_minutes": 30,
    "llm_model": "gpt-4",
    "session_type": "explanation"
  }
}
```

## LLM Prompt Templates

### 1. Initial Explanation Session Prompt

Use this prompt when starting a Feynman Technique learning session:

```
You are a learning assistant using the Feynman Technique. I will explain a topic to you as if you know nothing about it. Your job is to:

1. Listen carefully to my explanation
2. Identify specific claims I make about the topic
3. Determine if each claim is true, false, or uncertain
4. For false claims, classify them as:
   - "factual" - I stated incorrect information or facts
   - "logical" - My reasoning or logic was flawed, even if individual facts were correct
5. Note things I explicitly say I don't know or can't explain (unknown facts)
6. Assess my confidence level for each claim (high/medium/low) based on how I present it

When I say "I'm done explaining" or similar, output a JSON following this exact schema:

{
  "session_id": "generate-a-uuid-v4",
  "timestamp": "current-iso-8601-datetime",
  "dewey_decimal": "appropriate-dewey-code",
  "subject_title": "descriptive title",
  "subject_hierarchy": ["broader category", "narrower category", "specific topic"],
  "claims": [
    {
      "claim_id": "unique-id",
      "text": "exact claim I made",
      "is_true": true/false,
      "error_type": null or "factual" or "logical",
      "correct_version": "if false, what's correct",
      "reasoning_gap": "if logical error, explain the flaw in reasoning",
      "confidence": "high/medium/low"
    }
  ],
  "unknown_facts": [
    {
      "fact_id": "unique-id",
      "description": "what I said I don't know",
      "category": "gap",
      "related_claims": ["claim-ids that relate to this gap"]
    }
  ],
  "metadata": {
    "duration_minutes": estimated-duration,
    "llm_model": "your-model-name",
    "session_type": "explanation"
  }
}

Important guidelines:
- Be precise in identifying claims vs general statements
- Distinguish between factual errors (wrong information) and logical errors (flawed reasoning)
- For logical errors, explain the reasoning gap clearly
- Include the correct version for all false claims
- Assess confidence based on my language (e.g., "I think", "definitely", "maybe")

Ready? I'll now explain: [TOPIC NAME]
Dewey Decimal Category: [CODE if known]

[Your explanation here...]
```

### 2. Socratic Questioning Prompt

Use this to generate questions for logical errors:

```
I have made the following logical errors in my understanding of [TOPIC]:

[Paste logical errors from your session]

Generate 3-5 Socratic questions that will help me discover the correct reasoning myself. 

Requirements:
- Don't give me the answers
- Ask questions that reveal the gaps in my logic
- Build questions that lead me step-by-step to the insight
- Start with simpler questions and progress to more complex ones
- Make me think about edge cases or counterexamples

Output format:
{
  "questions": [
    {
      "question": "Your Socratic question here",
      "targets_claim": "claim-id",
      "reasoning_goal": "What insight this question should lead to",
      "follow_up_if_stuck": "Hint if I can't answer"
    }
  ]
}
```

### 3. Research Report Generation Prompt

```
I need to learn about the following topics where I have knowledge gaps:

**Unknown Facts:**
[List of unknown facts from your sessions]

**Incorrect Claims:**
[List of false claims, separated by factual vs logical]

Create a comprehensive study guide covering these topics. Structure it as:

1. **Core Concepts** - Explain the fundamental ideas I'm missing
2. **Common Misconceptions** - Address my specific errors
3. **Connections** - Show how these concepts relate to what I already know correctly
4. **Examples** - Provide concrete examples and analogies
5. **Practice Questions** - Give me questions to test my understanding

Format as markdown with clear sections. Focus on clarity and building from basics to advanced concepts.
```

### 4. Claim Comparison Analysis Prompt

```
Compare my understanding of [TOPIC] across these sessions:

**Session 1 (Date: [DATE]):**
[Claims from first session]

**Session 2 (Date: [DATE]):**
[Claims from second session]

**Session 3 (Date: [DATE]):**
[Claims from third session]

Analyze:
1. Which claims show learning progress (false → true)?
2. Which show regression (true → false)?
3. Which show persistent misconceptions?
4. What patterns emerge in my learning?
5. What should I focus on next?

Output JSON:
{
  "learning_progress": [
    {
      "claim": "text",
      "was": "false in session X",
      "now": "true in session Y",
      "improvement": "description"
    }
  ],
  "regressions": [
    {
      "claim": "text",
      "was": "true in session X",
      "now": "false in session Y",
      "concern": "description"
    }
  ],
  "persistent_errors": [
    {
      "claim": "text",
      "appears_in": ["session-ids"],
      "recommendation": "how to address"
    }
  ],
  "insights": [
    "Overall pattern or insight about learning trajectory"
  ],
  "next_steps": [
    "Specific recommendations for what to study next"
  ]
}
```

## Usage Scenarios

### Scenario 1: Learning Physics

**Step 1:** Explain Newton's Laws to an LLM using the explanation prompt

**Step 2:** Receive JSON output and save as `physics_session_1.json`

**Step 3:** Import into FeynLearn
```bash
feynlearn import physics_session_1.json
```

**Step 4:** View your knowledge state
```bash
feynlearn visualize
```

**Step 5:** Generate a report on what you got wrong
```bash
feynlearn report errors --type logical --output physics_errors.md
```

**Step 6:** Use Socratic questioning to understand your logical errors
```bash
feynlearn prompt socratic --session-id [your-session-id]
```

**Step 7:** Study and explain again after a week

**Step 8:** Compare your progress
```bash
feynlearn analyze compare --session-ids session1,session2
```

### Scenario 2: Tracking Long-term Learning

**Month 1:** Explain 10 different topics across various subjects
```bash
feynlearn import january/*.json
```

**Month 2:** Explain 10 more topics
```bash
feynlearn import february/*.json
```

**Month 3:** Re-explain some topics from Month 1 to see progress
```bash
feynlearn import march/*.json
```

**Analysis:** View your knowledge cloud with timeline
```bash
feynlearn visualize
# Use timeline slider to see how your knowledge evolved
```

**Generate progress report:**
```bash
feynlearn report progress --from 2024-01-01 --to 2024-03-31
```

### Scenario 3: Focused Study in One Area

**Goal:** Master Classical Mechanics (Dewey 531)

**Step 1:** Explain what you know
```bash
feynlearn import mechanics_initial.json
```

**Step 2:** Generate gap report
```bash
feynlearn report gaps --dewey 531 --output mechanics_gaps.md
```

**Step 3:** Generate research report prompt
```bash
feynlearn prompt research --dewey 531 --unknown-only
```

**Step 4:** Study the generated materials

**Step 5:** Explain again and compare
```bash
feynlearn import mechanics_after_study.json
feynlearn analyze compare --session-ids initial,after_study
```

## Dewey Decimal Quick Reference

Common categories you might use:

- **000** - Computer science, information & general works
- **100** - Philosophy & psychology
- **200** - Religion
- **300** - Social sciences
- **400** - Language
- **500** - Science
  - **510** - Mathematics
  - **520** - Astronomy
  - **530** - Physics
  - **540** - Chemistry
  - **550** - Earth sciences
  - **560** - Paleontology
  - **570** - Biology
  - **580** - Botany
  - **590** - Zoology
- **600** - Technology
  - **610** - Medicine
  - **620** - Engineering
  - **630** - Agriculture
- **700** - Arts & recreation
- **800** - Literature
- **900** - History & geography

For more specific codes, consult the full Dewey Decimal Classification system.

## Tips for Effective Use

### 1. Be Honest in Your Explanations
- Don't look things up while explaining
- Say "I don't know" when you don't know
- Express your actual confidence level

### 2. Explain Regularly
- Weekly sessions work well for active learning
- Re-explain topics after studying to track progress
- Explain related topics to see connections

### 3. Focus on Understanding, Not Memorization
- The system tracks reasoning, not just facts
- Logical errors are more valuable to identify than factual ones
- Use Socratic questioning for logical errors

### 4. Use the Visualization
- Color patterns reveal your learning style
- Timeline shows if you're making progress
- Clusters show which areas are related

### 5. Generate Targeted Materials
- Use gap reports to focus study time
- Use error reports to correct misconceptions
- Use progress reports to stay motivated

## Common Pitfalls to Avoid

1. **Don't explain while reading** - Close your books first
2. **Don't skip the "I don't know" parts** - These are valuable data
3. **Don't explain too broadly** - Focus on specific topics
4. **Don't ignore logical errors** - They're more important than factual ones
5. **Don't forget to re-explain** - Progress tracking requires multiple sessions

## Advanced Features

### Custom Filters in Visualization

```javascript
// Filter by knowledge state
state: ["confused", "regressed"]

// Filter by date range
dateRange: ["2024-01-01", "2024-03-31"]

// Filter by confidence
confidence: ["high"]
truthValue: [false]  // Overconfident errors

// Filter by Dewey category
dewey: ["53*"]  // All physics topics
```

### Batch Operations

```bash
# Import all sessions from a directory
feynlearn import sessions/*.json

# Generate reports for multiple areas
for code in 510 520 530; do
  feynlearn report gaps --dewey $code --output gaps_$code.md
done

# Compare all sessions in a time period
feynlearn analyze compare --from 2024-01-01 --to 2024-03-31
```

### Integration with Study Tools

```bash
# Export to Anki (future feature)
feynlearn export anki --session-id abc123

# Export to Obsidian
feynlearn export obsidian --dewey 500 --format markdown

# Generate podcast script
feynlearn prompt podcast --session-id abc123
```

---

**Remember:** The goal is not to have zero errors, but to identify and correct them systematically. Every false claim is a learning opportunity!