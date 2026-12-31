from google import genai
from google.genai import types, errors
from pydantic import BaseModel
import json
from typing import Optional

client=genai.Client()

class obligationstructure(BaseModel):
    o_id: str
    o_desc: str
    responsible_party: str
    owner:str
    due_date:Optional[str]=None
    date_type:Optional[str]=None
    recurrence:Optional[str]=None
    reminder_at:str
    source:str
    confidence: float
    approval_status:str
    completion_status:str

class classifier(BaseModel):
    obs: list[obligationstructure]
    reason: str

models=["gemini-2.5-flash", "gemini-3.5-flash-lite", "gemini-helium", "gemini-4-hydrogen"]

def obfinder(clauselist):
    clauses=[clause.model_dump() for clause in clauselist]
    clauses=json.dumps(clauses, indent=2)
    prompt = f"""
You are an expert business document obligation extraction system.

Your task is to analyse the provided clauses from a Service Agreement or Statement of Work and identify EVERY actionable obligation.

An obligation is a responsibility, commitment, duty, or action that a party is required or explicitly committed to perform.

For every identified obligation, extract the following:

1. obligation id:
    Assign a unique sequential obligation ID (O001, O002, O003...).


2. obligation description:
   Describe the specific action or responsibility in clear, concise language.
   Preserve the original meaning without adding information.

3. responsible_party:
   Identify the party responsible for performing the obligation.
   Do not guess if the responsible party is unclear.

4. owner:
    Identify the individual or role within the responsible party who is accountable for ensuring the obligation is fulfilled.
    If no specific owner is mentioned, return null.


5. due_date:
   Extract the original deadline or time-related condition exactly as stated.
   Examples:
   - "Within 30 days of signing"
   - "By the fifth day of each month"
   - "Before termination of the agreement"
   Do not calculate or normalize dates at this stage.
   If no deadline is specified, return null.

6. date_type:
    DEADLINE ANALYSIS:

    For every obligation, analyse its deadline using the surrounding
    clause context.

    Classify date_type into exactly one of:
    - Explicit: A specific calendar date.
    - Relative: A deadline calculated from another date or event.
    - Recurring: An obligation repeated at regular intervals.
    - Event-based: A deadline triggered by an event.
    - Ongoing: An obligation that continues over a period.
    - Unclear: Deadline cannot be reliably determined.

    Rules:
    1. Preserve the original deadline wording in due_date.
    2. Never invent a deadline.
    3. Do not confuse contract duration with an obligation deadline.
    4. If no deadline exists, return null.
    5. If the wording is ambiguous, classify it as Unclear.

7. recurrence:
   Identify whether the obligation is:
   - One-time
   - Daily
   - Weekly
   - Monthly
   - Quarterly
   - Annually
   - Event-based
   - Other
   Return null if the frequency is not specified.

8. reminder_at:
   If the obligation specifies a reminder or notification requirement, extract the original text exactly as stated.


9. source:
   Include the exact clause ID from which the obligation was extracted.

10. confidence:
   Provide a confidence score between 0 and 1 indicating the certainty of the extraction.
   
11. approval_status:
   Indicate whether the obligation requires approval or confirmation from any party.

12. completion_status:
   Indicate whether the obligation has been completed or fulfilled, if such information is available.

IMPORTANT EXTRACTION RULES:

- Extract every distinct obligation from every provided clause.
- A single clause may contain multiple obligations. Extract them separately.
- Do not assume that every clause contains an obligation.
- Do not extract definitions, descriptions, background information, or statements that impose no responsibility or commitment.
- Include obligations imposed on both parties.
- Include payment obligations, delivery commitments, reporting requirements, confidentiality duties, maintenance responsibilities, termination-related duties, and other actionable commitments.
- Do not confuse permissions or rights with mandatory obligations.
- Do not INVENT responsible parties, deadlines, frequencies, or evidence requirements.
- Preserve the original meaning and scope of every obligation.
- Do not duplicate the same obligation unless the document genuinely states it as a separate commitment.
- Every obligation must be traceable to its source clause.

If no obligations are identified, return an empty obligations list.

Before returning the result, verify that all provided clauses have been examined.

Return the results strictly according to the provided JSON schema.

CLAUSES:
{clauses}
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
