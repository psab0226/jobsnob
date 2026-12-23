import json
skill='.agents/skills/resume-pdf/SKILL.md'
def agent(name,description,body):
    fields=dict(name=name,description=description,developer_instructions='Read-only assignment. Do not modify files or use external connections. '+body)
    return f'.codex/agents/{name}.toml',''.join(k+' = '+json.dumps(v,ensure_ascii=False)+'\n' for k,v in fields.items()).encode()
