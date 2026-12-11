import re
def canon(a):
    s=a.lower()
    s=re.sub(r'^(\*\*)?\s*final answer\s*[:\-]?\s*','',s)
    s=s.replace('\\left','').replace('\\right','').replace('\\,','').replace('\\ ','').replace('$','').replace('**','')
    s=re.sub(r'\\(?:d|t)?frac\{([^{}]*)\}\{([^{}]*)\}',r'(\1)/(\2)',s)
    s=re.sub(r'\\sqrt\{([^{}]*)\}',r'√(\1)',s); s=s.replace('\\sqrt','√').replace('sqrt','√')
    s=s.replace('\\times','×').replace('\\cdot','×').replace('*','×').replace('\\pi','π').replace('pi','π').replace('\\text','').replace('\\mathrm','')
    s=s.replace('{','').replace('}','').replace('\\','')
    s=re.sub(r'\b(cm|mm|km|m|units?|sq|square|cubic|degrees?|rs\.?|rupees|°)\b','',s)
    s=s.replace('²','^2').replace('³','^3').replace('°','')
    s=re.sub(r'\(([0-9a-zπ√.]+)\)',r'\1',s)
    s=re.sub(r'[\s\.]+$','',s); s=re.sub(r'\s+','',s)
    return s
