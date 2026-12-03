"""Repeatable source-only heuristic, not an expert quality assessment."""
import re

def source_score(source):
    s = ' '.join(source.lower().split())
    rules = [
        ('Clarity',20, [r'\b(?:shall|must|can|should|will)\b', r'\b(?:customer|user|system|member|provider|administrator|patient)s?\b']),
        ('Completeness',25,[r'\b(?:when|before|after|during|if)\b',r'\b(?:invalid|error|fail|reject|exception)\w*\b',r'\b(?:eligible|eligibility|premium|role|permission)\b']),
        ('Testability',20,[r'\b(?:shall|must|can)\b',r'\d|\b(?:display|return|calculate|validate|add|apply|identify)\w*\b']),
        ('Business rules',15,[r'\b(?:maximum|minimum|limit|eligible|premium|only)\b',r'\d']),
        ('Consistency signals',10,[r'\S',r'^(?!.*\b(?:tbd|to be determined|contradiction)\b).+$']),
        ('Acceptance criteria definition',10,[r'\bgiven\b',r'\bwhen\b.*\bthen\b'])]
    breakdown=[]
    for name, maximum, patterns in rules:
        hits=sum(bool(re.search(p,s)) for p in patterns)
        breakdown.append({'dimension':name,'points':round(maximum*hits/len(patterns)), 'maximum':maximum,'signals_matched':f'{hits}/{len(patterns)}'})
    return {'score':sum(x['points'] for x in breakdown),'breakdown':breakdown,'method':'Source structure signals v1 (legacy lexical rubric); semantic completeness is not measured.'}
