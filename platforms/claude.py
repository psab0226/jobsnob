skill='.claude/skills/resume-pdf/SKILL.md'
def agent(name,description,body):
    return f'.claude/agents/{name}.md',f'---\nname: {name}\ndescription: {description}\ntools: Read\nmodel: inherit\n---\n{body}'.encode()
