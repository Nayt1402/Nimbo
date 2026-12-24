from pathlib import Path
root=Path('payload')
assert (root/'Nimbo.exe').is_file()
with open('remove.nsh','w',encoding='utf-8') as f:
    for p in sorted(root.rglob('*'),reverse=True):
        name=str(p.relative_to(root)).replace('/','\\')
        print(('Delete' if p.is_file() else 'RMDir')+' "$INSTDIR\\'+name+'"',file=f)
