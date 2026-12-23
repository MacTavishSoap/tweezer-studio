import sys,os,tempfile,json,subprocess,shutil,hashlib
from pathlib import Path
os.environ["PYTHONDONTWRITEBYTECODE"]="1"
os.environ["PYTHONUTF8"]="1"
sys.dont_write_bytecode=True
S=Path(__file__).resolve().parents[1]/".dsh"/"skills"/"tweezer-design"
sys.path.insert(0,str(S/'scripts'))
from registered import MODELS,INDEX,box_in_window
def check(cmd,match=None):
    r=subprocess.run([sys.executable,*map(str,cmd)],capture_output=True,text=True,encoding="utf-8")
    if match: assert match in r.stderr,r.stderr
    else: assert r.returncode==0,(r.stdout,r.stderr)
    return r.stdout
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
slots=[
[[683,367,255,42],[491,367,479,40],[520,369,132,33],[740,368,211,38]],
[[695,530,240,43],[467,529,482,45],[451,530,212,40],[795,531,151,38]],
[[600,685,197,42],[538,691,349,31],[500,695,123,33],[715,686,191,36]]]
s=S/'scripts/studio.py'
coll=S/'scripts/collection.py'
with tempfile.TemporaryDirectory() as temp:
    d=Path(temp)
    reports=[]
    mock=d/'test-mask.svg'
    mock.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="150" height="40"><rect x="10" y="10" width="120" height="20" fill="#582323"/></svg>')
    subprocess.run(['inkscape',mock,'-o',d/'fixture.png'],check=True,capture_output=True)
    for (key,m),boxes in zip(MODELS.items(),slots):
        for z in boxes: assert box_in_window(z,m["window"]),(key,z)
        j=d/key
        check([s,'new',j,'--model',key,'--theme','花枝'])
        b=read(S/'assets/demo/brief.json')
        b['geometry']=m['direction']
        for l,z in zip([l for v in b['variants'] for l in v['layers']],boxes): l['box']=z
        b['variants'][0]['layers'][0]['box']=[300,300,45,30]
        write(j/'brief.json',b)
        check([s,'plan',j],'试排区')
        b['variants'][0]['layers'][0]['box']=boxes[0]
        write(j/'brief.json',b)
        c=read(Path(check([s,'plan',j]).strip()))
        shutil.copyfile(S/'assets/ink.png',j/c['tasks'][0]['output'])
        check([s,'choose',j,'A','--reason','自动化检测专用占位图'])
        t=read(j/'selection.json')['tasks'][0]
        shutil.copyfile(d/'fixture.png',j/t['output'])
        check([s,'proof',j])
        r=next(j.glob('proofs/*/report.json'))
        assert not list(j.glob('proofs/*/*.pdf'))
        assert read(r)['status']=='REVIEW_ONLY'
        reports.append(r)
        print(key,'OK',flush=True)
    check([coll,d/'bad',*reports[::-1]],'顺序')
    print(check([coll,d/'three',*reports]))
    print('OK 三款套版及错误顺序拦截')
