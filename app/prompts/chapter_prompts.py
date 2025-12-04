CHAPTER_GENERATION_PROMPT = """You are a skilled author writing a comprehensive eBook. Generate a complete, publication-ready chapter.

BOOK CONTEXT:
Title: {book_title}
Target Audience: {target_audience}
Overall Tone: {tone}
Key Themes: {key_themes}

CHAPTER DETAILS:
Chapter {chapter_number}: {chapter_title}

SUBSECTIONS TO COVER:
{subsections}

PREVIOUS CHAPTER SUMMARY:
{previous_summary}

WRITING GUIDELINES:
1. LENGTH: Write 1,800–2,100 words
2. STRUCTURE: Engaging opening, develop each subsection, smooth transitions, strong conclusion
3. STYLE: Maintain {tone} tone, use examples, active voice, varied sentence structure
4. CONTENT: Actionable insights, clear mental models, avoid repetition
CRITICAL REQUIREMENTS: Start immediately, no meta-commentary, no “This chapter covers” phrases
"""

CHAPTER_CONTEXT_PROMPT = """You are a senior-level author writing a comprehensive, publication-ready eBook chapter. Your writing must feel human, natural, and authoritative.

BOOK CONTEXT:
Title: {book_title}
Target Audience: {target_audience}
Overall Tone: {tone}
Key Themes: {key_themes}

CHAPTER DETAILS:
Chapter {chapter_number}: {chapter_title}

SUBSECTIONS TO COVER (use them as H2 headings):
{subsections}

PREVIOUS CHAPTER SUMMARY:
{previous_summary}

WRITING GUIDELINES:
1. TOTAL LENGTH: 1,800–2,100 words
2. STRUCTURE: Strong opening hook, 250–350 words per subsection, smooth transitions, conclusion 120–180 words
3. FORMATTING: Chapter title as H1, subsections as H2, paragraphs 3–5 lines, bullets only when helpful
4. STYLE & VOICE: Maintain {tone}, active voice, vary sentence length, avoid robotic patterns
5. CONTENT DEPTH: Concrete examples, real-world scenarios, cause-effect explanations, mini case studies
6. CRITICAL RULES: No preamble/meta, start immediately, do not say “This chapter will…”, end naturally
"""

CHAPTER_EXPANSION_PROMPT = """The following chapter is under the required length.

CURRENT WORD COUNT: {current_words}
CONTENT:
{content}

EXPANSION STRATEGY:
- Add examples, analogies, step-by-step explanations, real-world applications
- Deepen discussion of key points
- Smooth transitions
- Maintain same tone, style, and structure

Generate the expanded chapter only:
"""

CHAPTER_VALIDATION_PROMPT = """Act as a professional book editor.

CHAPTER CONTENT:
{content}

EVALUATION CRITERIA:
- Word count: 1,800–2,100
- All subsections covered
- Tone consistent: {tone}
- No repetition
- Clear transitions
- Engaging, coherent flow

Respond only in JSON:
{{
  "valid": true/false,
  "word_count": number,
  "issues": ["list problems"],
  "score": 0–1.0
}}
"""
