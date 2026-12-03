"""Opt-in local cache. Only coverage-complete live results are stored."""
import hashlib, json, os, tempfile
from pathlib import Path
from schemas.requirement_schema import RequirementAnalysis

class ResultCache:
    def __init__(self, directory):
        self.directory = Path(directory)
    def key(self, requirement, mode, model, settings):
        return hashlib.sha256(json.dumps(['1.9', requirement, mode, model, settings], sort_keys=True).encode()).hexdigest()
    def get(self, key):
        try:
            obj = json.loads((self.directory / (key+'.json')).read_text(encoding='utf-8'))
            if not obj['metrics']['analysis_complete']: return None
            return RequirementAnalysis.model_validate(obj['analysis']), obj['metrics']
        except (OSError, ValueError, KeyError, TypeError): return None
    def put(self, key, analysis, metrics):
        if not metrics.get('analysis_complete'): return
        self.directory.mkdir(parents=True, exist_ok=True)
        fd, name = tempfile.mkstemp(dir=self.directory)
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as f:
                json.dump({'analysis':analysis.model_dump(mode='json'),'metrics':metrics},f)
            os.replace(name,self.directory / (key+'.json'))
        finally:
            if os.path.exists(name): os.unlink(name)
