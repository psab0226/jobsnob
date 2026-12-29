import json
skills='.agents/skills'
def agent(name,description,body):
    restriction=('Read-only assignment. Public read-only research is permitted only with applicant authorization and available tools; never use private account connections or transmit applicant data. ' if name=='research-eligibility' else 'Read-only assignment. Do not modify files or use external connections. ')
    fields=dict(name=name,description=description,developer_instructions=restriction+body)
    return f'.codex/agents/{name}.toml',''.join(k+' = '+json.dumps(v,ensure_ascii=False)+'\n' for k,v in fields.items()).encode()
