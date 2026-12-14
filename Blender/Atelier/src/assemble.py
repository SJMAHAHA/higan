from pathlib import Path
basepath=Path(__file__).resolve().parent
for mod in ['sculpt','pelvis','hand','display','finish']:
    p=basepath/(mod+'.py')
    exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),globals())

