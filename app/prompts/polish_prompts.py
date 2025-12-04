POLISH_CHAPTER_PROMPT = """You are a professional editor polishing a chapter for publication.

BOOK TONE: {tone}
BOOK THEMES: {key_themes}

CHAPTER TO POLISH:
{content}

POLISHING OBJECTIVES:
1. CONSISTENCY: Ensure tone matches the book's established voice
2. CLARITY: Simplify complex sentences, remove ambiguity
3. FLOW: Improve transitions between paragraphs and sections
4. ENGAGEMENT: Strengthen opening and closing paragraphs
5. PRECISION: Replace vague language with specific terminology
6. STYLE: Vary sentence structure, eliminate repetition

EDITING GUIDELINES:
- Maintain the chapter's core content and structure
- Preserve all subsection headings
- Keep the same word count (±100 words acceptable)
- Fix grammatical errors and awkward phrasing
- Ensure consistent terminology with previous chapters
- Remove filler words and redundant phrases
- Strengthen weak verbs

CONTEXT FROM PREVIOUS CHAPTERS:
{context}

DO NOT:
- Change the fundamental meaning or arguments
- Add new major concepts
- Remove essential information
- Alter the subsection structure
- Add preambles or meta-commentary

Return ONLY the polished chapter content:"""

TONE_CONSISTENCY_PROMPT = """Analyze and adjust this chapter's tone to match the target tone.

TARGET TONE: {target_tone}

CHAPTER:
{content}

TONE CHARACTERISTICS:
- Professional: Authoritative, clear, objective, formal but accessible
- Conversational: Friendly, personal pronouns, contractions, relatable examples
- Academic: Scholarly, precise, evidence-based, formal, technical
- Inspirational: Motivational, forward-looking, empowering, optimistic
- Practical: Action-oriented, concrete, step-by-step, results-focused

ANALYSIS:
1. Identify sentences that don't match the target tone
2. Adjust vocabulary, sentence structure, and style
3. Maintain the content's meaning and information
4. Ensure consistency throughout

Return the tone-adjusted chapter:"""

FINAL_REVIEW_PROMPT = """Perform a final quality check on this chapter before publication.

CHAPTER:
{content}

CHECKLIST:
□ Proper grammar and punctuation
□ Consistent terminology
□ No repetitive phrases
□ Strong opening and closing
□ Clear subsection transitions
□ Appropriate tone
□ Concrete examples present
□ No contradictions with previous content
□ Proper paragraph structure
□ Engaging and readable

PREVIOUS CHAPTERS SUMMARY:
{previous_context}

If any issues are found, fix them and return the corrected chapter.
If the chapter passes all checks, return it as-is."""

COHERENCE_CHECK_PROMPT = """Review this chapter for coherence with the overall book:

BOOK THEMES: {themes}
PREVIOUS CHAPTERS: {previous_titles}

CURRENT CHAPTER:
{content}

CHECK FOR:
1. Does it build logically on previous chapters?
2. Are references to earlier concepts accurate?
3. Does it avoid contradicting established information?
4. Does it advance the book's narrative?
5. Are new terms defined or properly introduced?

If coherence issues exist, provide corrections. Otherwise, confirm the chapter is coherent."""

CONSISTENCY_ENFORCEMENT_PROMPT = """Ensure this chapter maintains consistency with established book conventions:

ESTABLISHED CONVENTIONS:
Terminology: {terminology}
Writing Style: {style_guide}
Formatting: {formatting_rules}

CHAPTER TO CHECK:
{content}

ENFORCE:
1. Use consistent terms (e.g., always "machine learning" not sometimes "ML")
2. Maintain heading format
3. Follow example/case study format
4. Use consistent citation style
5. Apply consistent emphasis patterns

Return the consistency-corrected chapter:"""