"""Conservative line filtering for structured BRDs; retain unrecognized prose."""
import re
ID = re.compile(r'^\s*(?:FR|NFR|BR|REQ|AC|US)[- ]?\d+\s*[:|.\-]?\s*', re.I)
HEAD = re.compile(r'^(?:business objective|functional requirements?|non.functional requirements?|business rules?|acceptance criteria|additional requirements?|requirements?|scope|overview|introduction|assumptions|dependencies|document title)$',re.I)
def strip_id(text):
    return ID.sub('',text)
def source_units(source):
    units, excluded = [], []
    lines = [x.strip() for x in source.splitlines() if x.strip()]
    structured = any(ID.match(x) for x in lines)
    section = ''
    for i,line in enumerate(lines):
        heading = re.sub(r'^\d+\.\s*','',line).strip().rstrip(':')
        if HEAD.fullmatch(heading):
            section=heading.lower(); excluded.append({'source':line,'reason':'section heading'}); continue
        reason = None
        if re.fullmatch(r'\d+[.)]?',line): reason='section number'
        elif re.fullmatch(r'(?:ID|Requirement ID)\s*\|\s*(?:Rule|Description|Requirement)',line,re.I): reason='table header'
        elif re.search(r'\b(?:sample QA fixture|business requirements document)\b',line,re.I) and not ID.match(line) and not re.search(r'\b(?:shall|must)\b',line,re.I): reason='document metadata'
        elif re.match(r'^AC[- ]?\d+\b',line,re.I) or (section=='acceptance criteria' and re.match(r'^Given\b',line,re.I)): reason='source acceptance criterion (not a requirement)'
        elif structured and section=='business objective' and not ID.match(line) and not re.search(r'\b(?:shall|must)\b',line,re.I): reason='business objective'
        elif structured and i==0 and len(line.split())<=10 and not ID.match(line) and not re.search(r'\b(?:shall|must|can|want|should)\b',line,re.I): reason='candidate document title'
        if reason: excluded.append({'source':line,'reason':reason}); continue
        parts=[line] if ID.match(line) else re.split(r'(?<=[.!?])\s+|;\s*|\band\s+(?=(?:apply|add|validate|calculate|identify|send|display|allow)\b)',line,flags=re.I)
        units.extend(p.strip() for p in parts if p.strip())
    return list(dict.fromkeys(units)), excluded
