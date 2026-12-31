import datetime as dt
import obligation
import clause

def normalised_date(due_date):
    if due_date is None:
        return {"due_date": None, "normalised_due_date": None, "date_status": None}

    dateformats = ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%B %d, %Y", "%d %B %Y", "%b %d, %Y", "%d %b %Y"]
    
    for fmt in dateformats:
        try:
            dateobj = dt.datetime.strptime(due_date, fmt)
            return {
                "due_date": due_date,
                "normalised_due_date": dateobj.strftime("%Y-%m-%d"),
                "date_status": "Normalised"
            }
        except ValueError:
            continue
    return {"due_date": due_date, "normalised_due_date": None, "date_status": "Unrecognised"}


def evidence(obligation, clause):
    matching_clause=None
    if obligation.source==clause.c_id:
        text = clause.text
        matching_clause = clause
    else:
        matching_clause=None
    if matching_clause==None:
        return {"evidence_found": False, "evidence_text": None}
    else:
        return {"evidence_found": True, "evidence_text": text}

def confidence(obligation, evidence):
    