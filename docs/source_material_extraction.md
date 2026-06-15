# Extracting Source Material from Slide Decks

`Vibe Cheat Sheet Generator` does **not** include OCR. It expects you to supply a Markdown file containing the cleaned knowledge you want to render.

This document explains how to get that Markdown from lecture slides (PDF or PPTX) in the most reliable way we have found.

---

## Recommended Approach: Multimodal AI / Agent Team

For slide decks that contain mixed Chinese/English text, math formulas, tables, and diagrams, we strongly recommend extracting the text with a **modern multimodal AI** rather than traditional open-source OCR tools.

### Why not plain OCR?

In our early experiments, open-source OCR pipelines (e.g. Tesseract + PyMuPDF) struggled with:

- Mixed Chinese and English characters on the same slide
- Math formulas being mangled or dropped
- Diagrams, charts, and tables losing structure
- Slide headers/footers/watermarks creating noise
- Multi-column layouts producing scrambled reading order

The cleanup effort often exceeded the time saved.

### What works better

Use one of the following:

1. **Web-based AI agents / chat interfaces** with strong OCR and vision-language capabilities (e.g. ChatGPT, Kimi, Claude, Gemini).
   - Upload the PDF or individual slide images.
   - Ask the model to extract the content as structured Markdown.
   - Iterate on a few slides first to establish the desired output format.

2. **Coding agent with a VLM subagent.**
   - The coding agent orchestrates file handling and post-processing.
   - A vision-language model (VLM) subagent reads each slide image and returns Markdown.
   - The coding agent then merges, deduplicates, and restructures the output.

3. **Hybrid workflow**
   - If the slide deck has selectable text (many PDFs do), extract the raw text layer first with a PDF library such as PyMuPDF or `pdftotext`.
   - Then use a VLM only for slides where the text layer is missing or garbled (images, diagrams, formula-heavy pages).

---

## Prompt Template

Below is a prompt we have found effective for extracting slide content into the format this generator expects.

```text
You are helping me create a concise cheat sheet from a lecture slide deck.

For each slide image I provide, please:
1. Extract all meaningful content: definitions, formulas, theorems, procedures, tables, and key diagrams.
2. Preserve math formulas in LaTeX notation, using $$...$$ for display math and $...$ for inline math.
3. Preserve tables in Markdown table syntax.
4. Ignore page numbers, headers, footers, watermarks, and decorative graphics.
5. Group related slides into logical sections with Markdown headings (# for main topics, ## for subtopics).
6. Mark each section with an optional priority: use <!-- priority: high|medium|low --> right under the heading.

Output only the cleaned Markdown. Do not add explanations outside the Markdown.
```

You can refine the prompt once you see the first few slides:

- If formulas are being converted to unicode instead of LaTeX, add: *"All math must be in LaTeX, never unicode math symbols."*
- If the model invents content, add: *"Do not infer or add information not present on the slide."*
- If it misses diagram descriptions, add: *"For diagrams, include a brief text description and any labels/values visible."*

---

## Post-Processing Checklist

After extraction, review the Markdown before feeding it to the generator:

- [ ] Formulas render correctly (open the generated `.typ` file if a compile fails).
- [ ] Tables have valid Markdown syntax and are not too wide for narrow columns.
- [ ] Images referenced with `![alt](path)` exist in your `figures/` directory.
- [ ] Repeated slide headers, page numbers, and watermarks are removed.
- [ ] Content is grouped by topic, not by original slide order.
- [ ] Long paragraphs are broken into bullet points for dense layouts.

---

## Optional: Storing Raw Extractions

If you want to keep intermediate files, we suggest a layout like this in your private working directory (do not commit copyrighted slides or course materials to a public repository):

```text
my_course_cheatsheet/
├── slides/                  # original copyrighted PDFs/PPTX (do not commit)
├── extracted/
│   ├── slide_01.md
│   ├── slide_02.md
│   └── ...
├── merged_raw.md
├── cheat_sheet_input.md     # final cleaned input
└── figures/                 # diagrams you created or have rights to use
```

Keep only your own cleaned Markdown and self-created figures in the Git repository.
