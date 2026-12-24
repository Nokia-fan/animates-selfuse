package local.animates.trialqa;

import android.app.*;
import android.content.*;
import android.os.SystemClock;
import java.lang.ref.WeakReference;
import java.lang.reflect.*;
import java.time.*;
import java.util.Arrays;
import java.util.concurrent.atomic.AtomicReference;
import local.animates.selfuse.ChatStore;

final class EntryChecks {
    private final TrialChecks test;
    private final Context ctx;
    private Object controller;
    private Class<?> conversation;

    EntryChecks(TrialChecks test) {
        this.test=test;
        ctx=test.ctx;
    }

    void run() throws Exception {
        conversation=Class.forName("local.animates.originalui.OriginalConversation",true,ctx.getClassLoader());
        int before=count();
        Activity first=open();
        test.ok("original_connecting_on_entry","b".equals(field("connectionState")));
        String firstOutcome=awaitWelcome(210000);
        test.result.put("welcome_first_outcome",firstOutcome);
        if("failed".equals(firstOutcome)){
            onMain(()->{
                Class<?> retry=Class.forName("mr.x",true,ctx.getClassLoader());
                Field event=retry.getField("a");
                Method action=conversation.getDeclaredMethod("action",Object.class);
                action.setAccessible(true);
                action.invoke(controller,event.get(null));
            });
            test.result.put("welcome_retry_from_original_action",true);
            String retryOutcome=awaitWelcome(95000);
            test.result.put("welcome_retry_outcome",retryOutcome);
            test.ok("welcome_recovers_after_original_retry","ready".equals(retryOutcome));
        }
        test.ok("welcome_api_returned","c".equals(field("connectionState"))&&Boolean.TRUE.equals(field("welcomePlayed")));
        Object subtitle=((Object[])field("values"))[5];
        boolean hasLine=false;
        for(Field f:subtitle.getClass().getDeclaredFields()) {
            if(f.getType()!=String.class || Modifier.isStatic(f.getModifiers()))continue;
            f.setAccessible(true);
            Object value=f.get(subtitle);
            if(value instanceof String&&!((String)value).trim().isEmpty())hasLine=true;
        }
        test.ok("welcome_subtitle_has_text",hasLine);
        test.ok("welcome_did_not_archive_a_chat_pair",count()==before);
        test.runOnMainSync(first::finish);
        test.waitForIdleSync();

        Activity second=open();
        long deadline=SystemClock.elapsedRealtime()+180000;
        AtomicReference<Throwable> inputError=new AtomicReference<>();
        boolean interrupted=false;
        while(!interrupted && SystemClock.elapsedRealtime()<deadline) {
            AtomicReference<Boolean> result=new AtomicReference<>(false);
            test.runOnMainSync(()->{
                try {
                    if(field("welcome")==null)return;
                    Class<?> draft=Class.forName("mr.v",true,ctx.getClassLoader());
                    Object event=draft.getConstructor(String.class).newInstance("输入中断固定验证");
                    Method action=conversation.getDeclaredMethod("action",Object.class);
                    action.setAccessible(true);
                    action.invoke(controller,event);
                    result.set(field("welcome")==null&&Boolean.TRUE.equals(field("welcomeSuppressed")));
                }catch(Throwable error){inputError.set(error);}
            });
            if(inputError.get()!=null)throw new IllegalStateException("welcome_input_fixture_failed",inputError.get());
            interrupted=result.get();
            if(!interrupted)Thread.sleep(50);
            if(Boolean.TRUE.equals(field("welcomePlayed")))break;
        }
        test.ok("reentry_welcome_cancelled_by_draft",interrupted);
        test.ok("draft_retained_without_new_turn",count()==before);
        try(ChatStore store=new ChatStore(ctx)){store.draft("Ani","");}
        reminders(second);
        test.runOnMainSync(second::finish);
    }

    void sendByIme(Object controller,Class<?> keyboard,int before) throws Exception {
        var editorAction=android.view.inputmethod.EditorInfo.IME_ACTION_SEND;
        Field active=keyboard.getDeclaredField("current");
        active.setAccessible(true);
        onMain(()->{
            var input=(android.view.inputmethod.InputConnection)((WeakReference<?>)active.get(null)).get();
            test.ok("ime_candidate_started",input!=null&&input.setComposingText("ni",1));
            test.ok("ime_send_during_candidate_consumed",input.performEditorAction(editorAction));
        });
        test.waitForIdleSync();
        test.ok("ime_candidate_enter_did_not_send",test.countArchive()==before&&TrialChecks.field(controller,"request")==null);
        onMain(()->{
            var input=(android.view.inputmethod.InputConnection)((WeakReference<?>)active.get(null)).get();
            test.ok("ime_chinese_candidate_committed",input!=null&&input.commitText("你好",1));
        });
        awaitDraft(controller,"你好");
        onMain(()->{
            var input=(android.view.inputmethod.InputConnection)((WeakReference<?>)active.get(null)).get();
            test.ok("ime_multiline_paste_accepted",input!=null&&input.commitText("\n固定第二行\n固定第三行",1));
        });
        awaitDraft(controller,"固定第二行");
        test.ok("ime_paste_did_not_send",test.countArchive()==before&&TrialChecks.field(controller,"request")==null);
        onMain(()->{
            var input=(android.view.inputmethod.InputConnection)((WeakReference<?>)active.get(null)).get();
            test.ok("ime_send_action_consumed",input!=null&&input.performEditorAction(editorAction));
        });
        test.waitForIdleSync();
        test.ok("ime_send_consumed_draft",((Object[])TrialChecks.field(controller,"values"))[0].equals(""));
    }

