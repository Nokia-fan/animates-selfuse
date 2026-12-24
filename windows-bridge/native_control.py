"""Whitelisted original Unity actions with observed completion, not UI optimism."""
import asyncio
from datetime import datetime,timezone
import json
from pathlib import Path
import time
import uuid

VIEWS={'transparent':'Compact','background':'CompactWithBackground','pip':'PictureInPicture','enlarged':'FullScreen','holographic':'Holographic'}
CHARACTERS={'yuki_01':'Yuki',**{'local_'+n.lower():n for n in ('Ani','Mika','Nixie','Bot','Raccoon','Jareth','Valentine')}}


class NativeControl:
    def __init__(self,directory):
        self.directory=Path(directory);self.lock=asyncio.Lock()

    async def execute(self,action,value,timeout=35):
        choices=VIEWS if action=='view' else CHARACTERS if action=='character' else {}
        if value not in choices:raise ValueError('不支持的原生操作')
        async with self.lock:
            self.directory.mkdir(parents=True,exist_ok=True)
            identifier=uuid.uuid4().hex;started=time.time()
            path=self.directory/'native-command.json'
            temp=path.with_suffix('.tmp');temp.write_text(json.dumps({'id':identifier,'action':action,'value':value}),encoding='utf-8');temp.replace(path)
            deadline=time.monotonic()+timeout
            try:
                while time.monotonic()<deadline:
                    try:
                        ack=json.loads((self.directory/'native-command-result.json').read_text(encoding='utf-8-sig'))
                        snapshot=json.loads((self.directory/'native-state.json').read_text(encoding='utf-8-sig'))
                        if ack.get('id')==identifier:
                            if not ack.get('dispatched'):raise ValueError('原客户端未接受此操作')
                            observed=datetime.fromisoformat(snapshot['at'].replace('Z','+00:00')).timestamp()
                            settled=action!='view' or (snapshot.get('view_phase')=='Steady' and snapshot.get('applied_view')==choices[value])
                            if settled and observed>=started+.4 and snapshot.get('view_mode' if action=='view' else 'scene')==choices[value] and snapshot.get('scene_initialized'):
                                return {'completed':True,'native_state':snapshot}
                    except (OSError,KeyError,json.JSONDecodeError):pass
                    await asyncio.sleep(.1)
                raise TimeoutError('原生操作未在时限内完成，请查看实际角色窗口')
            finally:
                # Cancel only our unconsumed command; never a subsequent one.
                try:
                    if json.loads(path.read_text(encoding='utf-8')).get('id')==identifier:path.unlink()
                except (OSError,ValueError):pass
