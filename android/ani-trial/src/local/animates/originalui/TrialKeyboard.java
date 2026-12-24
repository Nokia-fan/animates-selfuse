package local.animates.originalui;

import android.content.Context;
import android.content.ContextWrapper;
import android.view.KeyEvent;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputConnection;
import android.view.inputmethod.InputConnectionWrapper;
import android.view.inputmethod.TextAttribute;
import java.lang.ref.WeakReference;

/** Adapts the Compose editor's Android input session while retaining its editing protocol. */
public final class TrialKeyboard extends InputConnectionWrapper {
    private static WeakReference<TrialKeyboard> current = new WeakReference<>(null);
    private final OriginalUiActivity activity;
    private final View editor;
    private boolean composing;
    private boolean closed;
    private int capturedEnter;

    private TrialKeyboard(OriginalUiActivity activity, View editor, InputConnection input) {
        super(input, false);
        this.activity = activity;
        this.editor = editor;
    }

    public static InputConnection wrap(View view, EditorInfo info, InputConnection input) {
        Context context = view.getContext();
        while (context instanceof ContextWrapper && !(context instanceof OriginalUiActivity)) {
            Context base = ((ContextWrapper) context).getBaseContext();
            if (base == context) break;
            context = base;
        }
        if (!(context instanceof OriginalUiActivity) || !conversationKeyboard((OriginalUiActivity) context))
            return input;
        if (input == null) {
            current.clear();
            return null;
        }
        info.imeOptions = (info.imeOptions & ~(EditorInfo.IME_MASK_ACTION | EditorInfo.IME_FLAG_NO_ENTER_ACTION))
                | EditorInfo.IME_ACTION_SEND | EditorInfo.IME_FLAG_NO_EXTRACT_UI;
        TrialKeyboard keyboard = new TrialKeyboard((OriginalUiActivity) context, view, input);
        current = new WeakReference<>(keyboard);
        return keyboard;
    }

    @Override public boolean setComposingText(CharSequence text, int cursor) {
        boolean result = super.setComposingText(text, cursor);
        if (result) composing = text.length() != 0;
        return result;
    }

    @Override public boolean setComposingText(CharSequence text, int cursor, TextAttribute attributes) {
        boolean result = super.setComposingText(text, cursor, attributes);
        if (result) composing = text.length() != 0;
        return result;
    }

    @Override public boolean setComposingRegion(int start, int end, TextAttribute attributes) {
        boolean result = super.setComposingRegion(start, end, attributes);
        if (result) composing = start != end;
        return result;
    }

    @Override public boolean setComposingRegion(int start, int end) {
        boolean result = super.setComposingRegion(start, end);
        if (result) composing = start != end;
        return result;
    }

    @Override public boolean finishComposingText() {
        boolean result = super.finishComposingText();
        if (result) composing = false;
        return result;
    }

    private boolean commitEnter(CharSequence text) {
        if (!isCurrent() || !("\n".contentEquals(text) || "\r".contentEquals(text)
                || "\r\n".contentEquals(text))) return false;
        if (composing) finishComposingText();
        else postSend();
        return true;
    }

    @Override public boolean commitText(CharSequence text, int cursor) {
        if (commitEnter(text)) return true;
        boolean result = super.commitText(text, cursor);
        if (result) composing = false;
        return result;
    }

    @Override public boolean commitText(CharSequence text, int cursor, TextAttribute attributes) {
        if (commitEnter(text)) return true;
        boolean result = super.commitText(text, cursor, attributes);
        if (result) composing = false;
        return result;
    }

    @Override public boolean performEditorAction(int action) {
        if (action == EditorInfo.IME_ACTION_SEND && isCurrent()) {
            if (composing) return true;
            postSend();
            return true;
        }
        return super.performEditorAction(action);
    }

    @Override public boolean sendKeyEvent(KeyEvent event) {
        if (key(activity, event)) return true;
        return super.sendKeyEvent(event);
    }

    public static boolean preIme(View editor, KeyEvent event) {
        TrialKeyboard keyboard=current.get();
        return keyboard!=null && keyboard.editor==editor && key(keyboard.activity,event);
    }

    static boolean connected(OriginalUiActivity activity) {
        TrialKeyboard keyboard=current.get();
        return keyboard!=null && keyboard.activity==activity && keyboard.isCurrent();
    }

    static boolean key(OriginalUiActivity activity, KeyEvent event) {
        if ((event.getKeyCode() != KeyEvent.KEYCODE_ENTER && event.getKeyCode() != KeyEvent.KEYCODE_NUMPAD_ENTER)
                || !event.hasNoModifiers()) return false;
        TrialKeyboard keyboard = current.get();
        if (keyboard == null || keyboard.activity != activity || !keyboard.isCurrent()
                || !keyboard.editor.hasFocus() || !keyboard.editor.onCheckIsTextEditor()) return false;
        if (event.getAction() == KeyEvent.ACTION_UP) {
            if (keyboard.capturedEnter != event.getKeyCode()) return false;
            keyboard.capturedEnter=0;
            return true;
        }
        if (event.getAction() != KeyEvent.ACTION_DOWN) return false;
        if (event.getRepeatCount()!=0) return keyboard.capturedEnter==event.getKeyCode();
        if (keyboard.composing) return false;
        keyboard.capturedEnter=event.getKeyCode();
        keyboard.postSend();
        return true;
    }

    private boolean isCurrent() {
        return !closed && current.get() == this && conversationKeyboard(activity);
    }

    private static boolean conversationKeyboard(OriginalUiActivity activity) {
        return !activity.settingsPageVisible() && OriginalConversation.hasKeyboard(activity);
    }

    private void postSend() {
        editor.post(() -> { if (isCurrent() && !composing) OriginalConversation.keyboardSend(activity); });
    }

    @Override public void closeConnection() {
        closed = true;
        if (current.get() == this) current.clear();
        super.closeConnection();
    }
}
