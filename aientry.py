from google import genai
import os
from google.genai import types, errors
from pydantic import BaseModel
from typing import Literal
import json

client=genai.Client()

class classifier(BaseModel):
    doctype: Literal["Service Agreements", "Statement of Work", "Other"]
    reason: str

models=["gemini-2.5-flash", "gemini-3.5-flash-lite", "gemini-helium", "gemini-4-hydrogen"]
def docclassifier(doc):
    doc='\n'.join(page["text"] for page in doc["pages"])
    prompt=f"Classify the following document into one of the following categories: Service Agreements, Statement of Work, or Other. Provide a brief reason for your classification.\n\nDocument:\n{doc}"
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
