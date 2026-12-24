"""Validated local wardrobe commands, completed only by original-client receipts."""
import asyncio
from datetime import datetime
import json
from pathlib import Path
import re
import time
import uuid
from native_control import CHARACTERS

CATALOG = Path(__file__).with_name('wardrobe_catalog.json')


def catalog():
    return json.loads(CATALOG.read_text(encoding='utf-8'))


def validate_change(payload, data):
    if not isinstance(payload, dict) or set(payload)-{'character','cloth','hair','color','reset'}:
        raise ValueError('换装请求含未知字段')
    character = payload.get('character')
    if character not in data:
        raise ValueError('角色没有可用服装目录')
    reset = payload.get('reset', False)
    if not isinstance(reset, bool):
        raise ValueError('恢复默认必须为开关值')
    values = {'character': character, 'reset': reset}
    for kind in ('cloth', 'hair'):
        value = payload.get(kind, '')
        if not isinstance(value, str): raise ValueError('服装或发型ID无效')
        allowed = {x['id'] for x in data[character][kind] if x['available']}
        if value and value not in allowed: raise ValueError('服装或发型不属于当前角色，或本地资源尚未确认')
        values[kind] = value
    color = payload.get('color', '')
    if not isinstance(color, str) or (color and not re.fullmatch(r'#[0-9a-fA-F]{6}', color)):
        raise ValueError('发色必须为六位颜色值')
    if reset and (values['cloth'] or values['hair'] or color): raise ValueError('恢复默认不能同时指定服装或颜色')
    if not reset and not (values['cloth'] or values['hair'] or color): raise ValueError('请选择要更换的服装、发型或发色')
    values['color'] = color.upper()
    return values


class WardrobeControl:
    def __init__(self, native):
        self.native = native
        self.directory = native.directory

    def state(self):
        try:
            data = json.loads((self.directory/'wardrobe-state.json').read_text(encoding='utf-8-sig'))
            age = time.time()-datetime.fromisoformat(data['at'].replace('Z','+00:00')).timestamp()
            if age < -5 or age > 4: return {'ready':False,'error':'原客户端换装状态尚未更新'}
            return data
        except (OSError, ValueError, KeyError):
            return {'ready':False,'error':'请等待原客户端角色加载完成'}

    async def execute(self, payload, timeout=32):
        values = validate_change(payload, catalog())
        async with self.native.lock:
            state = self.state()
            if not state.get('ready') or state.get('scene') != CHARACTERS[values['character']]:
                raise ValueError('角色已改变或尚未加载，请刷新换装页面')
            if state.get('busy'): raise ValueError('上一项换装尚未完成，请稍候')
            if values['color'] and not state.get('color_supported'): raise ValueError('当前发型没有可调发色组件，请先更换发型')
            identifier=uuid.uuid4().hex
            self.directory.mkdir(parents=True, exist_ok=True)
            path=self.directory/'wardrobe-command.json'
            temp=path.with_suffix('.tmp')
            temp.write_text(json.dumps({'id':identifier,**values}),encoding='utf-8');temp.replace(path)
            deadline=time.monotonic()+timeout
            try:
                while time.monotonic()<deadline:
                    try:
                        result=json.loads((self.directory/'wardrobe-result.json').read_text(encoding='utf-8-sig'))
                        if result.get('id')==identifier:
                            if not result.get('completed'): raise ValueError(result.get('error','原客户端换装未完成'))
                            return result
                    except (OSError,json.JSONDecodeError): pass
                    await asyncio.sleep(.1)
                # Request an identity-bound cancellation; the helper checks before saving.
                (self.directory/'wardrobe-cancel.txt').write_text(identifier,encoding='ascii')
                raise TimeoutError('换装超时，已请求停止并回退；请刷新查看实际服装')
            finally:
                try:
                    if json.loads(path.read_text(encoding='utf-8')).get('id')==identifier:path.unlink()
                except (OSError,ValueError):pass
