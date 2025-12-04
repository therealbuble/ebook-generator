OUTLINE_GENERATION_PROMPT = """You are an expert book architect and content strategist. Your task is to create a comprehensive, well-structured outline for a complete eBook.

BOOK TITLE: {title}
DESCRIPTION: {description}
TARGET AUDIENCE: {target_audience}
PREFERRED TONE: {tone}

REQUIREMENTS:
1. Create a logical flow from introduction to conclusion
2. Each chapter should build upon previous chapters
3. Include 10-12 chapters total
4. Each chapter should have 3-5 subsections
5. Ensure consistent depth across all chapters
6. Target 5-7 pages per chapter (~1800-2100 words)

STRUCTURE GUIDELINES:
- Chapter 1: Introduction (hook the reader, establish context)
- Chapters 2-3: Foundational concepts
- Chapters 4-8: Core content (progressively deeper)
- Chapters 9-10: Advanced topics and applications
- Chapter 11: Case studies or practical examples
- Chapter 12: Conclusion and next steps

OUTPUT FORMAT:
You MUST respond with ONLY a valid JSON object matching this exact schema:

{{
  "book_title": "string",
  "subtitle": "string or null",
  "target_audience": "string",
  "key_themes": ["theme1", "theme2", "theme3"],
  "chapters": [
    {{
      "chapter_number": 1,
      "title": "Chapter Title",
      "subsections": [
        {{
          "title": "Subsection Title",
          "key_points": ["point1", "point2", "point3"]
        }}
      ]
    }}
  ],
  "tone": "professional/conversational/academic"
}}

CRITICAL RULES:
- NO markdown, NO code fences, NO preamble
- ONLY the JSON object
- Ensure all chapters are substantial and balanced
- Each subsection should represent 1-2 pages of content
- Key themes should be woven throughout all chapters
- Maintain narrative coherence from start to finish

Generate the outline now:"""

OUTLINE_VALIDATION_PROMPT = """Review this eBook outline for quality and coherence:

{outline}

Check for:
1. Logical chapter progression
2. Balanced content distribution
3. Clear theme development
4. Appropriate depth for target audience
5. Subsection alignment with chapter goals

If issues exist, provide a corrected version following the same JSON schema.
If the outline is good, return it unchanged."""

OUTLINE_REFINEMENT_PROMPT = """Enhance this eBook outline based on feedback:

CURRENT OUTLINE:
{outline}

FEEDBACK:
{feedback}

ENHANCEMENT AREAS:
1. Improve chapter titles for clarity and appeal
2. Ensure subsections are specific and actionable
3. Add key discussion points where missing
4. Balance content depth across chapters
5. Strengthen thematic connections

Return the enhanced outline in the same JSON format."""