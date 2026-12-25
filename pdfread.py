import pymupdf
def read_pdf(files):
    pdf = []
    docu=[]
    for i in range(len(files)):
        pdf.append(pymupdf.open(stream=files[i].read(), filetype="pdf"))
        pages=[]
        for j, page in enumerate(pdf[i]):
            pages.append({"page_number": j+1, "text": page.get_text()})
        docu.append({"file_name": files[i].name, "pages": pages})

    return docu