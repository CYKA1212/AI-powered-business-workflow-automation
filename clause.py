from google import genai
import os
from google.genai import types, errors
from pydantic import BaseModel
from typing import Literal
import json


client=genai.Client()

class clausestructure(BaseModel):
    cl_id: str
    clause_type: str
    text:str
    source_span:str

class classifier(BaseModel):
    clauses: list[clausestructure]
    reason: str

models=["gemini-2.5-flash", "gemini-3.5-flash-lite", "gemini-helium", "gemini-4-hydrogen"]

def clausefinder(doc):
    doc='\n'.join(page["text"] for page in doc["pages"])
    prompt = f"""
You are an expert business document analysis system.

Your task is to identify and extract EVERY meaningful clause and provision from the provided Service Agreement or Statement of Work.

IMPORTANT: Completeness is essential. Do not stop after extracting the first section. Move on to next sections and subclauses until the entire document has been processed. If a clause is repeated, extract it each time it appears.

For every clause or provision:

1. Assign a unique sequential clause ID (C001, C002, C003...).
2. Identify its heading or subject.
3. Extract its complete original text.
4. Identify its starting and ending page numbers.
5. Provide the exact source text as evidence.

Segmentation rules:

- Extract all numbered main sections (1, 2, 3, etc.).
- Extract their numbered subclauses separately (1.1, 1.2, 2.1, etc.) wherever they represent distinct provisions.
- Include unnumbered but meaningful provisions.
- Do not omit sections simply because they contain no obvious obligations.
- Preserve the original numbering and wording.
- Do not summarise or paraphrase.
- Do not invent headings or content.
- A clause may span multiple pages.
- Use the page labels provided to determine page numbers.

Before returning the result, check that you have covered the entire document, from its beginning to its end.

Return every identified clause in the required JSON schema.
If you left any clause unextracted, you will be penalized.
Return the extracted information in the specified JSON schema.


Document:
{doc}
"""
    for i in range(4):
        for model in models:
            try: 
                response=client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=classifier
                    )
                )
                return response.parsed
            except errors.ServerError as e:
                if e.code==503:
                    continue 
                raise   

    response=client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=classifier
        )
    )
    
    return response.parsed
