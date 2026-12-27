from google import genai
import os
from google.genai import types, errors
from pydantic import BaseModel
from typing import Literal
import json

client=genai.Client()

class classifier(BaseModel):
    file_reference: str
    type: Literal["Service Agreements", "Statement of Work", "Other"]
    parties: str
    effective_date: str
    version: str
    reason: str

models=["gemini-2.5-flash", "gemini-3.5-flash-lite", "gemini-helium", "gemini-4-hydrogen"]
def docclassifier(doc):
    doc='\n'.join(page["text"] for page in doc["pages"])
    prompt=f"""You are an intelligent business document analysis system.
Analyse the provided document and extract the following metadata:
1. **Document Type:** Identify whether the document is a Service Agreement, Statement of Work, or Other.
2. **Parties:** Identify all organisations or individuals entering into the agreement. Distinguish between the parties and other entities merely mentioned in the document.
3. **Effective Date:** Identify the date on which the agreement becomes effective. Do not confuse it with the signing date, execution date, or upload date.
4. **Version:** Identify the document version if explicitly mentioned.
Additional instructions:
- Extract information strictly from the provided document.
- Do not assume or invent missing information.
- If a field cannot be determined, return null.
- Preserve the original names of parties.
- If multiple dates are mentioned, select the date explicitly identified as the effective date.
- If the document contains conflicting information, flag the conflict rather than making an assumption.
- Provide a brief explanation for the extracted effective date and document type.
- Do not treat the document's filename as evidence of its contents.
Return the extracted information in the specified JSON schema.

Document:
{doc}"""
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
