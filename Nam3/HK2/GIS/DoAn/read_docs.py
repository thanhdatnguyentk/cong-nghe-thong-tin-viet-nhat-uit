import docx

doc1 = docx.Document(r'd:\My\University\Nam3\HK2\GIS\DoAn\Quy chuẩn vẽ Sequence Diagram.docx')
doc2 = docx.Document(r'd:\My\University\Nam3\HK2\GIS\DoAn\Mẫu.docx')

with open('docs_output.txt', 'w', encoding='utf-8') as f:
    f.write('--- Quy chuẩn ---\n')
    for p in doc1.paragraphs:
        f.write(p.text + '\n')
    f.write('\n--- Mẫu ---\n')
    for p in doc2.paragraphs:
        f.write(p.text + '\n')
