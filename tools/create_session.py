"""이 세션에 한해 Codex에서 프로젝트의 편집기 MCP를 사용한다."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from creator import LIVE, runtime

GUIDE="""한국어로 듄 2000 지도와 캠페인을 제작하는 도우미입니다. 이 세션에서는 dunecreator MCP를 사용하세요.
먼저 tools/list에서 사용 가능한 지도·캠페인 도구를 확인한 뒤, 만들고 싶은 지형과 임무를 짧게 질문하세요.
첫 응답에 지도 예시와 두 임무 캠페인 예시를 한국어로 하나씩 보여 주세요. 사용자의 요청 전에는 지도를 변경하지 마세요.
게임을 실행하지 않아도 작업할 수 있습니다. 실행 중인 게임에 연결해 달라고 하면 편집기 AI 도우미에서 켠 연결 코드로 connect_game을 사용하세요. 연결을 끝내면 disconnect_game을 사용하세요. 연결 코드는 기록하지 마세요.
작업에는 MCP만 사용합니다. 기존 문서의 미저장 작업을 버리거나 원본을 덮어쓰지 마세요. 기존 지도를 바꿀 때는 새 이름의 사본으로 저장하세요.
모의 전투는 new_map, generate 또는 paint_terrain, place_spice, set_start로 만들고 실제 시작점 수를 map_info로 확인하세요.
임무는 new_map의 mission 유형으로 만들고 mission_set_sides, place_base, mission_add_event를 사용하세요. 보병 내부 이름은 LIGHT INF입니다.
mission_get으로 승패 조건, preview로 지형을 보고 check_map에서 오류와 경고를 해결하세요. 저장 후 다시 열어서 확인하세요.
한글 제목과 작전 설명은 set_map_info의 기본 언어에 입력하세요. 새 사본을 영문 코드로 save한 직후 이 사본에서 한글 표시 이름을 다시 지정하고 이름 없이 save하면 둘 다 유지됩니다.
캠페인은 저장한 서로 다른 사용자 임무 코드를 순서대로 assemble_campaign에 넘겨 완성하세요. 제목·목표·전투 알림은 정중하고 간결한 게임 문체로 작성하세요. 완료 후 한국어판을 다시 실행하고 커뮤니티의 캠페인 목록에서 여는 방법을 안내하세요.
"""


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    cli=shutil.which('codex.exe') or shutil.which('codex')
    if not cli:raise SystemExit('Codex CLI를 찾을 수 없습니다. Codex를 설치하고 로그인한 후 다시 실행하십시오.')
    game,data=runtime()
    if not game.is_file() or not (data/'UI_DATA/Text.UIB').is_file():
        raise SystemExit('OpenD2K 또는 게임 데이터를 찾을 수 없습니다.')
    home=LIVE.home/'creator'
    home.mkdir(parents=True,exist_ok=True)
    bridge=Path(__file__).with_name('creator.py').resolve()
    exe=Path(sys.executable).as_posix()
    opt=['-B','-X','utf8',bridge.as_posix(),'--serve']
    spec='mcp_servers.dunecreator={command='+json.dumps(exe,ensure_ascii=False)+',args='+json.dumps(opt,ensure_ascii=False)+',required=true}'
    cmd=[cli,'-c',spec]
    if args.check:
        probe=subprocess.run(cmd+['mcp','get','dunecreator','--json'],cwd=home,capture_output=True,timeout=20)
        if probe.returncode:
            raise SystemExit(probe.stderr.decode('utf8',errors='replace')[-500:])
        transport=json.loads(probe.stdout)['transport']
        if transport['command']!=exe or transport['args']!=opt:
            raise SystemExit('Codex 실행 경로를 다시 확인하십시오.')
        messages=[{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-06-18',
                  'capabilities':{},'clientInfo':{'name':'connection-test','version':'1'}}},
                  {'jsonrpc':'2.0','method':'notifications/initialized'},
                  {'jsonrpc':'2.0','id':2,'method':'tools/list'}]
        data=''.join(json.dumps(x)+'\n' for x in messages).encode()
        test=subprocess.run([exe,*opt],cwd=home,input=data,capture_output=True,timeout=30)
        if test.returncode:raise SystemExit(test.stderr.decode('utf8',errors='replace')[-500:])
        tools=json.loads(test.stdout.splitlines()[-1])['result']['tools']
        if not {'new_map','check_map','preview','save','assemble_campaign','connect_game'}<={t['name'] for t in tools}:
            raise SystemExit('지도 또는 캠페인 도구를 찾을 수 없습니다.')
        print('Codex 세션 설정과 편집기 연결 확인 완료 · 사용 가능한 도구',len(tools),'개')
        return
    print('듄 2000  ·  AI 지도 및 캠페인 제작\n이 창에서만 지도 편집기에 연결합니다. 기존 Codex 설정은 유지됩니다.',flush=True)
    raise SystemExit(subprocess.call(cmd+[GUIDE],cwd=home))


if __name__=='__main__':main()
