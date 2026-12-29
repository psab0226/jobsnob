skills='.claude/skills'
def agent(name,description,body):
    tools='Read, WebSearch, WebFetch' if name=='research-eligibility' else 'Read'
    return f'.claude/agents/{name}.md',f'---\nname: {name}\ndescription: {description}\ntools: {tools}\nmodel: inherit\n---\n{body}'.encode()
