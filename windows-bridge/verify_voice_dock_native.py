"""Bounded original Unity UI checks: native Button events, WebView acknowledgement and geometry."""
import asyncio,datetime,json
from pathlib import Path
from verify_desktop_windows import command
WORK=Path(__file__).resolve().parent
async def main():
 out={'scope':'current original Unity process; synthetic Button.onClick, DOM ready acknowledgement, Win32 sizes; no real pointer/game/controller or microphone','checks':{}};checks=out['checks']
 try:
  await command('desktop-restore');initial=await command('snapshot');out['initial']=initial
  checks['game_protection_default_on']=initial['desktop']['input_protection']
  checks['passive_role_noactivate']=initial['desktop']['no_activate'];checks['no_gamepad_ui_navigation']=initial['desktop']['unity_navigation_events'] is False
  await command('context-open');await asyncio.sleep(.8);menu=await command('snapshot');out['menu']=menu['windows']
  checks['original_context_loaded_four_actions']=menu['windows']['context_quick_actions']==4
  checks['context_height_includes_actions']=menu['windows']['context_menu_logical_height']>380 and menu['windows']['context']['height']>=menu['windows']['context_menu_logical_height']
  await command('context-smaller');await asyncio.sleep(.6);small=(await command('snapshot'))['desktop']
  await command('context-open');await asyncio.sleep(.4);await command('context-smaller');await asyncio.sleep(.6);smaller=(await command('snapshot'))['desktop']
  await command('context-open');await asyncio.sleep(.4);await command('context-larger');await asyncio.sleep(.6);large=(await command('snapshot'))['desktop']
  checks['quick_smaller_changes_actual_role']=smaller['height']<small['height'];checks['quick_larger_changes_actual_role']=large['height']>smaller['height']
  await command('context-restore-size');await asyncio.sleep(.5)
  restored=(await command('snapshot'))['desktop']
  for _ in range(30):
   if (restored['width'],restored['height'])==(initial['desktop']['width'],initial['desktop']['height']):break
   await asyncio.sleep(.2);restored=(await command('snapshot'))['desktop']
  out['size_restore_state']=restored;checks['test_size_restored']=(restored['width'],restored['height'])==(initial['desktop']['width'],initial['desktop']['height'])
  await command('context-open');await asyncio.sleep(.4);await command('context-minimize');await asyncio.sleep(.5);hidden=(await command('snapshot'))['desktop'];out['hidden']=hidden
  checks['quick_hide_has_no_titlebar']=not hidden['visible'] and not hidden['iconic'];await command('desktop-original-show');await asyncio.sleep(.5);shown=(await command('snapshot'))['desktop'];checks['tray_restore_normal']=shown['visible'] and not shown['iconic']
  dock=await command('dock-start');out['dock_initial']=dock['dock'];checks['adjacent_original_canvas']=dock['dock']['created'] and dock['dock']['same_canvas'] and dock['dock']['offset_x']==44
  checks['collapsed_no_detached_window']=not dock['windows']['input']['visible'] and not dock['windows']['compact']
  cycles=[]
  for i in range(3):
   await command('dock-click');await asyncio.sleep(.7);opened=await command('dock-snapshot');await command('dock-click');await asyncio.sleep(.3);closed=await command('dock-snapshot');cycles.append({'open':opened['windows']['input'],'open_state':opened['dock'],'closed':closed['windows']['input'],'closed_state':closed['dock']})
  out['cycles']=cycles
  checks['native_button_reopens_three_times']=all(x['open_state']['expanded'] and x['open']['visible'] and x['open']['width']>100 for x in cycles)
  checks['native_button_collapses_three_times']=all(not x['closed_state']['expanded'] and not x['closed']['visible'] for x in cycles)
  checks['panel_does_not_toggle_native_voice_mode']=all(x['open_state']['continuous']==dock['dock']['continuous']==x['closed_state']['continuous'] for x in cycles)
  await command('dock-click');await asyncio.sleep(.6);position_before=await command('dock-snapshot')
  await command('dock-move-role');await asyncio.sleep(.7);position_after=await command('dock-snapshot');out['follow_positions']={'before':position_before,'after':position_after}
  checks['panel_follows_actual_role_motion']=position_after['windows']['input']['left']!=position_before['windows']['input']['left'] and position_after['desktop']['left']-position_before['desktop']['left']==60
  await command('dock-restore-role');await asyncio.sleep(.5)
  fold=await command('dock-fold');await asyncio.sleep(.4);fold=await command('dock-snapshot');checks['input_fold_hides_without_stopping']=not fold['dock']['expanded'] and not fold['windows']['input']['visible']
 except Exception as e:out['error_type']=type(e).__name__;out['error']=str(e);checks['completed']=False
 finally:
  for op in ['dock-restore-role','context-restore-size','context-hide','dock-stop','desktop-original-show']:
   try:await command(op)
   except Exception:pass
 out['passed']=bool(checks) and all(checks.values());folder=WORK/('voice-dock-check-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));folder.mkdir();(folder/'results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(WORK/'native_runtime/voice-dock-check-path.txt').write_text(str(folder),encoding='utf-8');print(json.dumps({'folder':str(folder),'passed':out['passed'],'checks':checks,'error':out.get('error')},ensure_ascii=False))
 if not out['passed']:raise SystemExit(1)
if __name__=='__main__':asyncio.run(main())
