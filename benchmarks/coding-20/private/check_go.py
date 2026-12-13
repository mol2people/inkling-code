import os, shutil, tempfile, subprocess
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
    for i,name in [('04','Fingerprint'),('06','Quotas'),('11','Windows'),('16','Common')]:
        shutil.copyfile('pilot/'+i+'.go',d+'/answer.go')
        src=Path('check_test.go').read_text()
        body=src.split('func Test'+name,1)[1].split('func Test',1)[0]
        Path(d+'/answer_test.go').write_text('package bench\nimport "testing"\n'+('import "reflect"\n' if i=='16' else '')+'func Test'+name+body)
        print(i,flush=True)
        subprocess.run(['go','test','answer.go','answer_test.go'],cwd=d,env=dict(os.environ,GOCACHE='/private/tmp/gc20-go-cache',GOPROXY='off'),timeout=90)
