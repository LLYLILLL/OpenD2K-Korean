"""공식 편집기 MCP를 연결하고 사용자가 저장한 임무의 사본으로 캠페인을 구성한다."""
import argparse
import configparser
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

PORTABLE=Path(__file__).resolve().parents[1]/'.local/portable'

PACKAGE = {
    'name':'assemble_campaign',
    'description':('저장한 사용자 임무를 순서대로 검사하고 사본을 새 한국어 캠페인으로 묶습니다. '
        '먼저 임무마다 new_map, mission_set_sides, place_base, mission_add_event, set_map_info, check_map, save를 사용하십시오. '
        'map은 list_maps가 반환한 사용자 지도 코드입니다. 선택한 임무의 승패 조건, 지형, 부대와 전투 알림을 유지합니다. '
        '게임을 다시 실행하면 커뮤니티의 캠페인에 표시됩니다.'),
    'inputSchema':{'type':'object','required':['title','missions'],'additionalProperties':False,'properties':{
        'title':{'type':'string','description':'캠페인 이름'},
        'missions':{'type':'array','minItems':2,'maxItems':99,'items':{
            'type':'object','required':['map','title'],'additionalProperties':False,'properties':{
                'map':{'type':'string','description':'저장한 사용자 임무의 코드'},
                'title':{'type':'string','description':'번호를 제외한 임무 이름'},
                'briefing':{'type':'string','description':'작전 설명과 목표. 생략하면 저장된 설명을 사용합니다.'}}}}}}}


@dataclass(frozen=True)
class Workspace:
    home: Path

    @property
    def maps(self):
        return self.home/'UserData/usermaps'

    @property
    def stories(self):
        return self.home/'campaigns'


LIVE=Workspace(PORTABLE/'KoreanReview')


def runtime():
    # 지도 제작도 게임과 동일한 승인 버전의 공식 MCP와 게임 자료를 사용한다.
    if any((PORTABLE/'manager'/n).is_file() for n in ('active.json','last.json')):
        if __package__:
            from . import portable
        else:
            import portable
        state=portable.read_state()
        for name in state['history']:
            try:
                slot,doc=portable.inspect_slot(name)
            except (OSError,ValueError,portable.Blocked):
                continue
            return slot/'game/d2k.exe',portable.base_paths(slot,doc)['data']
        raise RuntimeError('한국어판 관리자에서 버전을 복구하십시오.')
    return (PORTABLE/'OpenD2K-0.0.7-windows-x64/d2k.exe',
            PORTABLE/'GruntMods/Dune 2000 Gruntmods Edition 1.6.7/Dune 2000/data')


