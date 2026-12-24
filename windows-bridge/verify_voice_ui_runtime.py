"""Whitelisted in-app probes: native geometry/activity; never enable a mic."""
import asyncio
import datetime
import json
from pathlib import Path
import uuid

WORK=Path(__file__).resolve().parent
RUNTIME=WORK/'mod_runtime'


async def command(operation):
    ident=uuid.uuid4().hex;path=RUNTIME/'voice-ui-probe.json'
    temp=path.with_suffix('.tmp');temp.write_text(json.dumps({'id':ident,'operation':operation}),encoding='utf-8');temp.replace(path)
    end=asyncio.get_running_loop().time()+8
    while asyncio.get_running_loop().time()<end:
        try:
            result=json.loads((RUNTIME/'voice-ui-result.json').read_text(encoding='utf-8-sig'))
            if result.get('id')==ident:
                if not result['ok']:raise RuntimeError(operation+': '+result.get('error_type','failed'))
                return result['windows']
        except (FileNotFoundError,json.JSONDecodeError):pass
        await asyncio.sleep(.1)
    raise RuntimeError(operation+': native acknowledgement timeout')


async def main():
    result={'scope':'actual Unity main-thread/window probes with synthetic local activity; no microphone, model or STT/TTS call',
        'checks':{},'states':[]}
    try:
        await command('continuous-thinking');await asyncio.sleep(.95)
        state=json.loads((RUNTIME/'native-state.json').read_text(encoding='utf-8-sig'));result['states'].append(state)
        active=state.get('activity_diagnostics',{}).get('active',[])
        result['checks']['continuous_thinking_no_phone']=state['activity_state']=='thinking' and state['activity_parameter'] not in ('phone','typing') and 'phone' not in active
        result['hint_source']=state.get('activity_diagnostics',{}).get('hint_source')
        result['hint_shown']=bool(state.get('activity_diagnostics',{}).get('hint'))
        await command('continuous-listening');await asyncio.sleep(.6)
        state=json.loads((RUNTIME/'native-state.json').read_text(encoding='utf-8-sig'));result['states'].append(state)
        result['checks']['continuous_listening_no_phone']=state['activity_state']=='listening' and state['activity_parameter'] not in ('phone','typing')
        await command('activity-idle')
        await command('diary-open');await asyncio.sleep(.8)
        original=(await command('snapshot'))['diary'];result['diary_original']=original
        await command('diary-maximize');await asyncio.sleep(.3)
        maximized=(await command('snapshot'))['diary'];result['diary_maximized']=maximized
        result['checks']['diary_maximized']=maximized['maximized'] and maximized['width']>original['width'] and maximized['height']>original['height']
        await command('diary-hide');await asyncio.sleep(.2)
        result['checks']['diary_hidden_not_closed']=(await command('snapshot'))['diary']['visible'] is False
        await command('diary-open');await asyncio.sleep(.2)
        result['checks']['diary_reopened']=(await command('snapshot'))['diary']['visible'] is True
        await command('diary-maximize');await asyncio.sleep(.2)
        restored=(await command('snapshot'))['diary'];result['diary_restored']=restored
        result['checks']['diary_restored']=not restored['maximized'] and (restored['width'],restored['height'])==(original['width'],original['height'])
        await command('input-open');await asyncio.sleep(1)
        # The user's real continuous mode may already auto-collapse the window.
        # Establish an explicit expanded geometry before comparing dimensions.
        await command('input-expand');await asyncio.sleep(.3)
        expanded=(await command('snapshot'))['input'];result['input_original']=expanded
        await command('input-compact');await asyncio.sleep(.4)
        compact=(await command('snapshot'))['input'];result['input_compact']=compact
        result['checks']['input_really_shrinks']=compact['width']<expanded['width'] and compact['height']<expanded['height'] and compact['visible']
        await command('input-expand');await asyncio.sleep(.3)
        expanded=(await command('snapshot'))['input'];result['input_expanded']=expanded
        result['checks']['input_expands']=expanded['width']>compact['width'] and expanded['height']>compact['height']
        deltas=[]
        for _ in range(3):
            await command('input-compact');await asyncio.sleep(.15)
            deltas.append((await command('snapshot'))['input']['anchor_delta_x'])
            await command('input-expand');await asyncio.sleep(.15)
            deltas.append((await command('snapshot'))['input']['anchor_delta_x'])
        result['checks']['repeated_toggle_no_horizontal_drift']=all(x==0 for x in deltas)
        result['anchor_deltas']=deltas
        await command('input-compact');await asyncio.sleep(.3)
        initial=(await command('snapshot'))['input']
        await command('input-test-move');await asyncio.sleep(.8)
        moved=(await command('snapshot'))['input']
        result['checks']['completed_drag_position_accepted']=(initial['left'],initial['top'])!=(moved['left'],moved['top'])
        await asyncio.sleep(.8)
        held=(await command('snapshot'))['input']
        result['checks']['moved_position_not_reset_by_tick']=(held['left'],held['top'])==(moved['left'],moved['top'])
        await command('input-expand');await asyncio.sleep(.3)
        await command('input-compact');await asyncio.sleep(.3)
        folded=(await command('snapshot'))['input']
        result['checks']['fold_returns_to_moved_position']=(folded['left'],folded['top'])==(moved['left'],moved['top'])
        result['drag_geometry']={'initial':initial,'moved':moved,'held':held,'folded':folded}
        await command('input-test-restore')
        result['passed']=all(result['checks'].values())
    except Exception as exc:result['passed']=False;result['failure']=str(exc)
    finally:
        for op in ('input-test-restore','activity-idle','input-hide','diary-close'):
            try:await command(op)
            except Exception:pass
        stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
        folder=WORK/('voice-ui-live-'+stamp);folder.mkdir()
        (folder/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (WORK/'native_runtime/voice-ui-live-path.txt').write_text(str(folder),encoding='utf-8')
        print(json.dumps({'folder':str(folder),**result},ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
