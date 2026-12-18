t=open('/tmp/claude-0/s/385505217711/scratchpad/template.html').read()
t=t.replace('__DATA__',open('/tmp/claude-0/s/385505217711/scratchpad/data.json').read()).replace('__HSL__',open('/tmp/claude-0/s/385505217711/scratchpad/hsl.txt').read()).replace('__HSD__',open('/tmp/claude-0/s/385505217711/scratchpad/hsd.txt').read())
open('/home/user/sierra_rivers/index.html','w').write(t)