    private void awaitDraft(Object controller,String expected) throws Exception {
        long deadline=SystemClock.elapsedRealtime()+2500;
        while(SystemClock.elapsedRealtime()<deadline) {
            test.waitForIdleSync();
            String draft=(String)((Object[])TrialChecks.field(controller,"values"))[0];
            if(draft.contains(expected))return;
            Thread.sleep(50);
        }
        throw new IllegalStateException("ime_committed_text_missing_from_draft");
    }

    private interface EditorOperation { void run() throws Exception; }
    private void onMain(EditorOperation operation) throws Exception {
        AtomicReference<Exception> failure=new AtomicReference<>();
        test.runOnMainSync(()->{
            try{operation.run();}
            catch(Exception error){failure.set(error);}
        });
        if(failure.get()!=null)throw failure.get();
    }

    private String awaitWelcome(long millis) throws Exception {
        long deadline=SystemClock.elapsedRealtime()+millis;
        do{
            String state=(String)field("connectionState");
            if("d".equals(state))return "failed";
            if("c".equals(state)&&Boolean.TRUE.equals(field("welcomePlayed")))return "ready";
            Thread.sleep(100);
        }while(SystemClock.elapsedRealtime()<deadline);
        return "timeout";
    }

    private Activity open() throws Exception {
        Activity activity=test.startActivitySync(new Intent().setComponent(new ComponentName(TrialChecks.PKG,
            "local.animates.originalui.OriginalUiActivity")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        Field active=conversation.getDeclaredField("active");
        active.setAccessible(true);
        controller=((WeakReference<?>)active.get(null)).get();
        return activity;
    }

    private Object field(String name) throws Exception {
        return TrialChecks.field(controller,name);
    }

    private int count() {
        try(ChatStore store=new ChatStore(ctx)){return store.count("Ani");}
    }

    private void reminders(Activity owner) throws Exception {
        Class<?> receiver=Class.forName("local.animates.originalui.TrialReminders",true,ctx.getClassLoader());
        Method schedule=receiver.getDeclaredMethod("schedule",Context.class,boolean.class,ZonedDateTime.class);
        schedule.setAccessible(true);
        SharedPreferences state=ctx.getSharedPreferences("ani_reminders",Context.MODE_PRIVATE);
        NotificationManager notifications=ctx.getSystemService(NotificationManager.class);
        test.ok("notification_permission",notifications!=null&&notifications.areNotificationsEnabled());
        ZonedDateTime midnight=LocalDate.now().atStartOfDay(ZoneId.systemDefault());
        state.edit().clear().commit();
        try {
            schedule.invoke(null,ctx,false,midnight);
            test.ok("permission_enables_reminder_by_default",state.contains("day")&&!state.contains("enabled"));
            long first=state.getLong("first",0),second=state.getLong("second",0);
            int h1=Instant.ofEpochMilli(first).atZone(midnight.getZone()).getHour();
            int h2=Instant.ofEpochMilli(second).atZone(midnight.getZone()).getHour();
            test.ok("one_or_two_waking_hour_slots",h1>=10&&h1<15&&(second==0||h2>=16&&h2<21));
            schedule.invoke(null,ctx,false,midnight);
            test.ok("same_day_slots_stable",first==state.getLong("first",0)&&second==state.getLong("second",0));

            ZonedDateTime noon=midnight.plusHours(12);
            state.edit().putLong("first",noon.minusMinutes(1).toInstant().toEpochMilli()).putLong("second",0).commit();
            schedule.invoke(null,ctx,true,noon);
            long deadline=SystemClock.elapsedRealtime()+3000;
            while(!hasReminder(notifications)&&SystemClock.elapsedRealtime()<deadline)Thread.sleep(50);
            test.ok("actual_android_reminder_post",hasReminder(notifications));
            test.ok("delivered_slot_consumed",state.getLong("first",-1)==0);
            notifications.cancel(3180);
            schedule.invoke(null,ctx,true,noon);
            Thread.sleep(350);
            test.ok("duplicate_alarm_did_not_repost",!hasReminder(notifications));

            Method enable=receiver.getDeclaredMethod("enable",owner.getClass(),boolean.class);
            enable.setAccessible(true);
            enable.invoke(null,owner,false);
            test.ok("switch_off_persisted",!state.getBoolean("enabled",true));
            schedule.invoke(null,ctx,false,midnight.plusDays(1));
            test.ok("reschedule_keeps_explicit_opt_out",!state.getBoolean("enabled",true)
                &&midnight.toLocalDate().toString().equals(state.getString("day","")));
        } finally {
            state.edit().clear().commit();
            schedule.invoke(null,ctx,false,ZonedDateTime.now());
            notifications.cancel(3180);
        }
    }

    private boolean hasReminder(NotificationManager manager) {
        return Arrays.stream(manager.getActiveNotifications()).anyMatch(row->row.getId()==3180);
    }
}
