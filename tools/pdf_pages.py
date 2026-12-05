import pymupdf

doc = pymupdf.open("Hover_Perch_writeup.pdf")
for i, page in enumerate(doc):
    pix = page.get_pixmap(dpi=100)
    pix.save(f"shots/_pdf_p{i + 1}.png")
    print("page", i + 1, page.rect, pix.width, "x", pix.height)
