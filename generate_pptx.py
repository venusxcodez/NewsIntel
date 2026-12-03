"""
Generate NewsIntel AI presentation as .pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Colors
BG_DARK = RGBColor(0x0a, 0x0e, 0x1a)
BG_CARD = RGBColor(0x12, 0x16, 0x24)
ACCENT_BLUE = RGBColor(0x4f, 0xac, 0xfe)
ACCENT_PURPLE = RGBColor(0x6a, 0x82, 0xfb)
TEXT_WHITE = RGBColor(0xe8, 0xec, 0xf4)
TEXT_GRAY = RGBColor(0xc5, 0xcd, 0xd8)
TEXT_DIM = RGBColor(0x8b, 0x95, 0xa8)
TEXT_DARK_DIM = RGBColor(0x4a, 0x55, 0x68)

SLIDE_WIDTH = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)

prs = Presentation()
prs.slide_width = SLIDE_WIDTH
prs.slide_height = SLIDE_HEIGHT

# Use blank layout
blank_layout = prs.slide_layouts[6]


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text_box(slide, left, top, width, height, text, font_size=18,
                 color=TEXT_WHITE, bold=False, alignment=PP_ALIGN.LEFT,
                 font_name="Calibri", line_spacing=1.3):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    p.space_after = Pt(0)
    p.line_spacing = Pt(font_size * line_spacing)
    return txBox, tf


def add_bullet_points(slide, left, top, width, height, items, font_size=16,
                      color=TEXT_GRAY, bold_prefix=True):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True

    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()

        p.space_after = Pt(10)
        p.line_spacing = Pt(font_size * 1.5)

        # Add dot
        run_dot = p.add_run()
        run_dot.text = "●  "
        run_dot.font.size = Pt(8)
        run_dot.font.color.rgb = ACCENT_BLUE
        run_dot.font.name = "Calibri"

        # Check if item has bold prefix (using ** markers)
        if "**" in item and bold_prefix:
            parts = item.split("**")
            for j, part in enumerate(parts):
                if not part:
                    continue
                run = p.add_run()
                run.text = part
                run.font.size = Pt(font_size)
                run.font.name = "Calibri"
                if j % 2 == 1:  # odd indices are bold
                    run.font.bold = True
                    run.font.color.rgb = TEXT_WHITE
                else:
                    run.font.color.rgb = color
        else:
            run = p.add_run()
            run.text = item
            run.font.size = Pt(font_size)
            run.font.color.rgb = color
            run.font.name = "Calibri"

    return txBox


def add_accent_line(slide, left, top, width=Inches(0.7)):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, left, top, width, Pt(3)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT_BLUE
    shape.line.fill.background()
    return shape


def add_slide_tag(slide, left, top, text):
    add_text_box(slide, left, top, Inches(4), Inches(0.4),
                 text, font_size=10, color=ACCENT_BLUE, bold=True)


def add_slide_number(slide, num, total=8):
    add_text_box(slide, Inches(0.6), Inches(6.8), Inches(1), Inches(0.4),
                 f"{num} / {total}", font_size=10, color=TEXT_DARK_DIM)


# ============================================================
# SLIDE 1: Title
# ============================================================
slide1 = prs.slides.add_slide(blank_layout)
set_slide_bg(slide1, BG_DARK)

add_text_box(slide1, Inches(0), Inches(1.8), SLIDE_WIDTH, Inches(0.5),
             "ARTIFICIAL INTELLIGENCE PROJECT", font_size=11,
             color=ACCENT_BLUE, bold=True, alignment=PP_ALIGN.CENTER)

add_text_box(slide1, Inches(0), Inches(2.5), SLIDE_WIDTH, Inches(1.2),
             "NewsIntel", font_size=56, color=ACCENT_BLUE,
             bold=True, alignment=PP_ALIGN.CENTER)

add_text_box(slide1, Inches(2), Inches(3.8), Inches(9.333), Inches(0.8),
             "AI-Powered News Aggregation, Rewriting & Classification Platform",
             font_size=18, color=TEXT_DIM, alignment=PP_ALIGN.CENTER)

add_text_box(slide1, Inches(0), Inches(5.2), SLIDE_WIDTH, Inches(0.5),
             "Individual Project  •  AI Subject  •  50 Marks",
             font_size=12, color=TEXT_DARK_DIM, alignment=PP_ALIGN.CENTER)

add_slide_number(slide1, 1)

# ============================================================
# SLIDE 2: Introduction
# ============================================================
slide2 = prs.slides.add_slide(blank_layout)
set_slide_bg(slide2, BG_DARK)

add_text_box(slide2, Inches(1), Inches(1), Inches(4), Inches(0.4),
             "ABOUT ME", font_size=10, color=ACCENT_BLUE, bold=True)
add_accent_line(slide2, Inches(1), Inches(1.5))
add_text_box(slide2, Inches(1), Inches(1.8), Inches(8), Inches(0.7),
             "Introduction", font_size=36, color=TEXT_WHITE, bold=True)

add_bullet_points(slide2, Inches(1), Inches(2.8), Inches(10), Inches(4), [
    "**Name:**  [Your Name]",
    "**Roll No:**  [Your Roll Number]",
    "**Class:**  [Your Class / Division]",
    "**Subject:**  Artificial Intelligence",
    "**Project:**  NewsIntel — AI-Powered News Platform",
], font_size=18)

add_slide_number(slide2, 2)

# ============================================================
# SLIDE 3: Project Introduction
# ============================================================
slide3 = prs.slides.add_slide(blank_layout)
set_slide_bg(slide3, BG_DARK)

add_text_box(slide3, Inches(1), Inches(1), Inches(4), Inches(0.4),
             "WHAT IS NEWSINTEL", font_size=10, color=ACCENT_BLUE, bold=True)
add_accent_line(slide3, Inches(1), Inches(1.5))
add_text_box(slide3, Inches(1), Inches(1.8), Inches(8), Inches(0.7),
             "Project Introduction", font_size=36, color=TEXT_WHITE, bold=True)

add_bullet_points(slide3, Inches(1), Inches(2.8), Inches(11), Inches(4.2), [
    "An automated system that fetches news from **12 RSS feeds** across the internet",
    "Uses **Gemma 3** (a neural network by Google) to **rewrite articles** in original words",
    "Uses **TF-IDF + Naive Bayes** to automatically **classify articles** into 6 categories",
    "Displays everything on a modern **React web frontend** with search and category filtering",
    "Entire pipeline runs automatically every 30 minutes with **zero manual work**",
], font_size=17)

add_slide_number(slide3, 3)

# ============================================================
# SLIDE 4: Pipeline Flow
# ============================================================
slide4 = prs.slides.add_slide(blank_layout)
set_slide_bg(slide4, BG_DARK)

add_text_box(slide4, Inches(1), Inches(1), Inches(4), Inches(0.4),
             "HOW IT WORKS", font_size=10, color=ACCENT_BLUE, bold=True)
add_accent_line(slide4, Inches(1), Inches(1.5))
add_text_box(slide4, Inches(1), Inches(1.8), Inches(8), Inches(0.7),
             "System Pipeline", font_size=36, color=TEXT_WHITE, bold=True)

steps = [
    ("1", "Fetch", "Collect articles from 12 RSS news feeds"),
    ("2", "Extract", "Download full text, images, headings, tables"),
    ("3", "Clean", "Remove ads, navigation junk, and unwanted elements"),
    ("4", "Rewrite", "Gemma 3 neural network rewrites article in new words"),
    ("5", "Classify", "TF-IDF + Naive Bayes predicts the category"),
    ("6", "Store & Serve", "Save to MongoDB → Flask API → React Frontend"),
]

y_start = Inches(2.8)
for i, (num, title, desc) in enumerate(steps):
    y = y_start + Inches(i * 0.65)

    # Number circle
    shape = slide4.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(1), y, Inches(0.4), Inches(0.4)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT_BLUE
    shape.line.fill.background()
    tf = shape.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = num
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = BG_DARK
    run.font.name = "Calibri"

    # Title + desc
    txBox = slide4.shapes.add_textbox(Inches(1.6), y, Inches(10), Inches(0.4))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run_t = p.add_run()
    run_t.text = f"{title}  —  "
    run_t.font.size = Pt(16)
    run_t.font.bold = True
    run_t.font.color.rgb = TEXT_WHITE
    run_t.font.name = "Calibri"
    run_d = p.add_run()
    run_d.text = desc
    run_d.font.size = Pt(16)
    run_d.font.color.rgb = TEXT_GRAY
    run_d.font.name = "Calibri"

    # Arrow (skip last)
    if i < len(steps) - 1:
        add_text_box(slide4, Inches(1.1), y + Inches(0.38), Inches(0.3), Inches(0.25),
                     "↓", font_size=10, color=TEXT_DARK_DIM, alignment=PP_ALIGN.CENTER)

add_slide_number(slide4, 4)

# ============================================================
# SLIDE 5: Gemma Rewriting
# ============================================================
slide5 = prs.slides.add_slide(blank_layout)
set_slide_bg(slide5, BG_DARK)

add_text_box(slide5, Inches(1), Inches(1), Inches(4), Inches(0.4),
             "AI MODEL 1", font_size=10, color=ACCENT_BLUE, bold=True)
add_accent_line(slide5, Inches(1), Inches(1.5))
add_text_box(slide5, Inches(1), Inches(1.8), Inches(10), Inches(0.7),
             "Article Rewriting with Gemma 3", font_size=36, color=TEXT_WHITE, bold=True)

add_bullet_points(slide5, Inches(1), Inches(2.8), Inches(11), Inches(3), [
    "Gemma 3 is a **Transformer neural network** by Google with 4 billion parameters",
    "Uses **self-attention** — reads every word in relation to every other word to understand context",
    "Runs **locally** on the machine via Ollama — no cloud API needed",
    "Generates text **one word at a time**, predicting the most likely next word",
    "**Output:** New title + 3 story highlights + fully rewritten article",
], font_size=16)

# Formula box
shape_box = slide5.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1), Inches(5.5), Inches(8), Inches(1.1)
)
shape_box.fill.solid()
shape_box.fill.fore_color.rgb = RGBColor(0x10, 0x18, 0x2a)
shape_box.line.color.rgb = RGBColor(0x1e, 0x30, 0x50)
shape_box.line.width = Pt(1)
tf = shape_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
run = p.add_run()
run.text = "Temperature = 0.2 (low randomness → factual output)"
run.font.size = Pt(15)
run.font.color.rgb = ACCENT_BLUE
run.font.bold = True
run.font.name = "Calibri"
p2 = tf.add_paragraph()
run2 = p2.add_run()
run2.text = "Lower temperature makes the model pick the most probable next word, keeping the output accurate."
run2.font.size = Pt(12)
run2.font.color.rgb = TEXT_DIM
run2.font.name = "Calibri"

add_slide_number(slide5, 5)

# ============================================================
# SLIDE 6: Classification
# ============================================================
slide6 = prs.slides.add_slide(blank_layout)
set_slide_bg(slide6, BG_DARK)

add_text_box(slide6, Inches(1), Inches(0.7), Inches(4), Inches(0.4),
             "AI MODEL 2", font_size=10, color=ACCENT_BLUE, bold=True)
add_accent_line(slide6, Inches(1), Inches(1.15))
add_text_box(slide6, Inches(1), Inches(1.35), Inches(10), Inches(0.7),
             "Classification with TF-IDF + Naive Bayes", font_size=32,
             color=TEXT_WHITE, bold=True)

# Left card - TF-IDF
card_left = slide6.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1), Inches(2.3), Inches(5.2), Inches(3.3)
)
card_left.fill.solid()
card_left.fill.fore_color.rgb = RGBColor(0x10, 0x14, 0x20)
card_left.line.color.rgb = RGBColor(0x1e, 0x25, 0x38)
card_left.line.width = Pt(1)

add_text_box(slide6, Inches(1.3), Inches(2.5), Inches(4), Inches(0.4),
             "STEP 1 — TF-IDF", font_size=12, color=ACCENT_BLUE, bold=True)

add_bullet_points(slide6, Inches(1.3), Inches(3.1), Inches(4.6), Inches(2.3), [
    "Converts text into **numbers** (10,000-dim vector)",
    "**TF** = how often a word appears in this article",
    "**IDF** = how rare that word is across all articles",
    "Important words get **high scores**, common words get **low**",
], font_size=14)

# Right card - Naive Bayes
card_right = slide6.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(2.3), Inches(5.5), Inches(3.3)
)
card_right.fill.solid()
card_right.fill.fore_color.rgb = RGBColor(0x10, 0x14, 0x20)
card_right.line.color.rgb = RGBColor(0x1e, 0x25, 0x38)
card_right.line.width = Pt(1)

add_text_box(slide6, Inches(7.1), Inches(2.5), Inches(4), Inches(0.4),
             "STEP 2 — NAIVE BAYES", font_size=12, color=ACCENT_BLUE, bold=True)

add_bullet_points(slide6, Inches(7.1), Inches(3.1), Inches(4.9), Inches(2.3), [
    "Uses **Bayes' Theorem** to find the most probable category",
    "Calculates probability for each of **6 categories**",
    "Picks the one with **highest probability**",
    "Also outputs a **confidence score**",
], font_size=14)

# Formula box at bottom
formula_box = slide6.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1), Inches(5.9), Inches(11.3), Inches(1)
)
formula_box.fill.solid()
formula_box.fill.fore_color.rgb = RGBColor(0x10, 0x18, 0x2a)
formula_box.line.color.rgb = RGBColor(0x1e, 0x30, 0x50)
formula_box.line.width = Pt(1)
tf = formula_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
run = p.add_run()
run.text = "P(Category | Words) = P(Category) × P(w₁|Category) × P(w₂|Category) × ..."
run.font.size = Pt(15)
run.font.color.rgb = ACCENT_BLUE
run.font.bold = True
run.font.name = "Calibri"
p2 = tf.add_paragraph()
run2 = p2.add_run()
run2.text = "Categories: Technology  •  Business  •  Sports  •  Entertainment  •  Science  •  World"
run2.font.size = Pt(11)
run2.font.color.rgb = TEXT_DIM
run2.font.name = "Calibri"

add_slide_number(slide6, 6)

# ============================================================
# SLIDE 7: Future Scope
# ============================================================
slide7 = prs.slides.add_slide(blank_layout)
set_slide_bg(slide7, BG_DARK)

add_text_box(slide7, Inches(1), Inches(1), Inches(4), Inches(0.4),
             "WHAT'S NEXT", font_size=10, color=ACCENT_BLUE, bold=True)
add_accent_line(slide7, Inches(1), Inches(1.5))
add_text_box(slide7, Inches(1), Inches(1.8), Inches(8), Inches(0.7),
             "Future Scope", font_size=36, color=TEXT_WHITE, bold=True)

add_bullet_points(slide7, Inches(1), Inches(2.8), Inches(11), Inches(4), [
    "**Sentiment Analysis** — Detect if articles are positive, negative, or neutral",
    "**Multi-language Support** — Translate and serve articles in multiple languages",
    "**User Personalization** — Recommend articles based on reading history",
    "**Cloud Deployment** — Deploy using Docker for public access",
], font_size=18)

add_slide_number(slide7, 7)

# ============================================================
# SLIDE 8: Thank You
# ============================================================
slide8 = prs.slides.add_slide(blank_layout)
set_slide_bg(slide8, BG_DARK)

add_accent_line(slide8, Inches(5.8), Inches(2.8), width=Inches(1.7))

add_text_box(slide8, Inches(0), Inches(3.1), SLIDE_WIDTH, Inches(1.2),
             "Thank You", font_size=54, color=TEXT_WHITE,
             bold=True, alignment=PP_ALIGN.CENTER)

# "You" in accent - we'll just keep it simple as one text
add_text_box(slide8, Inches(0), Inches(4.4), SLIDE_WIDTH, Inches(0.6),
             "Questions & Discussion", font_size=18,
             color=TEXT_DIM, alignment=PP_ALIGN.CENTER)

add_slide_number(slide8, 8)

# ============================================================
# Save
# ============================================================
output_path = r"d:\NewsIntel\NewsIntel_Presentation.pptx"
prs.save(output_path)
print(f"Presentation saved to: {output_path}")