def send(stream,message):
    stream.write((json.dumps(message,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'))
    stream.flush()


class Editor:
    def __init__(self,proc):
        self.proc=proc
        self.next_id=0

    def exchange(self,msg):
        send(self.proc.stdin,msg)
        if 'id' not in msg:return None
        line=self.proc.stdout.readline()
        if not line:raise RuntimeError('공식 지도 편집기 연결이 끊어졌습니다.')
        result=json.loads(line)
        if result.get('id')!=msg['id']:raise RuntimeError('편집기 응답 번호 불일치')
        return result

    def request(self,method,params):
        self.next_id+=1
        response=self.exchange(dict(jsonrpc='2.0',id=self.next_id,method=method,params=params))
        if 'error' in response:raise ValueError(response['error'].get('message','편집기 요청 실패'))
        result=response['result']
        if result.get('isError'):raise ValueError(result['content'][0]['text'])
        return result

    def call(self,tool,**params):
        result=self.request('tools/call',{'name':tool,'arguments':params})
        return result['content'][0]['text']


@contextmanager
def editor(space,initialize=True):
    space.maps.mkdir(exist_ok=True,parents=True)
    # OpenD2K는 이 경로에서 실행 중인 편집기의 editor-link.txt를 찾는다.
    profile=space.home/'UserData'
    work=space.home/'creator'
    work.mkdir(exist_ok=True,parents=True)
    exe,data=runtime()
    args=[exe,'--mcp','--data',data,'--user-maps-dir',space.maps,
          '--user-dir',profile,'--saves-dir',profile/'saves']
    with subprocess.Popen(args,cwd=work,env={**os.environ,'D2K_PREF_DIR':str(profile)},
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=sys.stderr) as proc:
        try:
            host=Editor(proc)
            if initialize:
                host.request('initialize',{'protocolVersion':'2025-06-18','capabilities':{},
                              'clientInfo':{'name':'ko-creator','version':'1'}})
                host.exchange(dict(jsonrpc='2.0',method='notifications/initialized'))
            yield host
        finally:
            proc.stdin.close()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.terminate()


def title(value):
    if not isinstance(value,str) or not value.strip() or ' - ' in value or re.search(r'[\x00-\x1f_]',value):
        raise ValueError('제목은 한 줄로 입력하고 밑줄과 공백으로 둘러싼 붙임표는 제외하십시오.')
    return value.strip()


def source_files(space,code):
    if not isinstance(code,str) or not re.fullmatch('[A-Z0-9_-]+',code) or code in ('-','_'):
        raise ValueError('list_maps의 지도 코드를 입력하십시오.')
    root=space.maps.resolve(strict=True)
    directory=root/code/'data/Missions'
    files={}
    for ext in ('MAP','MIS','ini'):
        name=('_' if ext=='MIS' else '')+code+'.'+ext
        path=directory/name
        if path.resolve(strict=True)!=path or not path.is_file():
            raise ValueError('작업 폴더에 직접 저장한 임무만 사용할 수 있습니다.')
        files[ext]=path.read_bytes()
    return files


def mission_text(raw,name,briefing):
    ini=configparser.ConfigParser(interpolation=None,delimiters=('=',))
    ini.optionxform=str
    ini.read_string(raw.decode('utf-8-sig'))
    if ini.get('OpenD2K','Kind',fallback='')!='Mission' or ini.get('OpenD2K','Playable',fallback='')!='Yes':
        raise ValueError('실행할 수 있는 임무만 추가할 수 있습니다.')
    if briefing is None:briefing=ini.get('Basic','Briefing',fallback='')
    if not isinstance(briefing,str) or not briefing.strip() or '\x00' in briefing:
        raise ValueError('각 임무에 작전 설명과 목표를 입력하십시오.')
    ini['Basic']['Name']=name
    ini['Basic']['Briefing']='_'.join(briefing.strip().splitlines())
    from io import StringIO
    out=StringIO()
    ini.write(out,space_around_delimiters=False)
    return out.getvalue().encode('utf8')


def assemble(space,title_text,missions):
    series=title(title_text)
    if not isinstance(missions,list) or not 2<=len(missions)<=99:
        raise ValueError('임무를 순서대로 2~99개 지정하십시오.')
    # 별도 프로세스에서 다시 열어 현재 편집 중인 지도와 실행 중인 게임에 영향을 주지 않는다.
    pieces=[]
    with editor(space) as host:
        for n,item in enumerate(missions,1):
            if not isinstance(item,dict):raise ValueError('임무 목록 형식을 확인하십시오.')
            code=item['map']
            name=f'{series} - 임무 {n} · '+title(item['title'])
            files=source_files(space,code)
            host.call('open_map',name=code)
            check=host.call('check_map')
            if not check.startswith('Check map: 0 error(s), 0 warning(s) - playable.'):
                raise ValueError(f'임무 {n}의 검사 결과를 확인하십시오. '+check)
            if files!=source_files(space,code):raise ValueError('검사 중에 지도가 바뀌었습니다. 저장 후 다시 시도하십시오.')
            files['ini']=mission_text(files['ini'],name,item.get('briefing'))
            pieces.append(files)
    # 같은 입력은 같은 폴더를 가리킨다. 수정본은 별도 진행도와 함께 저장한다.
    digest=hashlib.sha256()
    for files in pieces:
        for ext in ('MAP','MIS','ini'):digest.update(hashlib.sha256(files[ext]).digest())
    token=digest.hexdigest()[:10]
    ids=['K'+token.upper()+f'{n:02d}' for n in range(1,len(pieces)+1)]
    folder='story_'+token
    target=space.stories/folder
    payload={'campaign.ini':b'[Campaign]\nAllMissionsOpen=No\n'}
    for stem,files in zip(ids,pieces):
        payload.update({stem+'.'+ext:data for ext,data in files.items()})
    space.stories.mkdir(exist_ok=True,parents=True)
    if target.exists():
        if not all((target/k).is_file() and (target/k).read_bytes()==v for k,v in payload.items()):
            raise ValueError('기존 제작본이 변경되어 보존했습니다. 제목이나 임무 내용을 변경해 새로 만드십시오.')
    else:
        with TemporaryDirectory(dir=space.stories,prefix='.draft-') as tmp:
            stage=Path(tmp)/folder
            stage.mkdir()
            for k,v in payload.items():(stage/k).write_bytes(v)
            stage.rename(target)
    return {'title':series,'folder':folder,'missions':ids,
            'message':'게임을 다시 실행하고 커뮤니티에서 캠페인을 여십시오. 임무를 완수하면 다음 임무가 열립니다.'}


def dispatch(host,space,msg):
    method=msg.get('method')
    params=msg.get('params') or {}
    if method=='tools/call' and params.get('name')==PACKAGE['name']:
        try:
            args=params['arguments']
            story=assemble(space,args['title'],args['missions'])
            content=json.dumps(story,ensure_ascii=False)
            failed=False
        except (ValueError,KeyError,TypeError,OSError,RuntimeError,configparser.Error) as e:
            content='캠페인 구성 실패 — '+str(e)
            failed=True
        return dict(jsonrpc='2.0',id=msg['id'],result={'content':[dict(type='text',text=content)],'isError':failed})
    reply=host.exchange(msg)
    if method=='tools/list' and reply and 'result' in reply:
        reply['result']['tools'].append(PACKAGE)
    return reply


def serve(space):
    with editor(space,initialize=False) as host:
        for line in sys.stdin.buffer:
            if not line.strip():continue
            try:
                msg=json.loads(line)
                reply=dispatch(host,space,msg)
            except (ValueError,KeyError,TypeError,AttributeError):
                reply=dict(jsonrpc='2.0',id=None,error=dict(code=-32600,message='잘못된 MCP 요청입니다.'))
            if reply is not None:send(sys.stdout.buffer,reply)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serve',action='store_true',required=True)
    parser.parse_args()
    serve(LIVE)
